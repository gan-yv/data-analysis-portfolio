# 作品集整体设计

## 一条主线：从业务问题到数据结论

整个作品集围绕「电商 App 的注册 / 交易 / 行为」这一条业务主线展开，数据层共享一套逻辑，既降低理解成本，也让面试官看到端到端的完整链路：

```text
原始行为日志 ──► 数据仓库(SQL/Hive) ──► 指标计算(Spark/Python) ──► 分析(A/B、ML) ──► 看板(Streamlit/PowerBI/Excel)
                                      │
                                      └──► 实时流(Kafka/Flink) + 缓存(Redis)
```

## 技能 → 项目映射

| 技能 | 落地位置 | 关键交付物 |
| --- | --- | --- |
| A/B 实验 | 01_ab_test | 实验设计与统计检验全流程 |
| 数据库 / SQL | 02_sql_database | schema.sql + 复杂业务 SQL |
| Python | 全部项目 | pandas / scipy / statsmodels / sklearn |
| 机器学习 | 03_machine_learning | 建模流程 + 评估 + 解释 |
| BI 看板 | 04_bi_dashboard | Streamlit 应用 + Power BI 设计文档 |
| Excel | 05_excel_analysis | 带公式 / 透视表 / 图表的工作簿 |
| 大数据 | 06_bigdata_stack | PySpark / Hive / Kafka / Flink / Redis 代码与架构 |

## 约定

- 数据优先使用「可复现的模拟数据」或公开数据集，并在每个项目 README 中说明来源。
- 统计类项目强调置信区间、效应量与假设检验，而非只报准确率。
- 所有代码用 UTF-8 编码；Windows 下运行建议加 `python -X utf8`。

## 相关研究项目

除本作品集外，另有一个独立的生物启发神经网络研究项目：

- [blood-hormone-neural-network](https://github.com/gan-yv/blood-hormone-neural-network)：借鉴血液流动与激素调控机制设计深度时序模型，预测股票多步收益，并做模块消融实验。
