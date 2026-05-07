import sqlite3
import json
import os
import math
from collections import defaultdict


DB_PATH = "subway.db"
DATA_DIR = "output/data"


def haversine(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    R = 6371
    lon1, lat1, lon2, lat2 = map(math.radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return R * c


def get_line_stations(conn: sqlite3.Connection, city_code: str) -> dict:
    cursor = conn.cursor()
    cursor.execute("""
        SELECT l.line_name, s.station_name, s.longitude, s.latitude, ls.sequence
        FROM line_station ls
        JOIN lines l ON ls.line_id = l.line_id
        JOIN stations s ON ls.station_id = s.station_id
        WHERE l.city_code = ?
        ORDER BY l.line_name, ls.sequence
    """, (city_code,))

    line_stations = defaultdict(list)
    for line_name, station_name, lon, lat, sequence in cursor.fetchall():
        line_stations[line_name].append({
            "name": station_name,
            "lon": lon,
            "lat": lat,
            "seq": sequence
        })

    for line_name in line_stations:
        line_stations[line_name].sort(key=lambda x: x["seq"])

    return dict(line_stations)


def analyze_line_distortion(line_name: str, stations: list[dict]) -> dict:
    total_geo_dist = 0
    segment_dists = []

    for i in range(len(stations) - 1):
        geo_dist = haversine(
            stations[i]["lon"], stations[i]["lat"],
            stations[i + 1]["lon"], stations[i + 1]["lat"]
        )
        total_geo_dist += geo_dist
        segment_dists.append({
            "from": stations[i]["name"],
            "to": stations[i + 1]["name"],
            "geo_dist_km": round(geo_dist, 3)
        })

    topo_dist = len(stations) - 1
    distortion_rate = total_geo_dist / topo_dist if topo_dist > 0 else 0

    return {
        "line_name": line_name,
        "station_count": len(stations),
        "total_geo_dist_km": round(total_geo_dist, 2),
        "topo_dist": topo_dist,
        "avg_segment_km": round(total_geo_dist / topo_dist, 3) if topo_dist > 0 else 0,
        "distortion_rate": round(distortion_rate, 3),
        "segments": segment_dists
    }


def analyze_city_geo(city_name: str, city_code: str, conn: sqlite3.Connection) -> dict:
    line_stations = get_line_stations(conn, city_code)

    line_results = []
    for line_name, stations in line_stations.items():
        if len(stations) >= 2:
            result = analyze_line_distortion(line_name, stations)
            line_results.append(result)

    line_results.sort(key=lambda x: x["distortion_rate"], reverse=True)

    return {
        "city": city_name,
        "city_code": city_code,
        "line_count": len(line_results),
        "lines": line_results
    }


def analyze_all():
    print("=" * 50)
    print("地理扭曲分析")
    print("=" * 50)

    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()
    cursor.execute("SELECT city_name, city_code FROM cities ORDER BY city_name")
    cities = cursor.fetchall()

    results = []
    for city_name, city_code in cities:
        print(f"\n[{city_name}] 分析中...")
        result = analyze_city_geo(city_name, city_code, conn)
        results.append(result)

        print(f"  线路数: {result['line_count']}")
        if result['lines']:
            top_line = result['lines'][0]
            print(f"  空间扭曲最大: {top_line['line_name']} (扭曲率: {top_line['distortion_rate']} km/站)")

    conn.close()

    filepath = os.path.join(DATA_DIR, "geo_analysis.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存至 {filepath}")

    return results


if __name__ == "__main__":
    analyze_all()
