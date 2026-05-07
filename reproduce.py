"""
复现脚本：中国城市地铁命名密码与网络拓扑诊断
运行方式：python reproduce.py

功能说明：
1. 爬取10个城市地铁数据
2. 清洗数据并存储
3. 运行8个分析模块
4. 生成46张可视化图表
5. 导出数据汇总表格
6. 输出分析报告
7. 启动交互可视化（可选）

报告中使用的图表：
- 基础统计分析：city_scale_bar.png, line_type_stacked.png, station_density_bar.png, transfer_bubble.png
- 命名密码分析：name_wordcloud.png, suffix_bar.png, fingerprint_radar.png
- 网络拓扑分析：network_shanghai.png, network_nanjing.png, robustness.png
- 拓扑变形分析：topology_shanghai.png, topology_nanjing.png, geo_scatter.png
- 跨城市同名站：top20_bar.png, pattern_pie.png
"""

import os
import sys
import io

# 设置标准输出编码为UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def main():
    print("=" * 60)
    print("中国城市地铁命名密码与网络拓扑诊断 - 复现脚本")
    print("=" * 60)

    # 设置工作目录
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    # Step 1: 爬取数据
    print("\n[Step 1/6] 爬取地铁数据...")
    print("-" * 40)
    print("城市列表：上海、北京、广州、深圳、成都、武汉、南京、杭州、重庆、西安")
    ret = os.system("python crawler.py")
    if ret != 0:
        print("爬取数据失败！")
        return

    # Step 2: 清洗数据
    print("\n[Step 2/6] 清洗数据...")
    print("-" * 40)
    ret = os.system("python cleaner.py")
    if ret != 0:
        print("清洗数据失败！")
        return

    # Step 3: 导入SQLite
    print("\n[Step 3/6] 导入SQLite数据库...")
    print("-" * 40)
    ret = os.system("python to_sqlite.py")
    if ret != 0:
        print("导入SQLite失败！")
        return

    # Step 4: 运行分析和可视化
    print("\n[Step 4/6] 运行数据分析和可视化...")
    print("-" * 40)
    print("分析模块：")
    print("  0. 基础统计分析（线路数、站点数、总里程）")
    print("  1. 命名密码分析（高频字、方位词、通名词）")
    print("  2. 网络拓扑分析（中心性、鲁棒性）")
    print("  3. 地理扭曲分析（拓扑vs地理距离）")
    print("  4. 拓扑坐标变形分析（官方拓扑图坐标vs经纬度）")
    print("  5. 跨城市同名站分析")
    print("  6. 城市命名指纹分析")
    print("  7. 命名语义网络分析")
    ret = os.system("python run_analysis.py")
    if ret != 0:
        print("分析失败！")
        return

    # Step 5: 导出数据汇总表格
    print("\n[Step 5/6] 导出数据汇总表格...")
    print("-" * 40)
    print("用于验证报告中数据的准确性")
    ret = os.system("python export_tables.py")
    if ret != 0:
        print("导出表格失败！")
        return

    print("\n" + "=" * 60)
    print("数据分析完成！")
    print("=" * 60)

    print("\n输出文件：")
    print("  - 报告.md              : 完整分析报告（主目录）")
    print("  - output/data/         : 8个分析数据(JSON)")
    print("  - output/charts/       : 46张可视化图表(PNG)")
    print("  - subway.db            : SQLite数据库")

    print("\n报告中使用的图表：")
    print("  基础统计分析：")
    print("    - output/charts/basic/city_scale_bar.png     : 各城市规模对比")
    print("    - output/charts/basic/line_type_stacked.png  : 线路类型分布")
    print("    - output/charts/basic/station_density_bar.png: 站点密度对比")
    print("    - output/charts/basic/transfer_bubble.png    : 换乘站比例气泡图")
    print("  命名密码分析：")
    print("    - output/charts/name/name_wordcloud.png    : 高频字词云")
    print("    - output/charts/name/suffix_bar.png        : 通名词柱状图")
    print("    - output/charts/fingerprint/fingerprint_radar.png : 命名指纹雷达图")
    print("  网络拓扑分析：")
    print("    - output/charts/network/network_shanghai.png : 上海网络拓扑图")
    print("    - output/charts/network/network_nanjing.png  : 南京网络拓扑图")
    print("    - output/charts/network/robustness.png       : 鲁棒性曲线")
    print("  拓扑变形分析：")
    print("    - output/charts/topology/topology_shanghai.png : 上海变形系数")
    print("    - output/charts/topology/topology_nanjing.png  : 南京变形系数")
    print("    - output/charts/geo/geo_scatter.png            : 经纬度分布图")
    print("  跨城市同名站：")
    print("    - output/charts/cross_city/top20_bar.png   : Top20柱状图")
    print("    - output/charts/cross_city/pattern_pie.png : 模式分类饼图")

    # Step 6: 启动交互可视化
    print("\n" + "=" * 60)
    print("是否启动交互可视化？")
    print("=" * 60)
    print("  交互可视化功能：")
    print("  - 中心性分析地图（节点大小=介数中心性）")
    print("  - 命名指纹地图（站点按特色字着色）")
    print("  - 真实地图底图 + 地铁线路叠加")
    print("  - 可缩放、拖拽、点击查看详情")
    print()
    print("  运行命令：streamlit run app.py")
    print("  访问地址：http://localhost:8501")
    print()

    # 询问是否启动
    choice = input("是否现在启动交互可视化？(y/n): ").strip().lower()
    if choice == "y":
        print("\n[Step 6/6] 启动交互可视化...")
        print("-" * 40)
        print("访问地址：http://localhost:8501")
        print("按 Ctrl+C 停止服务")
        os.system("streamlit run app.py")
    else:
        print("\n跳过交互可视化。")
        print("稍后可运行：streamlit run app.py")


if __name__ == "__main__":
    main()
