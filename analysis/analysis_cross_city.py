import json
import os
from collections import Counter, defaultdict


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


def get_all_stations() -> dict:
    city_stations = {}
    for city_code, city_name in CITY_MAP.items():
        filepath = os.path.join(RAW_DIR, f"{city_code}.json")
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        stations = set()
        for line in data.get("l", []):
            for st in line.get("st", []):
                stations.add(st["n"])
        city_stations[city_name] = stations
    return city_stations


def analyze_cross_city():
    print("=" * 50)
    print("跨城市同名站分析")
    print("=" * 50)

    os.makedirs(DATA_DIR, exist_ok=True)
    city_stations = get_all_stations()

    station_cities = defaultdict(list)
    for city_name, stations in city_stations.items():
        for station in stations:
            station_cities[station].append(city_name)

    cross_city = {
        name: cities for name, cities in station_cities.items() if len(cities) >= 2
    }
    cross_city_sorted = sorted(
        cross_city.items(), key=lambda x: len(x[1]), reverse=True
    )

    print(f"\n跨城市同名站数量: {len(cross_city_sorted)}")
    print("\nTop20 跨城市同名站:")
    for name, cities in cross_city_sorted[:20]:
        print(f"  {name}: {', '.join(cities)} ({len(cities)}个城市)")

    patterns = {
        "交通枢纽": ["火车站", "高铁站", "机场", "汽车站", "客运站"],
        "商业中心": ["人民广场", "市中心", "步行街", "商业街"],
        "行政区": ["市政府", "区政府", "行政中心"],
        "文化地标": ["大学城", "博物馆", "图书馆", "体育中心"],
        "方向+地名": ["东站", "西站", "南站", "北站"],
    }

    pattern_stats = defaultdict(list)
    for name, cities in cross_city_sorted:
        for pattern, keywords in patterns.items():
            for keyword in keywords:
                if keyword in name:
                    pattern_stats[pattern].append(
                        {"name": name, "cities": cities, "count": len(cities)}
                    )
                    break

    print("\n站名模式分类:")
    for pattern, items in pattern_stats.items():
        print(f"  {pattern}: {len(items)}个")
        for item in items[:3]:
            print(f"    - {item['name']} ({item['count']}个城市)")

    result = {
        "total_cross_city_stations": len(cross_city_sorted),
        "top20": [
            {"name": name, "cities": cities, "count": len(cities)}
            for name, cities in cross_city_sorted[:20]
        ],
        "pattern_stats": {k: v for k, v in pattern_stats.items()},
        "all_cross_city": [
            {"name": name, "cities": cities, "count": len(cities)}
            for name, cities in cross_city_sorted
        ],
    }

    filepath = os.path.join(DATA_DIR, "cross_city_analysis.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存至 {filepath}")

    return result


if __name__ == "__main__":
    analyze_cross_city()
