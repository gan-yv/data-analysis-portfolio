"""
从 Kaggle 全量股票数据(all_stocks_5yr.csv)中抽取少量代表性股票，生成可提交到 GitHub 的轻量样本。

全量数据来源：https://www.kaggle.com/datasets/camnugent/sandp500（S&P 500 5 年日线）
原始字段：date, open, high, low, close, volume, Name

用法：
    python -X utf8 03_machine_learning/make_sample.py "E:\\...\\all_stocks_5yr.csv"
"""
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
OUT = BASE / "data" / "stocks_sample_raw.csv"

# 候选股票：覆盖科技 / 金融 / 能源 / 医药 / 消费等不同行业，便于展示多样性与相关性
CANDIDATES = ["AAPL", "MSFT", "GOOGL", "AMZN", "FB", "NVDA", "JPM", "XOM", "JNJ", "KO", "WMT", "TSLA"]


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("请传入全量 CSV 路径，例如: python make_sample.py \"E:\\...\\all_stocks_5yr.csv\"")
    full_path = Path(sys.argv[1])
    if not full_path.exists():
        raise SystemExit(f"文件不存在: {full_path}")

    df = pd.read_csv(full_path)
    # 只保留候选股中真实存在的标的（不同数据集里 FB/META 等 ticker 可能不同）
    available = [t for t in CANDIDATES if (df["Name"] == t).any()]
    print("可用股票:", available)

    sample = df[df["Name"].isin(available)].sort_values(["Name", "date"]).reset_index(drop=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sample.to_csv(OUT, index=False)

    print(f"样本已保存 -> {OUT}（{len(sample):,} 行, {sample['Name'].nunique()} 只股票）")
    print("日期范围:", sample["date"].min(), "->", sample["date"].max())


if __name__ == "__main__":
    main()
