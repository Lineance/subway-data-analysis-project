import json
import os
from collections import Counter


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


def get_city_stations() -> dict:
    city_stations = {}
    for city_code, city_name in CITY_MAP.items():
        filepath = os.path.join(RAW_DIR, f"{city_code}.json")
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        stations = []
        for line in data.get("l", []):
            for st in line.get("st", []):
                stations.append(st["n"])
        city_stations[city_name] = list(set(stations))
    return city_stations


def analyze_city_fingerprint(
    city_name: str, stations: list[str], global_freq: Counter
) -> dict:
    char_freq = Counter()
    for station in stations:
        for char in station:
            if len(char) == 1 and char.strip():
                char_freq[char] += 1

    total = sum(char_freq.values())
    specificity = {}
    for char, count in char_freq.items():
        local_rate = count / total
        global_rate = global_freq.get(char, 0) / sum(global_freq.values())
        if global_rate > 0:
            specificity[char] = local_rate / global_rate

    fingerprint = sorted(specificity.items(), key=lambda x: x[1], reverse=True)[:15]

    return {
        "city": city_name,
        "station_count": len(stations),
        "char_freq": char_freq.most_common(20),
        "fingerprint": [
            {"char": c, "specificity": round(s, 2)} for c, s in fingerprint
        ],
    }


def analyze_all():
    print("=" * 50)
    print("城市特色命名指纹分析")
    print("=" * 50)

    os.makedirs(DATA_DIR, exist_ok=True)
    city_stations = get_city_stations()

    global_freq = Counter()
    for city_name, stations in city_stations.items():
        for station in stations:
            for char in station:
                if len(char) == 1 and char.strip():
                    global_freq[char] += 1

    print("\n全局高频字 Top10:")
    for char, count in global_freq.most_common(10):
        print(f"  {char}: {count}")

    results = []
    for city_name, stations in city_stations.items():
        print(f"\n[{city_name}] 分析中...")
        result = analyze_city_fingerprint(city_name, stations, global_freq)
        results.append(result)

        print(f"  站点数: {result['station_count']}")
        print(f"  特色字: {[f['char'] for f in result['fingerprint'][:5]]}")

    filepath = os.path.join(DATA_DIR, "city_fingerprint.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存至 {filepath}")

    return results


if __name__ == "__main__":
    analyze_all()
