import json
import os
from collections import Counter, defaultdict
import jieba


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


def build_cooccurrence(stations: list[str]) -> tuple:
    word_freq = Counter()
    cooccurrence = Counter()

    for station in stations:
        words = list(jieba.cut(station))
        words = [w.strip() for w in words if len(w.strip()) >= 1]
        word_freq.update(words)

        for i in range(len(words)):
            for j in range(i + 1, len(words)):
                pair = tuple(sorted([words[i], words[j]]))
                cooccurrence[pair] += 1

    return word_freq, cooccurrence


def analyze_city_semantic(city_name: str, stations: list[str]) -> dict:
    word_freq, cooccurrence = build_cooccurrence(stations)

    top_words = word_freq.most_common(30)
    top_cooccurrence = cooccurrence.most_common(30)

    edges = []
    for (w1, w2), count in top_cooccurrence:
        edges.append({"source": w1, "target": w2, "weight": count})

    nodes = []
    for word, freq in top_words:
        nodes.append({"id": word, "frequency": freq})

    return {
        "city": city_name,
        "station_count": len(stations),
        "nodes": nodes,
        "edges": edges,
        "top_cooccurrence": [
            {"pair": list(pair), "count": count}
            for pair, count in top_cooccurrence[:15]
        ],
    }


def analyze_all():
    print("=" * 50)
    print("命名语义网络分析")
    print("=" * 50)

    os.makedirs(DATA_DIR, exist_ok=True)
    city_stations = get_city_stations()

    results = []
    for city_name, stations in city_stations.items():
        print(f"\n[{city_name}] 分析中...")
        result = analyze_city_semantic(city_name, stations)
        results.append(result)

        print(f"  节点数: {len(result['nodes'])}")
        print(f"  边数: {len(result['edges'])}")
        print(f"  Top5共现: {result['top_cooccurrence'][:5]}")

    filepath = os.path.join(DATA_DIR, "semantic_network.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存至 {filepath}")

    return results


if __name__ == "__main__":
    analyze_all()
