import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


CHARTS_DIR = "output/charts/cross_city"


def plot_top20_bar(cross_data: list):
    print("[可视化] 生成跨城市同名站Top20柱状图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    top20 = cross_data["top20"]
    names = [item["name"] for item in top20]
    counts = [item["count"] for item in top20]

    plt.figure(figsize=(12, 6))
    bars = plt.bar(range(len(names)), counts, color="steelblue", alpha=0.8)
    plt.xticks(range(len(names)), names, rotation=45, ha="right")
    plt.xlabel("站名")
    plt.ylabel("出现城市数")
    plt.title("跨城市同名站Top20")

    for bar, count in zip(bars, counts):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.1,
            str(count),
            ha="center",
            va="bottom",
            fontsize=10,
        )

    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "top20_bar.png"), dpi=150)
    plt.close()


def plot_pattern_pie(cross_data: list):
    print("[可视化] 生成站名模式饼图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    pattern_stats = cross_data.get("pattern_stats", {})
    if not pattern_stats:
        return

    labels = list(pattern_stats.keys())
    sizes = [len(items) for items in pattern_stats.values()]

    plt.figure(figsize=(8, 8))
    plt.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=90)
    plt.title("跨城市同名站模式分类")
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "pattern_pie.png"), dpi=150)
    plt.close()


def plot_city_heatmap(cross_data: list):
    print("[可视化] 生成城市同名站热力图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    all_items = cross_data.get("all_cross_city", [])
    if not all_items:
        return

    cities = set()
    for item in all_items:
        cities.update(item["cities"])
    cities = sorted(cities)

    city_matrix = np.zeros((len(cities), min(20, len(all_items))))

    for j, item in enumerate(all_items[:20]):
        for city in item["cities"]:
            i = cities.index(city)
            city_matrix[i, j] = 1

    fig, ax = plt.subplots(figsize=(14, 8))
    im = ax.imshow(city_matrix, cmap="YlOrRd", aspect="auto")

    ax.set_xticks(range(min(20, len(all_items))))
    ax.set_xticklabels(
        [item["name"] for item in all_items[:20]], rotation=45, ha="right"
    )
    ax.set_yticks(range(len(cities)))
    ax.set_yticklabels(cities)

    plt.title("城市-同名站分布热力图")
    plt.colorbar(im, label="是否存在")
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "city_heatmap.png"), dpi=150)
    plt.close()


def plot_cross_city_charts():
    from visualize import load_json

    cross_data = load_json("cross_city_analysis.json")
    plot_top20_bar(cross_data)
    plot_pattern_pie(cross_data)
    plot_city_heatmap(cross_data)
