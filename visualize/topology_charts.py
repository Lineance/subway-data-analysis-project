import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


CHARTS_DIR = "output/charts/topology"


def plot_topology_distortion_bar(topo_data: list):
    print("[可视化] 生成拓扑变形系数柱状图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    for city in topo_data:
        if not city["lines"]:
            continue

        lines = city["lines"][:15]
        line_names = [l["line_name"] for l in lines]
        coeffs = [l["avg_distortion_coeff"] for l in lines]

        plt.figure(figsize=(10, 5))
        bars = plt.barh(range(len(line_names)), coeffs, color="teal", alpha=0.8)
        plt.yticks(range(len(line_names)), line_names)
        plt.xlabel("空间变形系数 (km/px)")
        plt.title(f"{city['city']}各线路拓扑坐标空间变形系数")
        plt.axvline(
            x=np.mean(coeffs),
            color="red",
            linestyle="--",
            label=f"均值: {np.mean(coeffs):.4f}",
        )
        plt.legend()
        plt.tight_layout()
        plt.savefig(
            os.path.join(CHARTS_DIR, f"topology_{city['city_code']}.png"), dpi=150
        )
        plt.close()


def plot_topology_vs_geo_scatter(topo_data: list):
    print("[可视化] 生成拓扑距离vs地理距离散点图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    fig, axes = plt.subplots(2, 5, figsize=(20, 8))
    axes = axes.flatten()

    for idx, city in enumerate(sorted(topo_data, key=lambda x: x["city"])):
        ax = axes[idx]
        all_topo = []
        all_geo = []

        for line in city["lines"]:
            for seg in line["segments"]:
                all_topo.append(seg["topo_dist_px"])
                all_geo.append(seg["geo_dist_km"])

        ax.scatter(all_topo, all_geo, s=5, alpha=0.3)
        ax.set_xlabel("拓扑距离 (px)")
        ax.set_ylabel("地理距离 (km)")
        ax.set_title(city["city"])

        if all_topo and all_geo:
            z = np.polyfit(all_topo, all_geo, 1)
            p = np.poly1d(z)
            x_line = np.linspace(min(all_topo), max(all_topo), 100)
            ax.plot(x_line, p(x_line), "r--", alpha=0.8)

    plt.suptitle("拓扑距离 vs 地理距离散点图", fontsize=16)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "topology_vs_geo_scatter.png"), dpi=150)
    plt.close()


def plot_compression_expansion(topo_data: list):
    print("[可视化] 生成最大压缩/拉伸区间图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    cities = []
    compress_coeffs = []
    expand_coeffs = []

    for city in topo_data:
        if not city["lines"]:
            continue
        cities.append(city["city"])
        max_compress = min(
            city["lines"], key=lambda x: x["max_compressed"]["distortion_coeff"]
        )
        max_expand = max(
            city["lines"], key=lambda x: x["max_expanded"]["distortion_coeff"]
        )
        compress_coeffs.append(max_compress["max_compressed"]["distortion_coeff"])
        expand_coeffs.append(max_expand["max_expanded"]["distortion_coeff"])

    x = range(len(cities))
    width = 0.35

    fig, ax = plt.subplots(figsize=(12, 6))
    bars1 = ax.bar(
        [i - width / 2 for i in x],
        compress_coeffs,
        width,
        label="最大压缩",
        color="blue",
        alpha=0.7,
    )
    bars2 = ax.bar(
        [i + width / 2 for i in x],
        expand_coeffs,
        width,
        label="最大拉伸",
        color="red",
        alpha=0.7,
    )

    ax.set_xlabel("城市")
    ax.set_ylabel("变形系数")
    ax.set_title("各城市地铁线路最大压缩/拉伸区间变形系数")
    ax.set_xticks(x)
    ax.set_xticklabels(cities, rotation=45)
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "compression_expansion.png"), dpi=150)
    plt.close()


def plot_topology_charts():
    from visualize import load_json

    topo_data = load_json("topology_analysis.json")
    plot_topology_distortion_bar(topo_data)
    plot_topology_vs_geo_scatter(topo_data)
    plot_compression_expansion(topo_data)
