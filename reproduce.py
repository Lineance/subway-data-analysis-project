"""
复现脚本：中国城市地铁命名密码与网络拓扑诊断
运行方式：python reproduce.py
"""

import os
import sys


def main():
    print("=" * 60)
    print("中国城市地铁命名密码与网络拓扑诊断 - 复现脚本")
    print("=" * 60)

    # 设置工作目录
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    # Step 1: 爬取数据
    print("\n[Step 1] 爬取地铁数据...")
    print("-" * 40)
    os.system("python crawler.py")

    # Step 2: 清洗数据
    print("\n[Step 2] 清洗数据...")
    print("-" * 40)
    os.system("python cleaner.py")

    # Step 3: 导入SQLite
    print("\n[Step 3] 导入SQLite数据库...")
    print("-" * 40)
    os.system("python to_sqlite.py")

    # Step 4: 运行分析
    print("\n[Step 4] 运行数据分析...")
    print("-" * 40)
    os.system("python run_analysis.py")

    print("\n" + "=" * 60)
    print("复现完成！")
    print("=" * 60)

    print("\n输出文件：")
    print("  - 报告.md: 完整分析报告")
    print("  - output/data/: 分析数据(JSON)")
    print("  - output/charts/: 可视化图表(PNG)")
    print("  - docs/images/: 报告引用图表")


if __name__ == "__main__":
    main()
