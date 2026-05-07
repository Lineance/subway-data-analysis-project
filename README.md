# 中国城市地铁命名密码与网络拓扑诊断

## 项目概述

本项目对中国10个主要城市的地铁系统进行全面的数据分析，涵盖数据爬取、存储、清洗、分析与可视化全流程。

### 研究城市

北京、上海、广州、深圳、成都、武汉、南京、杭州、重庆、西安

### 分析维度

1. **基础统计分析**：线路数、站点数、总里程、站点密度、换乘站比例
2. **命名密码分析**：高频字、方位词、通名词统计，城市命名指纹，跨城市同名站分析
3. **网络拓扑分析**：中心性、鲁棒性、拓扑坐标变形

## 项目结构

```
subway-project/
├── analysis/                    # 分析脚本
│   ├── analysis_basic_stats.py  # 基础统计分析
│   ├── analysis_name.py         # 命名密码分析
│   ├── analysis_network.py      # 网络拓扑分析
│   ├── analysis_geo.py          # 地理扭曲分析
│   ├── analysis_topology_distortion.py  # 拓扑坐标变形
│   ├── analysis_cross_city.py   # 跨城市同名站
│   ├── analysis_city_fingerprint.py     # 城市命名指纹
│   └── analysis_semantic_network.py     # 命名语义网络
├── visualize/                   # 可视化脚本
│   ├── basic_charts.py          # 基础统计图表
│   ├── name_charts.py           # 命名分析图表
│   ├── network_charts.py        # 网络拓扑图表
│   ├── geo_charts.py            # 地理分析图表
│   ├── topology_charts.py       # 拓扑变形图表
│   ├── cross_city_charts.py     # 跨城市同名站图表
│   ├── fingerprint_charts.py    # 城市指纹图表
│   └── semantic_charts.py       # 语义网络图表
├── data/                        # 数据目录
│   ├── raw/                     # 原始JSON数据
│   └── processed/               # 清洗后数据
├── output/                      # 输出目录
│   ├── data/                    # 分析数据(JSON)
│   └── charts/                  # 可视化图表(PNG)
├── docs/                        # 项目报告
├── crawler.py                   # 数据爬取
├── cleaner.py                   # 数据清洗
├── to_sqlite.py                 # SQLite入库
├── run_analysis.py              # 一键运行分析
├── export_tables.py             # 导出数据表格
├── app.py                       # 交互可视化(Streamlit)
├── reproduce.py                 # 完整复现脚本
├── 报告.md                      # 完整分析报告
└── subway.db                    # SQLite数据库
```

## 快速开始

### 安装依赖

```bash
# 使用uv安装依赖
uv sync

# 或使用pip安装
pip install requests jieba networkx matplotlib seaborn wordcloud streamlit folium streamlit-folium pandas numpy
```

### 运行分析

```bash
# 方式1：完整复现（推荐）
python reproduce.py

# 方式2：分步运行
python crawler.py        # 爬取数据
python cleaner.py        # 清洗数据
python to_sqlite.py      # 导入SQLite
python run_analysis.py   # 运行分析+可视化

# 方式3：启动交互可视化
streamlit run app.py
```

### 查看报告

- 打开 `报告.md` 查看完整分析报告
- 访问 http://localhost:8501 查看交互可视化

## 输出文件

### 分析数据

| 文件 | 说明 |
|------|------|
| `output/data/basic_stats.json` | 基础统计数据 |
| `output/data/name_analysis.json` | 命名分析数据 |
| `output/data/network_analysis.json` | 网络拓扑数据 |
| `output/data/geo_analysis.json` | 地理扭曲数据 |
| `output/data/topology_analysis.json` | 拓扑变形数据 |
| `output/data/cross_city_analysis.json` | 跨城市同名站 |
| `output/data/city_fingerprint.json` | 城市命名指纹 |
| `output/data/semantic_network.json` | 语义网络数据 |

### 可视化图表

| 目录 | 图表数量 | 说明 |
|------|----------|------|
| `output/charts/basic/` | 4张 | 基础统计图表 |
| `output/charts/name/` | 3张 | 命名分析图表 |
| `output/charts/network/` | 7张 | 网络拓扑图表 |
| `output/charts/geo/` | 11张 | 地理分析图表 |
| `output/charts/topology/` | 12张 | 拓扑变形图表 |
| `output/charts/cross_city/` | 3张 | 跨城市同名站图表 |
| `output/charts/fingerprint/` | 3张 | 城市指纹图表 |
| `output/charts/semantic/` | 8张 | 语义网络图表 |

## 技术栈

- **数据采集**：requests
- **数据存储**：SQLite, JSON
- **数据分析**：jieba, networkx
- **数据可视化**：matplotlib, seaborn, wordcloud
- **交互可视化**：streamlit, folium
- **包管理**：uv

## 主要发现

### 基础统计

- 上海总里程最长（949.57km），西安最短（392.39km）
- 深圳站点密度最高（0.60站/km），杭州最低（0.35站/km）
- 上海换乘站比例最高（32.5%），南京最低（12.9%）

### 命名密码

- "路"是最普遍的通名词（634次）
- 各城市有独特的命名指纹，反映地域文化特征
- 奥体中心出现在5个城市，是最普遍的跨城市同名站

### 网络拓扑

- 成都网络效率最高（平均路径11.99）
- 深圳车公庙中心性最高（0.38）
- 城际线路在地铁图上被大幅压缩

## 许可证

本项目仅供学术研究使用。
