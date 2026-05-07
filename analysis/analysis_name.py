import sqlite3
import json
import os
from collections import Counter
import jieba


DB_PATH = "subway.db"
DATA_DIR = "output/data"


DIRECTION_WORDS = set("东西南北上下左右前后内外中")


SUFFIX_WORDS = {"路", "街", "巷", "道", "桥", "门", "园", "城", "村", "庄",
                "湾", "岗", "山", "湖", "河", "溪", "口", "站", "广场", "大道"}


def get_city_stations(conn: sqlite3.Connection) -> dict:
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.city_name, s.station_name
        FROM stations s
        JOIN cities c ON s.city_code = c.city_code
        ORDER BY c.city_name
    """)

    city_stations = {}
    for city_name, station_name in cursor.fetchall():
        if city_name not in city_stations:
            city_stations[city_name] = []
        city_stations[city_name].append(station_name)

    return city_stations


def analyze_city_names(city_name: str, stations: list[str]) -> dict:
    all_chars = []
    all_words = []
    direction_count = Counter()
    suffix_count = Counter()
    name_lengths = []

    for station in stations:
        name_lengths.append(len(station))
        for char in station:
            all_chars.append(char)
            if char in DIRECTION_WORDS:
                direction_count[char] += 1

        words = list(jieba.cut(station))
        all_words.extend(words)
        for word in words:
            if word in SUFFIX_WORDS:
                suffix_count[word] += 1

    char_freq = Counter(all_chars).most_common(30)
    word_freq = Counter(all_words).most_common(30)

    return {
        "city": city_name,
        "station_count": len(stations),
        "avg_name_length": sum(name_lengths) / len(name_lengths) if name_lengths else 0,
        "char_freq": char_freq,
        "word_freq": word_freq,
        "direction_count": dict(direction_count.most_common()),
        "suffix_count": dict(suffix_count.most_common()),
    }


def analyze_all():
    print("=" * 50)
    print("命名密码分析")
    print("=" * 50)

    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    city_stations = get_city_stations(conn)
    conn.close()

    results = []
    for city_name, stations in city_stations.items():
        print(f"\n[{city_name}] {len(stations)} 个站点")
        result = analyze_city_names(city_name, stations)
        results.append(result)

        print(f"  平均站名字数: {result['avg_name_length']:.2f}")
        print(f"  高频字: {result['char_freq'][:5]}")
        print(f"  方位词: {result['direction_count']}")
        print(f"  通名词: {result['suffix_count']}")

    filepath = os.path.join(DATA_DIR, "name_analysis.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存至 {filepath}")

    return results


if __name__ == "__main__":
    analyze_all()
