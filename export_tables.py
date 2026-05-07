"""
导出汇总数据表格分析
用于验证报告中数据的准确性
"""

import json
import os
import sys
import io
import csv

# 设置标准输出编码为UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def load_json(filepath):
    """加载JSON文件"""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def export_name_analysis():
    """导出命名密码分析数据"""
    data = load_json("output/data/name_analysis.json")

    print("=" * 60)
    print("1. 命名密码分析数据")
    print("=" * 60)

    # 1.1 各城市站名统计
    print("\n1.1 各城市站名统计")
    print("-" * 60)
    print(
        f"{'城市':<8} {'站点数':<8} {'平均字数':<10} {'Top1高频字':<15} {'Top2高频字':<15} {'Top3高频字':<15}"
    )
    print("-" * 60)
    for city in data:
        top1 = city["char_freq"][0] if len(city["char_freq"]) > 0 else ("", 0)
        top2 = city["char_freq"][1] if len(city["char_freq"]) > 1 else ("", 0)
        top3 = city["char_freq"][2] if len(city["char_freq"]) > 2 else ("", 0)
        print(
            f"{city['city']:<8} {city['station_count']:<8} {city['avg_name_length']:<10.2f} {top1[0]}({top1[1]}){'':<5} {top2[0]}({top2[1]}){'':<5} {top3[0]}({top3[1]})"
        )

    # 1.2 全局高频字Top20
    print("\n1.2 全局高频字Top20")
    print("-" * 60)
    all_chars = {}
    for city in data:
        for char, count in city["char_freq"]:
            all_chars[char] = all_chars.get(char, 0) + count
    sorted_chars = sorted(all_chars.items(), key=lambda x: x[1], reverse=True)[:20]
    for i, (char, count) in enumerate(sorted_chars, 1):
        print(f"{i:<4} {char:<4} {count}")

    return data


def export_network_analysis():
    """导出网络拓扑分析数据"""
    data = load_json("output/data/network_analysis.json")

    print("\n" + "=" * 60)
    print("2. 网络拓扑分析数据")
    print("=" * 60)

    # 2.1 网络规模统计
    print("\n2.1 网络规模统计")
    print("-" * 60)
    print(f"{'城市':<8} {'节点数':<8} {'边数':<8} {'平均最短路径':<15}")
    print("-" * 60)
    for city in data:
        print(
            f"{city['city']:<8} {city['node_count']:<8} {city['edge_count']:<8} {city['avg_path_length']:<15.2f}"
        )

    # 2.2 介数中心性Top3
    print("\n2.2 介数中心性Top3")
    print("-" * 60)
    print(f"{'城市':<8} {'Top1':<20} {'Top2':<20} {'Top3':<20}")
    print("-" * 60)
    for city in data:
        top1 = city["betweenness_centrality_top"][0]
        top2 = city["betweenness_centrality_top"][1]
        top3 = city["betweenness_centrality_top"][2]
        print(
            f"{city['city']:<8} {top1[0]}({top1[1]:.2f}){'':<5} {top2[0]}({top2[1]:.2f}){'':<5} {top3[0]}({top3[1]:.2f})"
        )

    return data


def export_topology_analysis():
    """导出拓扑坐标变形分析数据"""
    data = load_json("output/data/topology_analysis.json")

    print("\n" + "=" * 60)
    print("3. 拓扑坐标变形分析数据")
    print("=" * 60)

    # 3.1 各城市变形最大线路
    print("\n3.1 各城市变形最大线路")
    print("-" * 60)
    print(f"{'城市':<8} {'变形最大线路':<15} {'变形系数':<10}")
    print("-" * 60)
    for city in data:
        if city["lines"]:
            top_line = city["lines"][0]
            print(
                f"{city['city']:<8} {top_line['line_name']:<15} {top_line['avg_distortion_coeff']:<10.4f}"
            )

    # 3.2 上海和南京详细数据
    print("\n3.2 上海和南京拓扑变形详细数据")
    print("-" * 60)
    for city in data:
        if city["city"] in ["上海", "南京"]:
            print(f"\n{city['city']}:")
            for line in city["lines"][:3]:
                print(
                    f"  {line['line_name']}: 变形系数{line['avg_distortion_coeff']:.4f}"
                )

    return data


def export_cross_city_analysis():
    """导出跨城市同名站分析数据"""
    data = load_json("output/data/cross_city_analysis.json")

    print("\n" + "=" * 60)
    print("4. 跨城市同名站分析数据")
    print("=" * 60)

    # 4.1 Top20跨城市同名站
    print("\n4.1 Top20跨城市同名站")
    print("-" * 60)
    print(f"{'排名':<6} {'站名':<15} {'出现城市数':<10} {'城市列表'}")
    print("-" * 60)
    for i, item in enumerate(data["top20"][:20], 1):
        cities = ", ".join(item["cities"])
        print(f"{i:<6} {item['name']:<15} {item['count']:<10} {cities}")

    return data


def export_fingerprint_analysis():
    """导出城市命名指纹分析数据"""
    data = load_json("output/data/city_fingerprint.json")

    print("\n" + "=" * 60)
    print("5. 城市命名指纹分析数据")
    print("=" * 60)

    # 5.1 各城市命名指纹Top5
    print("\n5.1 各城市命名指纹Top5")
    print("-" * 60)
    print(
        f"{'城市':<8} {'特色字1':<8} {'特色字2':<8} {'特色字3':<8} {'特色字4':<8} {'特色字5':<8}"
    )
    print("-" * 60)
    for city in data:
        chars = [f["char"] for f in city["fingerprint"][:5]]
        print(
            f"{city['city']:<8} {chars[0]:<8} {chars[1]:<8} {chars[2]:<8} {chars[3]:<8} {chars[4]:<8}"
        )

    return data


def export_all_tables():
    """导出所有数据表格"""
    print("=" * 60)
    print("报告数据汇总验证")
    print("=" * 60)

    # 切换到项目目录
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    # 导出各分析数据
    name_data = export_name_analysis()
    network_data = export_network_analysis()
    topo_data = export_topology_analysis()
    cross_data = export_cross_city_analysis()
    fingerprint_data = export_fingerprint_analysis()

    print("\n" + "=" * 60)
    print("数据验证完成！")
    print("=" * 60)

    return {
        "name": name_data,
        "network": network_data,
        "topology": topo_data,
        "cross_city": cross_data,
        "fingerprint": fingerprint_data,
    }


if __name__ == "__main__":
    export_all_tables()
