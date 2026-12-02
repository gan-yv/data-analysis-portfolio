# 数据说明

- `stocks_sample_raw.csv`：从 Kaggle 公开数据集「S&P 500 stock data」(`all_stocks_5yr.csv`) 中抽取的 12 只代表性股票日线数据（2013–2018）。
  - 全量数据来源：https://www.kaggle.com/datasets/camnugent/sandp500
  - 字段：date, open, high, low, close, volume, Name
  - 抽取方式：`python -X utf8 03_machine_learning/make_sample.py <all_stocks_5yr.csv 的路径>`
- `features.csv`：由 `prepare_data.py` 生成的技术指标特征与次日涨跌标签。
