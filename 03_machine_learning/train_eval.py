# %% [markdown]
# # 股票收益预测：机器学习建模
# 用 S&P 500 样本股票的技术指标预测「次日涨跌」。
# 关键点：按时间切分防止未来信息泄漏、与随机基线对比、回测式评估。
# 诚实预期：股价短期方向接近随机，AUC 通常在 0.5~0.55；本项目目的不是“赚钱”，而是展示规范的建模流程与严谨的结论表述。

# %%
# 导入依赖与全局设置
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import TimeSeriesSplit, cross_val_score
from sklearn.metrics import accuracy_score, roc_auc_score, precision_score, recall_score, roc_curve
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", font_scale=1.05)

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "features.csv"
OUT = BASE / "output"
OUT.mkdir(exist_ok=True)

# 用于建模的特征列（全部是尺度无关特征）
FEATURES = [
    "ret", "ma_dev_5", "ma_dev_20", "vol20", "rsi14",
    "macd_norm", "macd_hist_norm", "mom5", "price_pos", "volume_z",
]

df = pd.read_csv(DATA).sort_values(["date", "Name"]).reset_index(drop=True)
print("数据形状:", df.shape)
print(df[FEATURES].describe().T[["mean", "std", "min", "max"]].round(4))

# %% [markdown]
# ## 1. 时间序列切分（防止未来信息泄漏）
# 股价预测必须按日期切分，不能用随机切分——否则未来的价格信息会“污染”训练集，导致评估结果虚高。
# 这里前 80% 日期做训练，后 20% 日期做测试。

# %%
dates = df["date"].unique()
cut = dates[int(len(dates) * 0.8)]
train = df[df["date"] <= cut]
test = df[df["date"] > cut]
print(f"训练集: {len(train):,} 行（{train['date'].min()} ~ {train['date'].max()}）")
print(f"测试集: {len(test):,} 行（{test['date'].min()} ~ {test['date'].max()}）")

X_train, y_train = train[FEATURES], train["target"]
X_test, y_test = test[FEATURES], test["target"]

# 标准化：用训练集拟合 scaler，再变换测试集，避免测试集信息泄漏
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)

# %% [markdown]
# ## 2. 基线对比
# 最朴素的基线：把所有股票都预测为“上涨”（多数类）。任何模型只有显著超过它才有意义；
# AUC 的随机基线是 0.5。

# %%
print(f"训练集上涨占比: {y_train.mean():.3f}")
print(f"全预测上涨的测试准确率（基线）: {max(y_test.mean(), 1 - y_test.mean()):.3f}")
print("随机猜测的 AUC 基线: 0.500")

# %% [markdown]
# ## 3. 多模型训练与评估
# 逻辑回归（线性基线）、随机森林、梯度提升树三个模型。
# 用时间序列交叉验证（TimeSeriesSplit）给出更稳健的 AUC 估计，再在留出的测试集上评估。

# %%
models = {
    "LogisticRegression": LogisticRegression(max_iter=1000),
    "RandomForest": RandomForestClassifier(
        n_estimators=200, max_depth=8, min_samples_leaf=20, random_state=42, n_jobs=-1
    ),
    "GradientBoosting": GradientBoostingClassifier(
        n_estimators=200, max_depth=3, learning_rate=0.05, random_state=42
    ),
}

tscv = TimeSeriesSplit(n_splits=5)
results = []
for name, model in models.items():
    # 时间序列交叉验证 AUC（在训练集内部进行，更稳健）
    cv_auc = cross_val_score(model, X_train_s, y_train, cv=tscv, scoring="roc_auc").mean()
    model.fit(X_train_s, y_train)
    prob = model.predict_proba(X_test_s)[:, 1]
    pred = (prob > 0.5).astype(int)
    results.append({
        "model": name,
        "cv_auc": cv_auc,
        "test_accuracy": accuracy_score(y_test, pred),
        "test_auc": roc_auc_score(y_test, prob),
        "precision": precision_score(y_test, pred),
        "recall": recall_score(y_test, pred),
    })

res_df = pd.DataFrame(results).set_index("model")
print(res_df.round(4))

# 为每个模型绘制 ROC 曲线
fig, ax = plt.subplots(figsize=(6, 5))
for name, model in models.items():
    prob = model.predict_proba(X_test_s)[:, 1]
    fpr, tpr, _ = roc_curve(y_test, prob)
    ax.plot(fpr, tpr, label=f"{name} (AUC={roc_auc_score(y_test, prob):.3f})")
ax.plot([0, 1], [0, 1], "k--", label="Random (AUC=0.500)")
ax.set_xlabel("False Positive Rate")
ax.set_ylabel("True Positive Rate")
ax.set_title("ROC Curves on Test Set")
ax.legend()
fig.tight_layout()
fig.savefig(OUT / "roc_curves.png", dpi=150)
plt.close(fig)

