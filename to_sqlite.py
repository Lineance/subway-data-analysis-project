import json
import os
import sqlite3


PROCESSED_DIR = "data/processed"
DB_PATH = "subway.db"


CITY_NAME_MAP = {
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


def create_tables(conn: sqlite3.Connection):
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cities (
            city_code TEXT PRIMARY KEY,
            city_name TEXT NOT NULL,
            line_count INTEGER,
            station_count INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lines (
            line_id INTEGER PRIMARY KEY AUTOINCREMENT,
            city_code TEXT NOT NULL,
            line_name TEXT NOT NULL,
            line_color TEXT,
            station_count INTEGER,
            FOREIGN KEY (city_code) REFERENCES cities(city_code)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stations (
            station_id INTEGER PRIMARY KEY AUTOINCREMENT,
            city_code TEXT NOT NULL,
            station_name TEXT NOT NULL,
            longitude REAL,
            latitude REAL,
            is_transfer INTEGER DEFAULT 0,
            transfer_lines TEXT,
            UNIQUE(city_code, station_name),
            FOREIGN KEY (city_code) REFERENCES cities(city_code)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS line_station (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            line_id INTEGER NOT NULL,
            station_id INTEGER NOT NULL,
            sequence INTEGER,
            FOREIGN KEY (line_id) REFERENCES lines(line_id),
            FOREIGN KEY (station_id) REFERENCES stations(station_id)
        )
    """)

    conn.commit()


def load_processed(city_code: str) -> dict:
    filepath = os.path.join(PROCESSED_DIR, f"{city_code}.json")
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def insert_city_data(conn: sqlite3.Connection, city_code: str, data: dict):
    cursor = conn.cursor()
    city_name = CITY_NAME_MAP.get(city_code, city_code)

    # 先删除该城市的旧数据
    cursor.execute(
        "DELETE FROM line_station WHERE line_id IN (SELECT line_id FROM lines WHERE city_code = ?)",
        (city_code,),
    )
    cursor.execute("DELETE FROM lines WHERE city_code = ?", (city_code,))
    cursor.execute("DELETE FROM stations WHERE city_code = ?", (city_code,))
    cursor.execute("DELETE FROM cities WHERE city_code = ?", (city_code,))

    transfer_count = sum(1 for s in data["stations"] if s.get("is_transfer"))
    unique_stations = len(set(s["station_name"] for s in data["stations"]))

    cursor.execute(
        "INSERT OR REPLACE INTO cities (city_code, city_name, line_count, station_count) VALUES (?, ?, ?, ?)",
        (city_code, city_name, len(data["lines"]), unique_stations),
    )

    for line in data["lines"]:
        cursor.execute(
            "INSERT INTO lines (city_code, line_name, line_color, station_count) VALUES (?, ?, ?, ?)",
            (city_code, line["line_name"], line["line_color"], line["station_count"]),
        )
        line_id = cursor.lastrowid

        line_stations = [
            s for s in data["stations"] if s["line_name"] == line["line_name"]
        ]
        line_stations.sort(key=lambda x: x["sequence"])

        for station in line_stations:
            cursor.execute(
                "SELECT station_id FROM stations WHERE city_code = ? AND station_name = ?",
                (city_code, station["station_name"]),
            )
            row = cursor.fetchone()

            if row:
                station_id = row[0]
            else:
                cursor.execute(
                    "INSERT INTO stations (city_code, station_name, longitude, latitude, is_transfer, transfer_lines) VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        city_code,
                        station["station_name"],
                        station["longitude"],
                        station["latitude"],
                        1 if station.get("is_transfer") else 0,
                        json.dumps(
                            station.get("transfer_lines", []), ensure_ascii=False
                        ),
                    ),
                )
                station_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO line_station (line_id, station_id, sequence) VALUES (?, ?, ?)",
                (line_id, station_id, station["sequence"]),
            )

    conn.commit()
    print(f"  [入库] {city_name}: {len(data['lines'])} 线路, {unique_stations} 站点")


def import_all():
    print("=" * 50)
    print("开始导入SQLite数据库")
    print("=" * 50)

    if not os.path.exists(PROCESSED_DIR):
        print("错误: data/processed/ 目录不存在，请先运行 cleaner.py")
        return

    files = [
        f.replace(".json", "") for f in os.listdir(PROCESSED_DIR) if f.endswith(".json")
    ]
    print(f"发现 {len(files)} 个城市数据\n")

    conn = sqlite3.connect(DB_PATH)
    create_tables(conn)

    for city_code in files:
        data = load_processed(city_code)
        insert_city_data(conn, city_code, data)

    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM cities")
    city_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM lines")
    line_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM stations")
    station_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM line_station")
    ls_count = cursor.fetchone()[0]

    conn.close()

    print("\n" + "=" * 50)
    print(f"导入完成: {DB_PATH}")
    print(f"  城市: {city_count}")
    print(f"  线路: {line_count}")
    print(f"  站点: {station_count}")
    print(f"  关联: {ls_count}")
    print("=" * 50)


if __name__ == "__main__":
    import_all()
