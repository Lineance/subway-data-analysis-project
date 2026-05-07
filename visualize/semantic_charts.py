import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx


plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


CHARTS_DIR = "output/charts/semantic"


def plot_semantic_network(semantic_data: list):
    print("[可视化] 生成语义网络图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    for city in semantic_data[:6]:
        G = nx.Graph()

        for edge in city["edges"][:30]:
            G.add_edge(edge["source"], edge["target"], weight=edge["weight"])

        if len(G.nodes()) == 0:
            continue

        node_sizes = []
        for node in G.nodes():
            freq = 1
            for n in city["nodes"]:
                if n["id"] == node:
                    freq = n["frequency"]
                    break
            node_sizes.append(freq * 100)

        plt.figure(figsize=(10, 8))
        pos = nx.spring_layout(G, k=2, iterations=50)

        nx.draw_networkx_edges(
            G, pos, alpha=0.3, width=[G[u][v]["weight"] * 0.5 for u, v in G.edges()]
        )
        nx.draw_networkx_nodes(
            G, pos, node_size=node_sizes, node_color="lightblue", alpha=0.8
        )
        nx.draw_networkx_labels(G, pos, font_size=10, font_family="SimHei")

        plt.title(f"{city['city']}地铁站名词共现网络", fontsize=14)
        plt.axis("off")
        plt.tight_layout()
        city_name_en = city["city"].replace(" ", "_")
        plt.savefig(os.path.join(CHARTS_DIR, f"semantic_{city_name_en}.png"), dpi=150)
        plt.close()


def plot_cooccurrence_bar(semantic_data: list):
    print("[可视化] 生成共现词对柱状图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    fig, axes = plt.subplots(2, 5, figsize=(20, 8))
    axes = axes.flatten()

    for idx, city in enumerate(sorted(semantic_data, key=lambda x: x["city"])):
        ax = axes[idx]
        top10 = city["top_cooccurrence"][:10]

        pairs = [f"{p['pair'][0]}+{p['pair'][1]}" for p in top10]
        counts = [p["count"] for p in top10]

        bars = ax.barh(range(len(pairs)), counts, color="teal", alpha=0.7)
        ax.set_yticks(range(len(pairs)))
        ax.set_yticklabels(pairs, fontsize=9)
        ax.set_title(city["city"], fontsize=11, fontweight="bold")
        ax.invert_yaxis()

    plt.suptitle("各城市站名词Top10共现词对", fontsize=16)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "cooccurrence_bar.png"), dpi=150)
    plt.close()


def plot_node_degree_distribution(semantic_data: list):
    print("[可视化] 生成节点度数分布图...")
    os.makedirs(CHARTS_DIR, exist_ok=True)

    fig, axes = plt.subplots(2, 5, figsize=(20, 8))
    axes = axes.flatten()

    for idx, city in enumerate(sorted(semantic_data, key=lambda x: x["city"])):
        ax = axes[idx]

        G = nx.Graph()
        for edge in city["edges"]:
            G.add_edge(edge["source"], edge["target"], weight=edge["weight"])

        degrees = [d for _, d in G.degree()]
        if degrees:
            ax.hist(
                degrees,
                bins=range(1, max(degrees) + 2),
                color="steelblue",
                alpha=0.7,
                edgecolor="black",
            )
            ax.set_xlabel("度数")
            ax.set_ylabel("节点数")
            ax.set_title(city["city"], fontsize=11, fontweight="bold")

    plt.suptitle("语义网络节点度数分布", fontsize=16)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "degree_distribution.png"), dpi=150)
    plt.close()


def plot_semantic_charts():
    from visualize import load_json

    semantic_data = load_json("semantic_network.json")
    plot_semantic_network(semantic_data)
    plot_cooccurrence_bar(semantic_data)
    plot_node_degree_distribution(semantic_data)
