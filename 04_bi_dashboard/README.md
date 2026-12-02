# 04 · BI 看板设计与交付

对应 JD 能力：**BI 可视化工具（Tableau / Power BI）、看板设计与交付**。

## 两套交付

1. 可运行、可部署的看板：`app.py`（Streamlit），本机直接 `streamlit run`，也可部署到 Streamlit Community Cloud。
2. Power BI 交付物：数据模型、DAX 度量、看板设计文档（`powerbi/` 目录）。本机未装 Power BI Desktop，故提供可直接导入的数据与文档。

## 数据来源

由 `prepare_dashboard_data.py` 从 02 项目 SQLite 数据库聚合生成（模拟电商数据），输出到 `data/` 目录。

## 运行方式

```powershell
python -X utf8 04_bi_dashboard/prepare_dashboard_data.py   # 生成看板 CSV
streamlit run 04_bi_dashboard/app.py                       # 启动看板
```

## 目录结构

```text
04_bi_dashboard/
├── app.py                      # Streamlit 看板
├── prepare_dashboard_data.py   # 从 SQLite 聚合出看板 CSV
├── data/                       # KPI、日销售、类目、地区、漏斗
├── powerbi/                    # Power BI 数据模型、DAX、设计文档
└── README.md
```
