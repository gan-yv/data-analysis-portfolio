# 数据分析作品集（Data Analysis Portfolio）

面向数据分析 / 大数据分析实习岗位的个人项目合集。每个项目对应招聘要求中的一项核心能力，均可复现，并附说明文档。

## 能力覆盖矩阵

| 招聘要求 | 对应项目 | 说明 | 状态 |
| --- | --- | --- | --- |
| A/B 实验 | [01_ab_test](01_ab_test) | 落地页改版实验：随机化检验、双样本 z 检验、置信区间、效应量、功效分析、多重比较校正 | ✅ 完成 |
| 数据库 / SQL | [02_sql_database](02_sql_database) | 数据库设计与复杂 SQL（JOIN / 窗口函数 / CTE / 留存与漏斗） | ✅ 完成 |
| Python | 贯穿所有项目 | pandas / numpy / scipy / statsmodels / matplotlib / sklearn / pyspark | ✅ 完成 |
| 机器学习 | [03_machine_learning](03_machine_learning) | 股票收益预测：特征工程、时间序列切分、多模型对比、回测评估 | ✅ 完成 |
| BI 看板（Tableau / Power BI） | [04_bi_dashboard](04_bi_dashboard) | Streamlit 可运行看板 + Power BI 数据模型、DAX 与设计文档 | ✅ 完成 |
| Excel 数据处理 | [05_excel_analysis](05_excel_analysis) | 公式（SUMIFS / IF 等）、汇总与原生图表分析示例 | ✅ 完成 |
| 大数据生态（Hadoop / Hive / Spark / Flink / Kafka / Redis） | [06_bigdata_stack](06_bigdata_stack) | PySpark ETL、Hive SQL、Kafka / Flink 流处理、Redis 缓存代码与架构 | ✅ 完成 |

## 项目成果速览

| 项目 | 一句话成果 |
| --- | --- |
| 01 A/B 实验 | 4 万用户实验：转化率 +1.46pp（95% CI 0.85–2.07pp，p<0.0001），客单价与会话时长无显著变化 |
| 02 数据库与 SQL | 5 表电商数仓 + 6 类业务查询（留存 / 漏斗 / RFM / 窗口函数 / 环比） |
| 03 股票机器学习 | 11 只真实股票，时间序列切分防泄漏，3 模型对比 + 回测评估 |
| 04 BI 看板 | Streamlit 可运行看板 + Power BI 数据模型 / DAX / 设计文档 |
| 05 Excel 分析 | 含 SUMIFS / IF 公式与原生柱状图的双 Sheet 工作簿 |
| 06 大数据生态 | PySpark / Hive / Kafka / Flink / Redis 代码与端到端架构 |

## 快速开始

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

说明：本仓库当前在宿主机 Anaconda 环境中存在 numpy/pandas 二进制不兼容，建议在独立 venv 中安装依赖后再运行各项目。

## 项目结构

```text
.
├── README.md                 # 总览 + 能力矩阵
├── ARCHITECTURE.md           # 整体设计与技能映射
├── requirements.txt          # 依赖清单
├── scripts/
│   └── py_to_ipynb.py        # 把 # %% 分隔的 .py 转成 .ipynb
├── 01_ab_test/               # A/B 实验
├── 02_sql_database/          # 数据库与 SQL
├── 03_machine_learning/      # 机器学习
├── 04_bi_dashboard/          # BI 看板
├── 05_excel_analysis/        # Excel 数据处理
└── 06_bigdata_stack/         # 大数据生态
```

每个项目目录下都有独立的 README，说明数据来源、分析方法与运行方式。

## 相关仓库

- [blood-hormone-neural-network](https://github.com/gan-yv/blood-hormone-neural-network)：生物启发神经网络（图注意力 + 激素调控）预测股票多步收益，含消融实验，独立维护。
