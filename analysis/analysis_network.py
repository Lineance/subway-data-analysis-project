import sqlite3
import json
import os
import networkx as nx
from collections import defaultdict


DB_PATH = "subway.db"
DATA_DIR = "output/data"


def build_graph(conn: sqlite3.Connection, city_code: str) -> nx.Graph:
    cursor = conn.cursor()

    cursor.execute("""
        SELECT l.line_name, s.station_name, ls.sequence
        FROM line_station ls
        JOIN lines l ON ls.line_id = l.line_id
        JOIN stations s ON ls.station_id = s.station_id
        WHERE l.city_code = ?
        ORDER BY l.line_name, ls.sequence
    """, (city_code,))

    G = nx.Graph()
    line_stations = defaultdict(list)

    for line_name, station_name, sequence in cursor.fetchall():
        line_stations[line_name].append((sequence, station_name))

    for line_name, stations in line_stations.items():
        stations.sort()
        for i in range(len(stations) - 1):
            G.add_edge(stations[i][1], stations[i + 1][1], line=line_name)

    return G


def analyze_city_network(city_name: str, city_code: str, conn: sqlite3.Connection) -> dict:
    G = build_graph(conn, city_code)

    degree_centrality = nx.degree_centrality(G)
    betweenness_centrality = nx.betweenness_centrality(G)

    avg_path_length = 0
    if nx.is_connected(G):
        avg_path_length = nx.average_shortest_path_length(G)

    degree_top = sorted(degree_centrality.items(), key=lambda x: x[1], reverse=True)[:10]
    betweenness_top = sorted(betweenness_centrality.items(), key=lambda x: x[1], reverse=True)[:10]

    robustness = []
    G_copy = G.copy()
    for i in range(min(20, G.number_of_nodes())):
        if G_copy.number_of_nodes() == 0:
            break
        largest_cc = max(nx.connected_components(G_copy), key=len)
        robustness.append(len(largest_cc) / G.number_of_nodes())

        if G_copy.number_of_nodes() > 0:
            node_to_remove = max(G_copy.nodes(), key=lambda n: G_copy.degree(n))
            G_copy.remove_node(node_to_remove)

    return {
        "city": city_name,
        "city_code": city_code,
        "node_count": G.number_of_nodes(),
        "edge_count": G.number_of_edges(),
        "avg_path_length": avg_path_length,
        "degree_centrality_top": [(n, round(c, 4)) for n, c in degree_top],
        "betweenness_centrality_top": [(n, round(c, 4)) for n, c in betweenness_top],
        "robustness": robustness,
    }


def analyze_all():
    print("=" * 50)
    print("网络拓扑分析")
    print("=" * 50)

    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()
    cursor.execute("SELECT city_name, city_code FROM cities ORDER BY city_name")
    cities = cursor.fetchall()

    results = []
    for city_name, city_code in cities:
        print(f"\n[{city_name}] 分析中...")
        result = analyze_city_network(city_name, city_code, conn)
        results.append(result)

        print(f"  节点: {result['node_count']}, 边: {result['edge_count']}")
        print(f"  平均最短路径: {result['avg_path_length']:.2f}")
        print(f"  度中心性Top3: {result['degree_centrality_top'][:3]}")
        print(f"  介数中心性Top3: {result['betweenness_centrality_top'][:3]}")

    conn.close()

    filepath = os.path.join(DATA_DIR, "network_analysis.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存至 {filepath}")

    return results


if __name__ == "__main__":
    analyze_all()
