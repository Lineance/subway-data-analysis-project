"""
地铁网络分析交互可视化
运行方式：streamlit run app.py
"""

import streamlit as st
import folium
from streamlit_folium import folium_static
import sqlite3
import json
import os

# 页面配置
st.set_page_config(page_title="地铁网络分析交互地图", page_icon="🚇", layout="wide")

# 数据库路径
DB_PATH = "subway.db"

# 城市中心坐标（近似）
CITY_CENTER = {
    "shanghai": [31.23, 121.47],
    "beijing": [39.90, 116.40],
    "nanjing": [32.06, 118.80],
    "guangzhou": [23.13, 113.26],
    "shenzhen": [22.54, 114.06],
    "chengdu": [30.57, 104.07],
    "wuhan": [30.59, 114.30],
    "hangzhou": [30.27, 120.15],
    "chongqing": [29.56, 106.55],
    "xian": [34.26, 108.94],
}

CITY_NAMES = {
    "shanghai": "上海",
    "beijing": "北京",
    "nanjing": "南京",
    "guangzhou": "广州",
    "shenzhen": "深圳",
    "chengdu": "成都",
    "wuhan": "武汉",
    "hangzhou": "杭州",
    "chongqing": "重庆",
    "xian": "西安",
}

# 线路颜色映射
LINE_COLORS = {
    "1号线": "#E3002A",
    "2号线": "#86B81C",
    "3号线": "#FCD600",
    "4号线": "#5A2B8D",
    "5号线": "#96499A",
    "6号线": "#D40068",
    "7号线": "#ED6F00",
    "8号线": "#009BD5",
    "9号线": "#87CAED",
    "10号线": "#C6AFD4",
    "11号线": "#7B2D26",
    "12号线": "#007A5E",
    "13号线": "#F99EC7",
    "14号线": "#6B2136",
    "15号线": "#BBA785",
    "16号线": "#2CD5C4",
    "17号线": "#B49158",
}


