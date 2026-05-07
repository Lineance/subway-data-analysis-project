import os
import sqlite3
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from collections import defaultdict


plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


CHARTS_DIR = "output/charts/network"
DB_PATH = "subway.db"


def plot_network_topology(network_data: list):
    print("[可视化] 生成网络拓扑图...")
    conn = sqlite3.connect(DB_PATH)

    for city in network_data[:3]:
        city_code = city["city_code"]
        city_name = city["city"]

        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT l.line_name, s.station_name, ls.sequence
            FROM line_station ls
            JOIN lines l ON ls.line_id = l.line_id
            JOIN stations s ON ls.station_id = s.station_id
            WHERE l.city_code = ?
            ORDER BY l.line_name, ls.sequence
        """,
            (city_code,),
        )

        G = nx.Graph()
        line_stations = defaultdict(list)
        for line_name, station_name, sequence in cursor.fetchall():
            line_stations[line_name].append((sequence, station_name))

        for line_name, stations in line_stations.items():
            stations.sort()
            for i in range(len(stations) - 1):
                G.add_edge(stations[i][1], stations[i + 1][1])

        betweenness = nx.betweenness_centrality(G)
        node_sizes = [betweenness.get(n, 0) * 3000 + 50 for n in G.nodes()]

        plt.figure(figsize=(12, 10))
        pos = nx.spring_layout(G, k=0.3, iterations=50)
        nx.draw_networkx_edges(G, pos, alpha=0.3, width=0.5)
        nx.draw_networkx_nodes(
            G, pos, node_size=node_sizes, node_color="lightblue", alpha=0.8
        )
        nx.draw_networkx_labels(G, pos, font_size=6, font_family="SimHei")
        plt.title(f"{city_name}地铁网络拓扑图（节点大小∝介数中心性）", fontsize=14)
        plt.axis("off")
        plt.tight_layout()
        plt.savefig(os.path.join(CHARTS_DIR, f"network_{city_code}.png"), dpi=150)
        plt.close()

    conn.close()


def plot_centrality_bar(network_data: list):
    print("[可视化] 生成中心性柱状图...")
    for city in network_data[:3]:
        top10 = city["betweenness_centrality_top"][:10]
        stations = [t[0] for t in top10]
        values = [t[1] for t in top10]

        plt.figure(figsize=(10, 5))
        plt.barh(range(len(stations)), values, color="steelblue")
        plt.yticks(range(len(stations)), stations)
        plt.xlabel("介数中心性")
        plt.title(f"{city['city']}地铁站介数中心性Top10")
        plt.tight_layout()
        plt.savefig(
            os.path.join(CHARTS_DIR, f"centrality_{city['city_code']}.png"), dpi=150
        )
        plt.close()


def plot_robustness(network_data: list):
    print("[可视化] 生成鲁棒性曲线...")
    plt.figure(figsize=(10, 6))

    for city in network_data:
        robustness = city["robustness"]
        plt.plot(
            range(len(robustness)),
            robustness,
            marker="o",
            label=city["city"],
            markersize=4,
        )

        ax = plt.gca()
        xticks = list(range(0, len(robustness), 5))
        ax.set_xticks(xticks)

    plt.xlabel("移除节点数")
    plt.ylabel("最大连通分量比例")
    plt.title("各城市地铁网络鲁棒性曲线")
    plt.legend(bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "robustness.png"), dpi=150)
    plt.close()


def plot_network_charts():
    from visualize import load_json

    network_data = load_json("network_analysis.json")
    plot_network_topology(network_data)
    plot_centrality_bar(network_data)
    plot_robustness(network_data)
