"""
地铁基础统计图表
生成各城市规模对比、线路类型分布、站点密度、换乘站比例等图表
"""

import json
import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


CHARTS_DIR = "output/charts/basic"


def load_data():
    """加载基础统计数据"""
    with open("output/data/basic_stats.json", "r", encoding="utf-8") as f:
        return json.load(f)


def plot_city_scale_bar(data: list):
    """绘制各城市规模对比柱状图"""
    print("[可视化] 生成各城市规模对比柱状图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    cities = [d["city_name"] for d in data]
    line_counts = [d["line_count"] for d in data]
    station_counts = [d["station_count"] for d in data]
    distances = [d["total_distance_km"] for d in data]

    fig, axes = plt.subplots(1, 3, figsize=(18, 6))

    # 线路数
    bars1 = axes[0].barh(cities, line_counts, color="steelblue", alpha=0.8)
    axes[0].set_xlabel("线路数")
    axes[0].set_title("各城市地铁线路数", fontsize=14, fontweight="bold")
    axes[0].invert_yaxis()
    for bar, count in zip(bars1, line_counts):
        axes[0].text(
            bar.get_width() + 0.3,
            bar.get_y() + bar.get_height() / 2,
            str(count),
            ha="left",
            va="center",
            fontsize=9,
        )

    # 站点数
    bars2 = axes[1].barh(cities, station_counts, color="coral", alpha=0.8)
    axes[1].set_xlabel("站点数")
    axes[1].set_title("各城市地铁站点数", fontsize=14, fontweight="bold")
    axes[1].invert_yaxis()
    for bar, count in zip(bars2, station_counts):
        axes[1].text(
            bar.get_width() + 1,
            bar.get_y() + bar.get_height() / 2,
            str(count),
            ha="left",
            va="center",
            fontsize=9,
        )

    # 总里程
    bars3 = axes[2].barh(cities, distances, color="seagreen", alpha=0.8)
    axes[2].set_xlabel("总里程 (km)")
    axes[2].set_title("各城市地铁总里程", fontsize=14, fontweight="bold")
    axes[2].invert_yaxis()
    for bar, dist in zip(bars3, distances):
        axes[2].text(
            bar.get_width() + 2,
            bar.get_y() + bar.get_height() / 2,
            f"{dist:.0f}",
            ha="left",
            va="center",
            fontsize=9,
        )

    plt.tight_layout()
    plt.savefig(
        os.path.join(CHARTS_DIR, "city_scale_bar.png"), dpi=150, bbox_inches="tight"
    )
    plt.close()


def plot_line_type_stacked(data: list):
    """绘制线路类型分布堆叠柱状图"""
    print("[可视化] 生成线路类型分布堆叠柱状图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    # 收集所有线路类型
    all_types = set()
    for d in data:
        all_types.update(d["line_types"].keys())
    all_types = sorted(all_types)

    cities = [d["city_name"] for d in data]

    # 构建数据矩阵
    type_data = {t: [] for t in all_types}
    for d in data:
        for t in all_types:
            type_data[t].append(d["line_types"].get(t, 0))

    # 颜色映射
    colors = {
        "普通线": "#4472C4",
        "环线": "#ED7D31",
        "机场线": "#A5A5A5",
        "市域线": "#FFC000",
        "支线": "#5B9BD5",
        "快线": "#70AD47",
    }

    fig, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(len(cities))
    width = 0.6
    bottom = np.zeros(len(cities))

    for line_type in all_types:
        values = type_data[line_type]
        color = colors.get(line_type, "#999999")
        ax.bar(
            x, values, width, bottom=bottom, label=line_type, color=color, alpha=0.85
        )
        bottom += values

    ax.set_xlabel("城市")
    ax.set_ylabel("线路数")
    ax.set_title("各城市地铁线路类型分布", fontsize=14, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(cities, rotation=45, ha="right")
    ax.legend(loc="upper right")

    plt.tight_layout()
    plt.savefig(
        os.path.join(CHARTS_DIR, "line_type_stacked.png"), dpi=150, bbox_inches="tight"
    )
    plt.close()


def plot_station_density_bar(data: list):
    """绘制站点密度对比柱状图"""
    print("[可视化] 生成站点密度对比柱状图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    # 按密度排序
    sorted_data = sorted(data, key=lambda x: x["station_density"])
    cities = [d["city_name"] for d in sorted_data]
    densities = [d["station_density"] for d in sorted_data]

    # 颜色渐变
    colors = plt.cm.RdYlGn(np.linspace(0.2, 0.8, len(cities)))

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(cities, densities, color=colors, alpha=0.85)

    ax.set_xlabel("站点密度 (站/km)")
    ax.set_title("各城市地铁站点密度对比", fontsize=14, fontweight="bold")

    for bar, density in zip(bars, densities):
        ax.text(
            bar.get_width() + 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"{density:.2f}",
            ha="left",
            va="center",
            fontsize=10,
        )

    plt.tight_layout()
    plt.savefig(
        os.path.join(CHARTS_DIR, "station_density_bar.png"),
        dpi=150,
        bbox_inches="tight",
    )
    plt.close()


def plot_transfer_bubble(data: list):
    """绘制换乘站比例气泡图"""
    print("[可视化] 生成换乘站比例气泡图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    fig, ax = plt.subplots(figsize=(12, 8))

    for d in data:
        x = d["station_count"]
        y = d["transfer_ratio"]
        size = d["line_count"] * 50  # 气泡大小与线路数成正比

        ax.scatter(x, y, s=size, alpha=0.6, edgecolors="black", linewidth=1)
        ax.annotate(d["city_name"], (x, y), fontsize=9, ha="center", va="center")

    ax.set_xlabel("站点数")
    ax.set_ylabel("换乘站比例 (%)")
    ax.set_title(
        "各城市地铁换乘站比例\n(气泡大小 = 线路数)", fontsize=14, fontweight="bold"
    )
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(
        os.path.join(CHARTS_DIR, "transfer_bubble.png"), dpi=150, bbox_inches="tight"
    )
    plt.close()


def plot_basic_charts():
    """生成所有基础统计图表"""
    data = load_data()
    plot_city_scale_bar(data)
    plot_line_type_stacked(data)
    plot_station_density_bar(data)
    plot_transfer_bubble(data)


if __name__ == "__main__":
    plot_basic_charts()