@st.cache_data
def load_station_data(city_code):
    """从SQLite加载站点数据"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 获取站点数据（去重）
    cursor.execute(
        """
        SELECT s.station_name, s.longitude, s.latitude, s.is_transfer,
               GROUP_CONCAT(DISTINCT l.line_name) as lines
        FROM stations s
        LEFT JOIN line_station ls ON s.station_id = ls.station_id
        LEFT JOIN lines l ON ls.line_id = l.line_id
        WHERE s.city_code = ?
        GROUP BY s.station_name
    """,
        (city_code,),
    )

    stations = []
    for row in cursor.fetchall():
        stations.append(
            {
                "name": row[0],
                "lon": row[1],
                "lat": row[2],
                "is_transfer": bool(row[3]),
                "lines": row[4].split(",") if row[4] else [],
            }
        )

    # 获取线路数据（去重）
    cursor.execute(
        """
        SELECT l.line_name, l.line_color, s.station_name, s.longitude, s.latitude, ls.sequence
        FROM (
            SELECT DISTINCT line_name, line_color, city_code, MIN(line_id) as min_id
            FROM lines
            WHERE city_code = ?
            GROUP BY line_name
        ) dl
        JOIN lines l ON l.line_id = dl.min_id
        JOIN line_station ls ON l.line_id = ls.line_id
        JOIN stations s ON ls.station_id = s.station_id
        ORDER BY l.line_name, ls.sequence
    """,
        (city_code,),
    )

    line_data = {}
    for row in cursor.fetchall():
        line_name = row[0]
        if line_name not in line_data:
            line_data[line_name] = {"color": row[1], "stations": []}
        # 避免重复站点
        station_names = [s["name"] for s in line_data[line_name]["stations"]]
        if row[2] not in station_names:
            line_data[line_name]["stations"].append(
                {"name": row[2], "lon": row[3], "lat": row[4]}
            )

    conn.close()
    return stations, line_data


@st.cache_data
def load_centrality_data(city_code):
    """加载中心性分析数据"""
    with open("output/data/network_analysis.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    for city in data:
        if city["city_code"] == city_code:
            centrality = {}
            for name, value in city["betweenness_centrality_top"]:
                centrality[name] = value
            return centrality
    return {}


@st.cache_data
def load_fingerprint_data(city_code):
    """加载命名指纹数据"""
    city_name = CITY_NAMES.get(city_code, "")
    with open("output/data/city_fingerprint.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    for city in data:
        if city["city"] == city_name:
            return city["fingerprint"][:5]
    return []


def create_centrality_map(city_code, selected_lines):
    """创建中心性分析地图"""
    stations, line_data = load_station_data(city_code)
    centrality = load_centrality_data(city_code)

    center = CITY_CENTER.get(city_code, [31.23, 121.47])
    m = folium.Map(
        location=center,
        zoom_start=12,
        tiles="https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}",
        attr="Google Maps",
    )

    # 绘制线路
    for line_name, line_info in line_data.items():
        if line_name not in selected_lines:
            continue

        coords = [(s["lat"], s["lon"]) for s in line_info["stations"]]
        color = line_info["color"] if line_info["color"] else "#3388ff"
        if not color.startswith("#"):
            color = "#" + color

        # 计算线路站点数
        station_count = len(line_info["stations"])

        folium.PolyLine(
            coords,
            weight=4,
            color=color,
            opacity=0.7,
            tooltip=f"<b>{line_name}</b> ({station_count}站)",
            popup=f"<b>{line_name}</b><br>站点数: {station_count}",
        ).add_to(m)

    # 绘制站点
    for station in stations:
        # 检查是否在选中的线路中
        if not any(line in selected_lines for line in station["lines"]):
            continue

        # 根据中心性设置大小
        if station["name"] in centrality:
            value = centrality[station["name"]]
            radius = value * 50 + 5
            color = "#FF4444"
            fill_opacity = 0.8
        else:
            radius = 3
            color = "#3388ff"
            fill_opacity = 0.6

        # 换乘站特殊标记
        if station["is_transfer"]:
            radius = max(radius, 8)
            color = "#FF0000"
            fill_opacity = 0.9

        # 创建弹出信息
        lines_str = ", ".join(station["lines"])
        if station["name"] in centrality:
            centrality_str = f"{centrality[station['name']]:.4f}"
            centrality_rank = list(centrality.keys()).index(station["name"]) + 1
            centrality_info = f"介数中心性: {centrality_str} (Top{centrality_rank})"
        else:
            centrality_info = "介数中心性: 未在Top10中"

        popup_html = f"""
        <div style='width:200px'>
            <b>{station["name"]}</b><br>
            线路: {lines_str}<br>
            {centrality_info}<br>
            换乘站: {"是" if station["is_transfer"] else "否"}
        </div>
        """

        folium.CircleMarker(
            location=[station["lat"], station["lon"]],
            radius=radius,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=fill_opacity,
            popup=folium.Popup(popup_html, max_width=250),
        ).add_to(m)

    return m


def create_fingerprint_map(city_code, selected_lines):
    """创建命名指纹地图"""
    stations, line_data = load_station_data(city_code)
    fingerprint = load_fingerprint_data(city_code)

    # 特色字颜色映射
    fingerprint_colors = ["#FF4444", "#44FF44", "#4444FF", "#FFFF44", "#FF44FF"]
    fingerprint_chars = [f["char"] for f in fingerprint]

    center = CITY_CENTER.get(city_code, [31.23, 121.47])
    m = folium.Map(
        location=center,
        zoom_start=12,
        tiles="https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}",
        attr="Google Maps",
    )

    # 绘制线路
    for line_name, line_info in line_data.items():
        if line_name not in selected_lines:
            continue

        coords = [(s["lat"], s["lon"]) for s in line_info["stations"]]
        color = line_info["color"] if line_info["color"] else "#3388ff"
        if not color.startswith("#"):
            color = "#" + color

        # 计算线路站点数
        station_count = len(line_info["stations"])

        folium.PolyLine(
            coords,
            weight=4,
            color=color,
            opacity=0.5,
            tooltip=f"<b>{line_name}</b> ({station_count}站)",
            popup=f"<b>{line_name}</b><br>站点数: {station_count}",
        ).add_to(m)

    # 绘制站点（按命名指纹着色）
    for station in stations:
        if not any(line in selected_lines for line in station["lines"]):
            continue

        # 检查站名是否包含特色字
        matched_char = None
        for i, char in enumerate(fingerprint_chars):
            if char in station["name"]:
                matched_char = char
                break

        if matched_char:
            idx = fingerprint_chars.index(matched_char)
            color = fingerprint_colors[idx]
            radius = 8
            fill_opacity = 0.8
        else:
            color = "#888888"
            radius = 3
            fill_opacity = 0.4

        # 换乘站特殊标记
        if station["is_transfer"]:
            radius = max(radius, 8)

        # 创建弹出信息
        lines_str = ", ".join(station["lines"])
        char_info = f"特色字: {matched_char}" if matched_char else "无特色字"
        popup_html = f"""
        <div style='width:200px'>
            <b>{station["name"]}</b><br>
            线路: {lines_str}<br>
            {char_info}<br>
            换乘站: {"是" if station["is_transfer"] else "否"}
        </div>
        """

        folium.CircleMarker(
            location=[station["lat"], station["lon"]],
            radius=radius,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=fill_opacity,
            popup=folium.Popup(popup_html, max_width=250),
        ).add_to(m)

    return m


def main():
    st.title("🚇 地铁网络分析交互地图")
    st.markdown("---")

    # 侧边栏
    with st.sidebar:
        st.header("设置")

        # 分析维度选择
        analysis_type = st.radio("分析维度", ["中心性分析", "命名指纹分析"])

        # 城市选择
        city_options = list(CITY_NAMES.values())
        selected_city_name = st.selectbox("选择城市", city_options)
        city_code = [k for k, v in CITY_NAMES.items() if v == selected_city_name][0]

        # 加载线路数据
        _, line_data = load_station_data(city_code)
        line_names = sorted(line_data.keys())

        # 线路筛选
        st.subheader("线路筛选")
        select_all = st.checkbox("全选", value=True)
        if select_all:
            selected_lines = st.multiselect("选择线路", line_names, default=line_names)
        else:
            selected_lines = st.multiselect("选择线路", line_names)

        # 显示统计
        st.markdown("---")
        st.subheader("统计信息")
        stations, _ = load_station_data(city_code)
        filtered_stations = [
            s for s in stations if any(line in selected_lines for line in s["lines"])
        ]
        transfer_count = sum(1 for s in filtered_stations if s["is_transfer"])

        st.metric("站点数", len(filtered_stations))
        st.metric("线路数", len(selected_lines))
        st.metric("换乘站", transfer_count)

    # 主界面
    if analysis_type == "中心性分析":
        st.subheader(f"{selected_city_name} - 介数中心性分析")
        st.markdown("""
        **节点大小** = 介数中心性数值（越大越重要）
        **红色节点** = 换乘站
        **蓝色节点** = 普通站
        """)

        m = create_centrality_map(city_code, selected_lines)
        folium_static(m, width=1200, height=600)

        # 显示Top10
        centrality = load_centrality_data(city_code)
        if centrality:
            st.subheader("介数中心性 Top10")
            top10 = sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:10]
            for i, (name, value) in enumerate(top10, 1):
                st.write(f"{i}. **{name}**: {value:.4f}")

    elif analysis_type == "命名指纹分析":
        st.subheader(f"{selected_city_name} - 命名指纹分析")
        st.markdown("""
        **彩色节点** = 包含特色字的站点
        **灰色节点** = 不包含特色字的站点
        """)

        m = create_fingerprint_map(city_code, selected_lines)
        folium_static(m, width=1200, height=600)

        # 显示特色字
        fingerprint = load_fingerprint_data(city_code)
        if fingerprint:
            st.subheader("城市命名指纹")
            fingerprint_colors = ["🔴", "🟢", "🔵", "🟡", "🟣"]
            for i, f in enumerate(fingerprint[:5]):
                st.write(
                    f"{fingerprint_colors[i]} **{f['char']}** (特异性: {f['specificity']:.2f})"
                )


if __name__ == "__main__":
    main()
