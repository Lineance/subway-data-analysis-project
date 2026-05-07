import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


CHARTS_DIR = "output/charts/fingerprint"


def plot_fingerprint_radar(fingerprint_data: list):
    print("[可视化] 生成城市命名指纹雷达图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    top_cities = fingerprint_data[:6]
    fig, axes = plt.subplots(2, 3, figsize=(15, 10), subplot_kw=dict(polar=True))
    axes = axes.flatten()

    for idx, city in enumerate(top_cities):
        ax = axes[idx]
        fingerprint = city["fingerprint"][:8]

        labels = [f["char"] for f in fingerprint]
        values = [f["specificity"] for f in fingerprint]
        values.append(values[0])

        angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
        angles.append(angles[0])

        ax.plot(angles, values, "o-", linewidth=2)
        ax.fill(angles, values, alpha=0.25)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(labels, fontsize=12)
        ax.set_title(city["city"], fontsize=14, fontweight="bold", pad=20)

    plt.suptitle("各城市命名特色字雷达图", fontsize=16, y=1.02)
    plt.tight_layout()
    plt.savefig(
        os.path.join(CHARTS_DIR, "fingerprint_radar.png"), dpi=150, bbox_inches="tight"
    )
    plt.close()


def plot_specificity_heatmap(fingerprint_data: list):
    print("[可视化] 生成特色字特异性热力图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    all_chars = set()
    for city in fingerprint_data:
        for f in city["fingerprint"][:10]:
            all_chars.add(f["char"])
    all_chars = sorted(all_chars)

    cities = [city["city"] for city in fingerprint_data]
    matrix = np.zeros((len(cities), len(all_chars)))

    for i, city in enumerate(fingerprint_data):
        for f in city["fingerprint"]:
            if f["char"] in all_chars:
                j = all_chars.index(f["char"])
                matrix[i, j] = f["specificity"]

    fig, ax = plt.subplots(figsize=(16, 8))
    im = ax.imshow(matrix, cmap="YlOrRd", aspect="auto")

    ax.set_xticks(range(len(all_chars)))
    ax.set_xticklabels(all_chars, fontsize=10)
    ax.set_yticks(range(len(cities)))
    ax.set_yticklabels(cities)

    plt.title("各城市特色字特异性热力图", fontsize=14)
    plt.colorbar(im, label="特异性指数")
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "specificity_heatmap.png"), dpi=150)
    plt.close()


def plot_top5_chars_bar(fingerprint_data: list):
    print("[可视化] 生成各城市Top5特色字柱状图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    fig, axes = plt.subplots(2, 5, figsize=(20, 8))
    axes = axes.flatten()

    for idx, city in enumerate(fingerprint_data):
        ax = axes[idx]
        top5 = city["fingerprint"][:5]
        chars = [f["char"] for f in top5]
        values = [f["specificity"] for f in top5]

        bars = ax.bar(range(len(chars)), values, color="coral", alpha=0.8)
        ax.set_xticks(range(len(chars)))
        ax.set_xticklabels(chars, fontsize=14)
        ax.set_title(city["city"], fontsize=12, fontweight="bold")
        ax.set_ylabel("特异性")

    plt.suptitle("各城市Top5命名特色字", fontsize=16)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "top5_chars_bar.png"), dpi=150)
    plt.close()


def plot_fingerprint_charts():
    from visualize import load_json

    fingerprint_data = load_json("city_fingerprint.json")
    plot_fingerprint_radar(fingerprint_data)
    plot_specificity_heatmap(fingerprint_data)
    plot_top5_chars_bar(fingerprint_data)
