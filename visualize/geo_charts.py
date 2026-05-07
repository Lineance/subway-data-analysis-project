import os
import sqlite3
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


CHARTS_DIR = "output/charts/geo"
DB_PATH = "subway.db"


def plot_geo_scatter():
    print("[可视化] 生成经纬度散点图...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.city_name, s.longitude, s.latitude
        FROM stations s
        JOIN cities c ON s.city_code = c.city_code
    """)

    city_data = {}
    for city_name, lon, lat in cursor.fetchall():
        if city_name not in city_data:
            city_data[city_name] = {"lon": [], "lat": []}
        city_data[city_name]["lon"].append(lon)
        city_data[city_name]["lat"].append(lat)
    conn.close()

    fig, axes = plt.subplots(2, 5, figsize=(20, 8))
    axes = axes.flatten()

    for idx, (city_name, data) in enumerate(sorted(city_data.items())):
        ax = axes[idx]
        ax.scatter(data["lon"], data["lat"], s=5, alpha=0.6)
        ax.set_title(city_name, fontsize=12)
        ax.set_xlabel("经度")
        ax.set_ylabel("纬度")
        ax.tick_params(labelsize=8)

    plt.suptitle("各城市地铁站点经纬度分布", fontsize=16)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "geo_scatter.png"), dpi=150)
    plt.close()


def plot_distortion_bar(geo_data: list):
    print("[可视化] 生成空间扭曲率柱状图...")
    for city in geo_data:
        if not city["lines"]:
            continue

        lines = city["lines"][:15]
        line_names = [l["line_name"] for l in lines]
        distortion_rates = [l["distortion_rate"] for l in lines]

        plt.figure(figsize=(10, 5))
        plt.barh(range(len(line_names)), distortion_rates, color="coral")
        plt.yticks(range(len(line_names)), line_names)
        plt.xlabel("空间扭曲率 (km/站)")
        plt.title(f"{city['city']}各线路空间扭曲率")
        plt.tight_layout()
        plt.savefig(
            os.path.join(CHARTS_DIR, f"distortion_{city['city_code']}.png"), dpi=150
        )
        plt.close()


def plot_geo_charts():
    from visualize import load_json

    geo_data = load_json("geo_analysis.json")
    plot_geo_scatter()
    plot_distortion_bar(geo_data)
