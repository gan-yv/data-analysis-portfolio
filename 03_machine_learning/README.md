# 03 · 股票数据分析与收益预测（机器学习）

对应 JD 能力：**机器学习、Python、数据处理**。

## 数据来源

真实公开数据：Kaggle「S&P 500 stock data」（2013–2018，500 只股票日线）。本项目抽取其中 12 只跨行业的代表性股票作为轻量样本，见 `data/stocks_sample_raw.csv`；全量数据来源与抽取方式见 `data/README.md`。

## 任务

用历史日线的技术指标预测「次日涨跌」。重点不是追求高准确率，而是展示规范的建模流程：时间序列切分防泄漏、与随机基线对比、时间序列交叉验证、回测式评估。

## 特征工程

收益率、相对均线偏离、波动率、RSI、MACD（归一化）、动量、价格位置、成交量 z-score，共 10 个尺度无关特征；标签为次日涨跌（上涨=1）。

## 运行方式

```powershell
python -X utf8 03_machine_learning/make_sample.py "E:\...\all_stocks_5yr.csv"   # 一次性抽取样本
python -X utf8 03_machine_learning/prepare_data.py                                # 特征工程
python -X utf8 03_machine_learning/train_eval.py                                  # 建模、评估、出图
```

## 结果摘要

三个模型（逻辑回归 / 随机森林 / 梯度提升）的时间序列交叉验证 AUC 约 0.52，测试集 AUC 约 0.50~0.51，且准确率（0.49~0.51）没有跑赢「全预测上涨」的朴素基线（0.548）。这说明仅靠日线技术指标难以稳定预测短期涨跌，符合有效市场常识。完整指标、ROC 曲线、特征重要性与回测曲线见 `output/`。

滚动回测（Walk-Forward，5 折，每折用此前全部数据重训）：梯度提升 AUC 0.52、准确率 0.53，结论与单次时间切分一致，评估更稳健。

注：梯度提升模型的简单回测在测试期内略优于买入持有（累计 1.42 vs 1.34），但只是单次样本期结果、统计上不稳健，不宜过度解读为可盈利策略。

## 技术栈

pandas / numpy / scikit-learn / matplotlib / seaborn。