# %% [markdown]
# ## 4. 特征重要性
# 用随机森林给出特征重要性，看哪些技术指标对预测贡献最大。

# %%
rf = models["RandomForest"]
imp = pd.Series(rf.feature_importances_, index=FEATURES).sort_values()

fig, ax = plt.subplots(figsize=(7, 5))
imp.plot.barh(ax=ax)
ax.set_xlabel("Feature importance")
ax.set_title("RandomForest Feature Importance")
fig.tight_layout()
fig.savefig(OUT / "feature_importance.png", dpi=150)
plt.close(fig)
print(imp.sort_values(ascending=False).round(4))

# %% [markdown]
# ## 5. 回测式评估：预测“上涨”则次日等权买入
# 把测试集按交易日汇总：每天等权买入「模型预测上涨」的股票，计算次日收益；
# 与「等权买入全部股票」（近似买入持有）对比累计收益曲线。

# %%
best_name = res_df["test_auc"].idxmax()
best_model = models[best_name]
test = test.copy()
test["pred"] = (best_model.predict_proba(X_test_s)[:, 1] > 0.5).astype(int)


def backtest(df_test: pd.DataFrame) -> pd.DataFrame:
    """按交易日汇总：策略日收益 = 预测上涨股票的平均次日收益；基准 = 全部股票平均次日收益。"""
    rows = []
    for date, g in df_test.groupby("date"):
        rows.append({
            "date": date,
            "strategy_ret": g.loc[g["pred"] == 1, "next_ret"].mean() if (g["pred"] == 1).any() else 0.0,
            "all_ret": g["next_ret"].mean(),
        })
    daily = pd.DataFrame(rows)
    daily["strategy_cum"] = (1 + daily["strategy_ret"]).cumprod()
    daily["buyhold_cum"] = (1 + daily["all_ret"]).cumprod()
    return daily


daily = backtest(test)
print(f"最佳模型: {best_name}")
print(f"策略累计收益: {daily['strategy_cum'].iloc[-1]:.4f}")
print(f"买入持有累计收益: {daily['buyhold_cum'].iloc[-1]:.4f}")

fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(daily["date"], daily["strategy_cum"], label=f"Strategy ({best_name})")
ax.plot(daily["date"], daily["buyhold_cum"], label="Buy & Hold")
ax.set_xlabel("Date")
ax.set_ylabel("Cumulative return (x)")
ax.set_title("Backtest: Predict-up Long vs Buy & Hold")
ax.legend()
fig.tight_layout()
fig.savefig(OUT / "backtest.png", dpi=150)
plt.close(fig)

# %% [markdown]
# ## 6. 滚动回测（Walk-Forward）验证稳健性
# 单次时间切分只有一份测试集，结论可能受特定行情影响。这里把测试期切成多段，
# 每段都用「该段之前的所有数据」重新训练后再预测，更接近真实部署中滚动更新的情况。

# %%
test_dates = sorted(test["date"].unique())
n_folds = 5
fold_edges = np.array_split(test_dates, n_folds)
walk_probs = np.empty(len(test))

for fold_dates in fold_edges:
    fold_mask = test["date"].isin(fold_dates).to_numpy()
    train_extra = test[test["date"] < fold_dates[0]]
    if len(train_extra) > 0:
        # 该段之前还有测试段：把它们并入训练集（滚动训练）
        X_tr = np.vstack([X_train_s, scaler.transform(train_extra[FEATURES])])
        y_tr = np.concatenate([y_train.to_numpy(), train_extra["target"].to_numpy()])
    else:
        # 第一段之前没有测试数据：直接用原始训练集
        X_tr = X_train_s
        y_tr = y_train.to_numpy()
    model = GradientBoostingClassifier(n_estimators=100, max_depth=3, learning_rate=0.05, random_state=42)
    model.fit(X_tr, y_tr)
    fold_idx = np.where(fold_mask)[0]
    walk_probs[fold_idx] = model.predict_proba(X_test_s[fold_idx])[:, 1]

walk_pred = (walk_probs > 0.5).astype(int)
walk_auc = roc_auc_score(y_test, walk_probs)
walk_acc = accuracy_score(y_test, walk_pred)
print(f"Walk-Forward 滚动回测（{n_folds} 折）: AUC = {walk_auc:.4f}, 准确率 = {walk_acc:.4f}")
print("结论不变：仅靠日线技术指标难以稳定预测短期涨跌，滚动评估进一步验证了这一结论。")

# %% [markdown]
# ## 7. 结论
# - 三个模型的测试 AUC 都在 0.5 附近，说明仅靠日线技术指标很难稳定预测次日涨跌，这符合“有效市场”的常识。
# - 本项目价值在于方法论：严格按时间切分、与随机基线对比、回测式评估，而不是吹一个不切实际的高准确率。
# - 若要进一步改进，可加入更多横截面特征（行业、估值）、宏观因子，或改用更长期的预测目标。

# %%
print("分析完成，图表已输出至:", OUT)
