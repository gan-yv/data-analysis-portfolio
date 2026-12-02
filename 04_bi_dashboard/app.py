"""
电商经营看板（Streamlit 版）
===========================
功能：核心 KPI、每日销售趋势、类目 GMV 结构、地区对比、转化漏斗。
数据：data/ 目录下的聚合 CSV，由 prepare_dashboard_data.py 生成（源自 02 项目 SQLite 数据库）。

本地运行：
    streamlit run 04_bi_dashboard/app.py
部署：把本仓库推到 GitHub 后，可在 Streamlit Community Cloud 直接部署此文件。
"""
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

# 目录约定：以本脚本位置为基准，找 data/ 目录
BASE = Path(__file__).resolve().parent
DATA = BASE / "data"

# 页面基础配置：标题、图标、宽屏布局
st.set_page_config(page_title="电商经营看板", page_icon="📊", layout="wide")


@st.cache_data
def load_data() -> tuple:
    """加载全部看板数据；@st.cache_data 让数据只在首次加载时读盘，后续交互直接用缓存。"""
    kpi = pd.read_csv(DATA / "kpi.csv").iloc[0]       # 取单行 KPI，返回 Series
    daily = pd.read_csv(DATA / "daily_sales.csv")
    category = pd.read_csv(DATA / "category_monthly.csv")
    region = pd.read_csv(DATA / "region_sales.csv")
    funnel = pd.read_csv(DATA / "funnel.csv")
    return kpi, daily, category, region, funnel


kpi, daily, category, region, funnel = load_data()

# ---------- 侧边栏：筛选器 ----------
st.sidebar.header("筛选器")

# 日期范围：默认全区间
daily["date_dt"] = pd.to_datetime(daily["date"])
min_date = daily["date_dt"].min()
max_date = daily["date_dt"].max()
date_range = st.sidebar.date_input(
    "日期范围",
    value=[min_date, max_date],
    min_value=min_date,
    max_value=max_date,
)

# 类目多选：默认全选
all_categories = sorted(category["category"].unique())
selected_categories = st.sidebar.multiselect("类目", all_categories, default=all_categories)

# 按筛选条件过滤数据（用户交互时 Streamlit 会重跑脚本）
if len(date_range) == 2:
    daily_f = daily[
        (daily["date_dt"] >= pd.Timestamp(date_range[0]))
        & (daily["date_dt"] <= pd.Timestamp(date_range[1]))
    ]
else:
    daily_f = daily
category_f = category[category["category"].isin(selected_categories)]

# ---------- 页面标题 ----------
st.title("📊 电商经营看板")
st.caption("数据为模拟电商数据（见 02_sql_database），用于展示看板设计与交付能力。")

# ---------- KPI 指标卡片 ----------
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("总 GMV", f"¥{kpi['gmv']:,.0f}")
c2.metric("订单数", f"{kpi['orders']:,}")
c3.metric("注册用户", f"{kpi['users']:,}")
c4.metric("转化率（注册→首单）", f"{kpi['conversion']:.1%}")
c5.metric("客单价", f"¥{kpi['aov']:,.2f}")

# ---------- 图表区：第一行 ----------
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("每日 GMV 趋势")
    fig_daily = px.line(daily_f, x="date", y="gmv", labels={"gmv": "GMV", "date": "日期"})
    st.plotly_chart(fig_daily, use_container_width=True)

with col_right:
    st.subheader("各类目 GMV 趋势（月度）")
    fig_category = px.area(
        category_f, x="month", y="gmv", color="category",
        labels={"gmv": "GMV", "month": "月份"},
    )
    st.plotly_chart(fig_category, use_container_width=True)

# ---------- 图表区：第二行 ----------
col_left2, col_right2 = st.columns(2)

with col_left2:
    st.subheader("地区 GMV 对比")
    fig_region = px.bar(region, x="region", y="gmv", labels={"gmv": "GMV", "region": "地区"})
    st.plotly_chart(fig_region, use_container_width=True)

with col_right2:
    st.subheader("转化漏斗")
    fig_funnel = px.funnel(funnel, x="users", y="stage")
    st.plotly_chart(fig_funnel, use_container_width=True)
