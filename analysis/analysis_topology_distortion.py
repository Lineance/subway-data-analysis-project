import json
import os
import math
from collections import defaultdict


RAW_DIR = "data/raw"
DATA_DIR = "output/data"


CITY_MAP = {
    "shanghai": "上海",
    "beijing": "北京",
    "guangzhou": "广州",
    "shenzhen": "深圳",
    "chengdu": "成都",
    "wuhan": "武汉",
    "nanjing": "南京",
    "hangzhou": "杭州",
    "chongqing": "重庆",
    "xian": "西安",
}


def euclidean_dist(x1: float, y1: float, x2: float, y2: float) -> float:
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def haversine(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    R = 6371
    lon1, lat1, lon2, lat2 = map(math.radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return R * c


def parse_topo_coord(p_str: str) -> tuple:
    parts = p_str.split()
    return float(parts[0]), float(parts[1])


def parse_geo_coord(sl_str: str) -> tuple:
    parts = sl_str.split(",")
    return float(parts[0]), float(parts[1])


def analyze_line(line: dict) -> dict:
    stations = line.get("st", [])
    if len(stations) < 2:
        return None

    segments = []
    total_topo_dist = 0
    total_geo_dist = 0

    for i in range(len(stations) - 1):
        st1 = stations[i]
        st2 = stations[i + 1]

        x1, y1 = parse_topo_coord(st1["p"])
        x2, y2 = parse_topo_coord(st2["p"])
        topo_dist = euclidean_dist(x1, y1, x2, y2)

        lon1, lat1 = parse_geo_coord(st1["sl"])
        lon2, lat2 = parse_geo_coord(st2["sl"])
        geo_dist = haversine(lon1, lat1, lon2, lat2)

        coeff = geo_dist / topo_dist if topo_dist > 0 else 0

        segments.append({
            "from": st1["n"],
            "to": st2["n"],
            "topo_dist_px": round(topo_dist, 2),
            "geo_dist_km": round(geo_dist, 3),
            "distortion_coeff": round(coeff, 4)
        })

        total_topo_dist += topo_dist
        total_geo_dist += geo_dist

    avg_coeff = total_geo_dist / total_topo_dist if total_topo_dist > 0 else 0

    max_compress = min(segments, key=lambda s: s["distortion_coeff"])
    max_expand = max(segments, key=lambda s: s["distortion_coeff"])

    return {
        "line_name": line.get("ln", ""),
        "station_count": len(stations),
        "total_topo_dist_px": round(total_topo_dist, 2),
        "total_geo_dist_km": round(total_geo_dist, 3),
        "avg_distortion_coeff": round(avg_coeff, 4),
        "max_compressed": max_compress,
        "max_expanded": max_expand,
        "segments": segments
    }


def analyze_city(city_code: str) -> dict:
    filepath = os.path.join(RAW_DIR, f"{city_code}.json")
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    city_name = CITY_MAP.get(city_code, city_code)
    lines = []

    for line in data.get("l", []):
        result = analyze_line(line)
        if result:
            lines.append(result)

    lines.sort(key=lambda x: x["avg_distortion_coeff"], reverse=True)

    return {
        "city": city_name,
        "city_code": city_code,
        "line_count": len(lines),
        "lines": lines
    }


def analyze_all():
    print("=" * 50)
    print("拓扑坐标空间变形分析")
    print("=" * 50)

    os.makedirs(DATA_DIR, exist_ok=True)
    results = []

    for city_code in CITY_MAP:
        print(f"\n[{CITY_MAP[city_code]}] 分析中...")
        result = analyze_city(city_code)
        results.append(result)

        print(f"  线路数: {result['line_count']}")
        if result['lines']:
            top_line = result['lines'][0]
            print(f"  变形最大: {top_line['line_name']} (系数: {top_line['avg_distortion_coeff']})")

    filepath = os.path.join(DATA_DIR, "topology_analysis.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存至 {filepath}")

    return results


if __name__ == "__main__":
    analyze_all()
