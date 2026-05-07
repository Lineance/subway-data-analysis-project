import requests
import json
import os
import time
from typing import Optional


BASE_URL = "https://map.amap.com/service/subway"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": "https://map.amap.com/"
}

CITY_MAP = {
    "shanghai": "3100",
    "beijing": "1100",
    "guangzhou": "4401",
    "shenzhen": "4403",
    "chengdu": "5101",
    "wuhan": "4201",
    "nanjing": "3201",
    "hangzhou": "3301",
    "chongqing": "5000",
    "xian": "6101",
}

RAW_DIR = "data/raw"


def fetch_city_subway(city_code: str, city_name: str) -> Optional[dict]:
    url = f"{BASE_URL}?srhdata={city_code}_drw_{city_name}.json"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as e:
        print(f"  [失败] {city_name}: {e}")
        return None


def parse_city_subway(data: dict) -> dict:
    result = {"lines": [], "stations": []}
    if not data or "l" not in data:
        return result

    for line in data["l"]:
        line_info = {
            "line_name": line.get("ln", ""),
            "line_color": line.get("cl", ""),
            "station_count": len(line.get("st", []))
        }
        result["lines"].append(line_info)

        for idx, station in enumerate(line.get("st", [])):
            stat = station.get("sl", "0,0").split(",")
            result["stations"].append({
                "station_name": station.get("n", ""),
                "longitude": float(stat[0]) if len(stat) > 0 else 0,
                "latitude": float(stat[1]) if len(stat) > 1 else 0,
                "line_name": line.get("ln", ""),
                "sequence": idx
            })

    return result


def save_raw(city_name: str, data: dict):
    os.makedirs(RAW_DIR, exist_ok=True)
    filepath = os.path.join(RAW_DIR, f"{city_name}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return filepath


def fetch_all():
    print("=" * 50)
    print("开始批量爬取地铁数据")
    print("=" * 50)

    os.makedirs(RAW_DIR, exist_ok=True)
    success = 0
    fail = 0

    for city_name, city_code in CITY_MAP.items():
        print(f"\n[{city_name}] 开始爬取...")
        data = fetch_city_subway(city_code, city_name)
        if data:
            filepath = save_raw(city_name, data)
            parsed = parse_city_subway(data)
            print(f"  [成功] 线路: {len(parsed['lines'])}, 站点: {len(parsed['stations'])}")
            print(f"  [保存] {filepath}")
            success += 1
        else:
            fail += 1
        time.sleep(1)

    print("\n" + "=" * 50)
    print(f"爬取完成: 成功 {success}, 失败 {fail}")
    print("=" * 50)


if __name__ == "__main__":
    fetch_all()
