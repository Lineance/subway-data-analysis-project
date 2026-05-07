import json
import os
import re


RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"


def load_raw(city_name: str) -> dict:
    filepath = os.path.join(RAW_DIR, f"{city_name}.json")
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def clean_station_name(name: str) -> str:
    name = re.sub(r'[（(].*?[）)]', '', name)
    name = name.replace('（', '').replace('）', '')
    name = name.replace('(', '').replace(')', '')
    name = name.strip()
    return name


def parse_and_clean(raw_data: dict) -> dict:
    lines = []
    stations = []

    for line in raw_data.get("l", []):
        line_name = line.get("ln", "")
        line_color = line.get("cl", "")
        line_stations = line.get("st", [])

        lines.append({
            "line_name": line_name,
            "line_color": line_color,
            "station_count": len(line_stations)
        })

        for idx, station in enumerate(line_stations):
            stat = station.get("sl", "0,0").split(",")
            stations.append({
                "station_name": clean_station_name(station.get("n", "")),
                "original_name": station.get("n", ""),
                "longitude": float(stat[0]) if len(stat) > 0 else 0,
                "latitude": float(stat[1]) if len(stat) > 1 else 0,
                "line_name": line_name,
                "sequence": idx
            })

    station_lines = {}
    for s in stations:
        name = s["station_name"]
        if name not in station_lines:
            station_lines[name] = set()
        station_lines[name].add(s["line_name"])

    for s in stations:
        name = s["station_name"]
        s["is_transfer"] = len(station_lines[name]) > 1
        s["transfer_lines"] = sorted(list(station_lines[name])) if s["is_transfer"] else []

    return {"lines": lines, "stations": stations}


def save_processed(city_name: str, data: dict):
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    filepath = os.path.join(PROCESSED_DIR, f"{city_name}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return filepath


def clean_city(city_name: str):
    print(f"\n[{city_name}] 开始清洗...")
    raw_data = load_raw(city_name)
    processed_data = parse_and_clean(raw_data)
    filepath = save_processed(city_name, processed_data)
    print(f"  [完成] 线路: {len(processed_data['lines'])}, 站点: {len(processed_data['stations'])}")
    transfer_count = sum(1 for s in processed_data['stations'] if s['is_transfer'])
    print(f"  [换乘站] {transfer_count} 个")
    print(f"  [保存] {filepath}")


def clean_all():
    print("=" * 50)
    print("开始批量清洗数据")
    print("=" * 50)

    if not os.path.exists(RAW_DIR):
        print("错误: data/raw/ 目录不存在，请先运行 crawler.py")
        return

    files = [f.replace(".json", "") for f in os.listdir(RAW_DIR) if f.endswith(".json")]
    print(f"发现 {len(files)} 个城市数据")

    for city_name in files:
        clean_city(city_name)

    print("\n" + "=" * 50)
    print("清洗完成")
    print("=" * 50)


if __name__ == "__main__":
    clean_all()
