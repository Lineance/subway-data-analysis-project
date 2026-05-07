import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from collections import Counter


plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


CHARTS_DIR = "output/charts/name"


def plot_name_wordcloud(name_data: list):
    print("[可视化] 生成词云...")
    all_chars = Counter()
    for city in name_data:
        for char, count in city["char_freq"]:
            if (
                len(char) == 1
                and char
                not in "的了是在有不人这中大为上个国我以要他时来用们生到作地于出会"
            ):
                all_chars[char] += count

    wc = WordCloud(
        width=800,
        height=400,
        background_color="white",
        font_path="C:/Windows/Fonts/simhei.ttf",
        max_words=100,
    )
    wc.generate_from_frequencies(all_chars)

    plt.figure(figsize=(10, 5))
    plt.imshow(wc, interpolation="bilinear")
    plt.axis("off")
    plt.title("地铁站名高频字词云", fontsize=16)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "name_wordcloud.png"), dpi=150)
    plt.close()


def plot_suffix_bar(name_data: list):
    print("[可视化] 生成通名柱状图...")
    cities = [d["city"] for d in name_data]
    suffixes = ["路", "街", "桥", "门", "园", "广场", "城", "站", "山", "口"]

    data = []
    for city in name_data:
        row = []
        for suffix in suffixes:
            row.append(city["suffix_count"].get(suffix, 0))
        data.append(row)

    fig, ax = plt.subplots(figsize=(12, 6))
    x = range(len(cities))
    width = 0.08

    for i, suffix in enumerate(suffixes):
        values = [data[j][i] for j in range(len(cities))]
        ax.bar([xi + i * width for xi in x], values, width, label=suffix)

    ax.set_xlabel("城市")
    ax.set_ylabel("出现次数")
    ax.set_title("各城市地铁站名通名词频统计")
    ax.set_xticks([xi + width * 4.5 for xi in x])
    ax.set_xticklabels(cities, rotation=45)
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "suffix_bar.png"), dpi=150)
    plt.close()


def plot_direction_radar(name_data: list):
    print("[可视化] 生成方位词雷达图...")
    directions = ["东", "西", "南", "北"]
    cities_data = name_data[:6]

    fig, axes = plt.subplots(2, 3, figsize=(12, 8), subplot_kw=dict(polar=True))
    axes = axes.flatten()

    for idx, city_data in enumerate(cities_data):
        ax = axes[idx]
        values = [city_data["direction_count"].get(d, 0) for d in directions]
        values.append(values[0])

        angles = [n / 4 * 2 * 3.14159 for n in range(4)]
        angles.append(angles[0])

        ax.plot(angles, values, "o-", linewidth=2)
        ax.fill(angles, values, alpha=0.25)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(directions)
        ax.set_title(city_data["city"], fontsize=12, fontweight="bold")

    plt.suptitle("各城市方位词分布雷达图", fontsize=16)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "direction_radar.png"), dpi=150)
    plt.close()


def plot_name_charts():
    from visualize import load_json

    name_data = load_json("name_analysis.json")
    plot_name_wordcloud(name_data)
    plot_suffix_bar(name_data)
    plot_direction_radar(name_data)
