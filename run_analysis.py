import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    print("=" * 60)
    print("地铁数据分析与可视化")
    print("=" * 60)

    os.makedirs("output/data", exist_ok=True)
    os.makedirs("output/charts/basic", exist_ok=True)
    os.makedirs("output/charts/name", exist_ok=True)
    os.makedirs("output/charts/network", exist_ok=True)
    os.makedirs("output/charts/geo", exist_ok=True)
    os.makedirs("output/charts/topology", exist_ok=True)
    os.makedirs("output/charts/cross_city", exist_ok=True)
    os.makedirs("output/charts/fingerprint", exist_ok=True)
    os.makedirs("output/charts/semantic", exist_ok=True)

    print("\n[Step 1] 基础统计分析")
    print("-" * 40)
    from analysis.analysis_basic_stats import analyze_all as analyze_basic

    analyze_basic()

    print("\n[Step 2] 命名密码分析")
    print("-" * 40)
    from analysis.analysis_name import analyze_all as analyze_names

    analyze_names()

    print("\n[Step 3] 网络拓扑分析")
    print("-" * 40)
    from analysis.analysis_network import analyze_all as analyze_network

    analyze_network()

    print("\n[Step 4] 地理扭曲分析")
    print("-" * 40)
    from analysis.analysis_geo import analyze_all as analyze_geo

    analyze_geo()

    print("\n[Step 5] 拓扑坐标空间变形分析")
    print("-" * 40)
    from analysis.analysis_topology_distortion import analyze_all as analyze_topology

    analyze_topology()

    print("\n[Step 6] 跨城市同名站分析")
    print("-" * 40)
    from analysis.analysis_cross_city import analyze_cross_city

    analyze_cross_city()

    print("\n[Step 7] 城市命名指纹分析")
    print("-" * 40)
    from analysis.analysis_city_fingerprint import analyze_all as analyze_fingerprint

    analyze_fingerprint()

    print("\n[Step 8] 命名语义网络分析")
    print("-" * 40)
    from analysis.analysis_semantic_network import analyze_all as analyze_semantic

    analyze_semantic()

    print("\n[Step 9] 生成可视化图表")
    print("-" * 40)
    from visualize.basic_charts import plot_basic_charts
    from visualize.name_charts import plot_name_charts
    from visualize.network_charts import plot_network_charts
    from visualize.geo_charts import plot_geo_charts
    from visualize.topology_charts import plot_topology_charts
    from visualize.cross_city_charts import plot_cross_city_charts
    from visualize.fingerprint_charts import plot_fingerprint_charts
    from visualize.semantic_charts import plot_semantic_charts

    plot_basic_charts()
    plot_name_charts()
    plot_network_charts()
    plot_geo_charts()
    plot_topology_charts()
    plot_cross_city_charts()
    plot_fingerprint_charts()
    plot_semantic_charts()

    print("\n" + "=" * 60)
    print("全部完成!")
    print("=" * 60)

    print("\n输出目录结构:")
    for root, dirs, files in os.walk("output"):
        level = root.replace("output", "").count(os.sep)
        indent = "  " * level
        print(f"{indent}{os.path.basename(root)}/")
        for f in sorted(files):
            print(f"{indent}  - {f}")


if __name__ == "__main__":
    main()
