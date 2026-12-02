"""
对样本股票数据做特征工程，生成用于机器学习的技术指标特征与次日涨跌标签。

读取 data/stocks_sample_raw.csv，输出 data/features.csv。
所有特征都做「尺度无关」处理（除以价格 / 收益率 / z-score 等），
这样多只股票可以放在一起建模，不受绝对价格高低影响。
"""
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
RAW = BASE / "data" / "stocks_sample_raw.csv"
OUT = BASE / "data" / "features.csv"


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """相对强弱指标 RSI：衡量近期上涨力量 vs 下跌力量，取值 0~100，>70 通常视为超买。"""
    delta = close.diff()
    gain = delta.clip(lower=0)      # 上涨部分（正数）
    loss = -delta.clip(upper=0)     # 下跌部分（取正）
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs = avg_gain / avg_loss        # 相对强弱 = 平均涨幅 / 平均跌幅
    return 100 - 100 / (1 + rs)


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """对单只股票按时间顺序计算技术指标，并构造次日涨跌标签。"""
    df = df.sort_values("date").copy()
    close = df["close"]
    ret = close.pct_change()                     # 当日收益率

    ma5 = close.rolling(5).mean()
    ma20 = close.rolling(20).mean()
    vol20 = ret.rolling(20).std()                # 20 日收益波动率
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26                         # MACD 快慢线之差
    macd_signal = macd.ewm(span=9, adjust=False).mean()

    out = pd.DataFrame({
        "date": df["date"],
        "Name": df["Name"],
        "close": close,
        "ret": ret,                                                  # 当日收益率
        "ma_dev_5": close / ma5 - 1,                                 # 相对 5 日均线的偏离
        "ma_dev_20": close / ma20 - 1,                               # 相对 20 日均线的偏离
        "vol20": vol20,                                              # 20 日波动率
        "rsi14": rsi(close, 14),                                     # RSI 指标
        "macd_norm": macd / close,                                   # MACD 除以价格做归一化
        "macd_hist_norm": (macd - macd_signal) / close,              # MACD 柱状图归一化
        "mom5": close / close.shift(5) - 1,                          # 5 日动量
        "price_pos": (close - close.rolling(20).min())
                     / (close.rolling(20).max() - close.rolling(20).min()),  # 20 日价格位置 0~1
        "volume_z": (df["volume"] - df["volume"].rolling(20).mean())
                    / df["volume"].rolling(20).std(),                # 成交量 z-score
        "next_ret": close.shift(-1) / close - 1,                     # 次日收益率（标签与回测用）
    })
    out["target"] = (out["next_ret"] > 0).astype(int)  # 标签：次日上涨=1，下跌=0
    return out


def main() -> None:
    raw = pd.read_csv(RAW)
    # 逐只股票计算特征后拼接，避免 groupby.apply 对分组列的兼容性警告
    frames = []
    for name, g in raw.groupby("Name"):
        frames.append(build_features(g))
    feats = pd.concat(frames, ignore_index=True)
    feats = feats.dropna().reset_index(drop=True)  # 去掉滚动窗口计算产生的 NaN
    OUT.parent.mkdir(parents=True, exist_ok=True)
    feats.to_csv(OUT, index=False)

    print(f"特征已保存 -> {OUT}")
    print(f"行数: {len(feats):,}，股票数: {feats['Name'].nunique()}")
    print(f"次日上涨占比: {feats['target'].mean():.3f}")
    feat_cols = [c for c in feats.columns if c not in ("date", "Name", "close", "next_ret", "target")]
    print("特征列:", feat_cols)


if __name__ == "__main__":
    main()
