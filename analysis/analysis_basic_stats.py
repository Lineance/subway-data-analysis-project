"""
地铁基础统计分析
分析各城市的线路数、站点数、总里程、站点密度、换乘站比例等基础指标
"""

import json
import os
import sqlite3
import math
from collections import defaultdict


DB_PATH = "subway.db"
DATA_DIR = "output/data"


def haversine(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    """计算两点间的地理距离（公里）"""
    R = 6371  # 地球半径（公里）
    lon1, lat1, lon2, lat2 = map(math.radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.asin(math.sqrt(a))
    return R * c


def classify_line(line_name: str) -> str:
    """根据线路名称分类"""
    name = line_name.lower()

    # 环线
    if "环" in name:
        return "环线"

    # 机场线
    if "机场" in name or "磁浮" in name:
        return "机场线"

    # 市域线/城际线
    if (
        "市域" in name
        or "城际" in name
        or name.startswith("s")
        and any(c.isdigit() for c in name)
    ):
        return "市域线"

    # 支线
    if "支线" in name or "(" in name or "（" in name:
        return "支线"

    # 快线
    if "快线" in name or "高速" in name:
        return "快线"

    # 默认为普通线
    return "普通线"


def calculate_line_distance(
    conn: sqlite3.Connection, city_code: str, line_name: str
) -> float:
    """计算单条线路的总里程（公里）"""
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT s.longitude, s.latitude, ls.sequence
        FROM line_station ls
        JOIN lines l ON ls.line_id = l.line_id
        JOIN stations s ON ls.station_id = s.station_id
        WHERE l.city_code = ? AND l.line_name = ?
        ORDER BY ls.sequence
    """,
        (city_code, line_name),
    )

    stations = cursor.fetchall()
    if len(stations) < 2:
        return 0.0

    total_distance = 0.0
    for i in range(len(stations) - 1):
        lon1, lat1, _ = stations[i]
        lon2, lat2, _ = stations[i + 1]
        total_distance += haversine(lon1, lat1, lon2, lat2)

    return round(total_distance, 2)


def analyze_city(conn: sqlite3.Connection, city_code: str, city_name: str) -> dict:
    """分析单个城市的基础统计"""
    cursor = conn.cursor()

    # 获取线路数
    cursor.execute("SELECT COUNT(*) FROM lines WHERE city_code = ?", (city_code,))
    line_count = cursor.fetchone()[0]

    # 获取站点数（去重）
    cursor.execute("SELECT COUNT(*) FROM stations WHERE city_code = ?", (city_code,))
    station_count = cursor.fetchone()[0]

    # 获取换乘站数
    cursor.execute(
        "SELECT COUNT(*) FROM stations WHERE city_code = ? AND is_transfer = 1",
        (city_code,),
    )
    transfer_count = cursor.fetchone()[0]

    # 获取所有线路详情
    cursor.execute(
        """
        SELECT line_name, station_count
        FROM lines
        WHERE city_code = ?
        ORDER BY line_name
    """,
        (city_code,),
    )

    lines = []
    total_distance = 0.0
    line_types = defaultdict(int)

    for row in cursor.fetchall():
        line_name, sta_count = row
        distance = calculate_line_distance(conn, city_code, line_name)
        line_type = classify_line(line_name)

        lines.append(
            {
                "line_name": line_name,
                "station_count": sta_count,
                "distance_km": distance,
                "line_type": line_type,
            }
        )

        total_distance += distance
        line_types[line_type] += 1

    # 计算指标
    total_distance = round(total_distance, 2)
    station_density = (
        round(station_count / total_distance, 2) if total_distance > 0 else 0
    )
    transfer_ratio = (
        round(transfer_count / station_count * 100, 1) if station_count > 0 else 0
    )

    return {
        "city_code": city_code,
        "city_name": city_name,
        "line_count": line_count,
        "station_count": station_count,
        "transfer_count": transfer_count,
        "total_distance_km": total_distance,
        "station_density": station_density,
        "transfer_ratio": transfer_ratio,
        "line_types": dict(line_types),
        "lines": lines,
    }


def analyze_all():
    """执行所有城市的基础统计分析"""
    print("=" * 50)
    print("地铁基础统计分析")
    print("=" * 50)

    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)

    # 获取所有城市
    cursor = conn.cursor()
    cursor.execute("SELECT city_code, city_name FROM cities ORDER BY city_name")
    cities = cursor.fetchall()

    results = []
    for city_code, city_name in cities:
        print(f"\n[{city_name}] 分析中...")
        result = analyze_city(conn, city_code, city_name)
        results.append(result)

        print(f"  线路: {result['line_count']}条")
        print(f"  站点: {result['station_count']}个")
        print(f"  总里程: {result['total_distance_km']}km")
        print(f"  站点密度: {result['station_density']}站/km")
        print(f"  换乘站: {result['transfer_count']}个 ({result['transfer_ratio']}%)")
        print(f"  线路类型: {result['line_types']}")

    conn.close()

    # 保存结果
    filepath = os.path.join(DATA_DIR, "basic_stats.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存至 {filepath}")

    return results


if __name__ == "__main__":
    analyze_all()
