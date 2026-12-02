# %% [markdown]
# # A/B 实验分析：注册落地页改版
# 场景：某电商 App 对注册落地页进行改版，随机把约 4 万名访问用户分成对照组（旧版）与实验组（新版），检验改版是否提升注册转化率。
# 分析主线：数据质量 → 随机化（协变量平衡）→ 主要/次要/护栏指标 → 置信区间与效应量 → 统计功效 → 多重比较校正。

# %%
# 本代码块：导入依赖 + 全局设置
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest
import matplotlib

# 使用无界面的 Agg 后端，便于在命令行/服务器直接出图而不弹窗
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

# seaborn 统一样式：白底网格，整体字号略放大，图表更清晰
sns.set_theme(style="whitegrid", font_scale=1.05)

# 以脚本自身位置为基准，保证从任意目录运行都能找到数据和输出目录
BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "ab_test_data.csv"
OUT = BASE / "output"
OUT.mkdir(exist_ok=True)

# 读取数据：CSV 由 generate_data.py 生成，固定随机种子，可复现
df = pd.read_csv(DATA)
print("数据形状:", df.shape)
print(df.head())

# %% [markdown]
# ## 1. 数据质量检查
# 分析前先检查数据是否干净：缺失值、主键重复、分组规模是否异常（样本量严重失衡可能提示分流出问题）。

# %%
# 缺失值：主要指标 converted 不应有缺失；revenue 仅转化用户有值，存在 NaN 是正常的
print("缺失值数量:")
print(df.isna().sum())

# 主键唯一性：user_id 不应重复，否则说明有脏数据
print("user_id 重复数:", df["user_id"].duplicated().sum())

# 分组规模：随机 50/50 分流下两组人数应接近；严重失衡需要警惕（SRM 检验思路）
print("分组人数:")
print(df["group"].value_counts())

# %% [markdown]
# ## 2. 随机化检验（协变量平衡）
# 如果分流是真正随机的，各协变量在两组间不应有显著差异；这是实验有效性的前提。
# 连续变量用独立样本 t 检验，分类变量用卡方检验，比较两组在各协变量上的分布是否一致。

# %%
control = df[df["group"] == "control"]
treatment = df[df["group"] == "treatment"]


def balance_test(col: str, continuous: bool = False) -> dict:
    """对单个协变量做两组间的平衡性检验。

    参数：
        col: 列名
        continuous: 是否为连续变量。连续变量用 Welch t 检验；分类变量用卡方检验。
    返回：
        连续变量返回两组均值与 p 值；分类变量返回卡方检验的 p 值。
    """
    if continuous:
        # Welch t 检验：比较两组均值，不假设方差相等，对小样本更稳健
        t_stat, p = stats.ttest_ind(treatment[col], control[col], equal_var=False)
        return {
            "control_mean": round(control[col].mean(), 3),
            "treatment_mean": round(treatment[col].mean(), 3),
            "p_value": round(p, 4),
        }
    # 列联表 + 卡方检验：判断「分组」与「协变量」是否独立
    tab = pd.crosstab(df["group"], df[col])
    _, p, _, _ = stats.chi2_contingency(tab)
    return {"chi2_p_value": round(p, 4)}


# 逐个协变量检验；p > 0.05 表示两组在该协变量上平衡（无显著差异）
balance = {
    "age": balance_test("age", continuous=True),
    "session_duration": balance_test("session_duration", continuous=True),
    "gender": balance_test("gender"),
    "device": balance_test("device"),
    "region": balance_test("region"),
    "is_new_visitor": balance_test("is_new_visitor"),
}
print(pd.DataFrame(balance).T)

# %% [markdown]
# ## 2.1 样本比例失配检验（SRM）
# 随机 50/50 分流下，两组人数应接近 1:1；若显著失衡，说明分流系统存在 bug，实验结论不可信。

# %%
from scipy.stats import chisquare

srm_stat, srm_p = chisquare([len(control), len(treatment)])
print(f"SRM 检验: chi2 = {srm_stat:.3f}, p = {srm_p:.4f}（p>0.05 表示分流均衡）")

# %% [markdown]
# ## 3. 主要指标：注册转化率
# 对两个独立样本的比例做双样本 z 检验，并给出绝对提升的 95% 置信区间与相对提升。
# 只看 p 值不够：还要看置信区间是否跨 0、提升幅度是否具备业务价值。

# %%
# 统计两组的转化人数与样本量
c1 = int(control["converted"].sum())
n1 = len(control)
c2 = int(treatment["converted"].sum())
n2 = len(treatment)

# 两组各自的转化率（样本比例）
p1 = c1 / n1
p2 = c2 / n2

# 双样本比例 z 检验：检验 H0（两比例相等）是否成立。
# z 的符号取决于比较顺序（这里 control 在前），判断显著性看 |z| 与 p 值。
z_stat, p_value = proportions_ztest([c1, c2], [n1, n2], alternative="two-sided")

# 比例差的标准误（两独立样本）
se = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)

# 绝对提升及其 95% 置信区间（正态近似，z=1.96）
diff = p2 - p1
ci_low, ci_high = diff - 1.96 * se, diff + 1.96 * se

print(f"对照组转化率: {p1:.4f} (n={n1})")
print(f"实验组转化率: {p2:.4f} (n={n2})")
print(f"绝对提升: {diff:.4f}, 95% CI = ({ci_low:.4f}, {ci_high:.4f})")
print(f"相对提升: {diff / p1:.2%}")
print(f"z = {z_stat:.3f}, p = {p_value:.4f}")

# 画转化率对比图（误差棒 = 95% 置信区间，直观看出差异是否显著）
rates = [p1, p2]
errs = [
    1.96 * np.sqrt(p1 * (1 - p1) / n1),  # 对照组比例的标准误 × 1.96
    1.96 * np.sqrt(p2 * (1 - p2) / n2),  # 实验组比例的标准误 × 1.96
]
fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(
    ["Control", "Treatment"],
    rates,
    yerr=errs,
    capsize=8,
    color=["#7f8c8d", "#2ecc71"],
    alpha=0.85,
)
# 在柱顶标注具体转化率
for i, r in enumerate(rates):
    ax.text(i, r + errs[i] + 0.0005, f"{r:.3%}", ha="center")
ax.set_ylabel("Conversion rate")
ax.set_title("Conversion Rate by Group (95% CI)")
ax.set_ylim(0, max(rates) + max(errs) + 0.012)
fig.tight_layout()
fig.savefig(OUT / "conversion_rates.png", dpi=150)
plt.close(fig)

# %% [markdown]
# ## 3.1 分群分析（异质性）
# 主效应之外，再看改版效果在不同人群里是否一致：按设备、是否新访客分组计算转化率差异，
# 帮助判断是全量受益，还是只有某类用户受益。

# %%
def segment_lift(col: str) -> pd.DataFrame:
    """在某个分组维度下，计算各分群的转化率、绝对提升与相对提升。"""
    rows = []
    for seg_val in df[col].unique():
        c_seg = control[control[col] == seg_val]["converted"]
        t_seg = treatment[treatment[col] == seg_val]["converted"]
        pc = c_seg.mean()
        pt = t_seg.mean()
        rows.append({
            col: seg_val,
            "control_rate": round(pc, 4),
            "treatment_rate": round(pt, 4),
            "lift": round(pt - pc, 4),
            "relative_lift": round((pt - pc) / pc, 4) if pc else None,
        })
    return pd.DataFrame(rows)


print("按设备分群:")
print(segment_lift("device"))
print("按是否新访客分群:")
print(segment_lift("is_new_visitor"))

# %% [markdown]
# ## 4. 次要指标：首单客单价（仅转化用户）
# 客单价只在完成注册的用户中比较：转化率变化会改变「谁被纳入」，
# 直接对全体用户比较金额会引入选择偏差，所以这里只分析转化者。
# 用 Welch t 检验（不假设方差相等），并计算 Cohen's d 效应量。

# %%
# 只取转化用户的客单价（dropna 去掉未转化者的 NaN）
rev_c = control["revenue"].dropna()
rev_t = treatment["revenue"].dropna()

# Welch t 检验：两组均值差异检验，不要求方差相等
t_stat, p_rev = stats.ttest_ind(rev_t, rev_c, equal_var=False)

# Cohen's d：标准化效应量，衡量差异的实际大小（0.2 小 / 0.5 中 / 0.8 大）
pooled_sd = np.sqrt((rev_c.var(ddof=1) + rev_t.var(ddof=1)) / 2)
cohens_d = (rev_t.mean() - rev_c.mean()) / pooled_sd

print(f"对照组客单价: {rev_c.mean():.2f} (n={len(rev_c)})")
print(f"实验组客单价: {rev_t.mean():.2f} (n={len(rev_t)})")
print(f"t = {t_stat:.3f}, p = {p_rev:.4f}, Cohen's d = {cohens_d:.3f}")

# 画两组客单价分布对比（密度归一化的直方图）
fig, ax = plt.subplots(figsize=(7, 4))
for data, label, color in [
    (rev_c, "Control", "#7f8c8d"),
    (rev_t, "Treatment", "#2ecc71"),
]:
    ax.hist(data, bins=40, alpha=0.55, density=True, label=label, color=color)
ax.set_xlabel("First-order revenue")
ax.set_ylabel("Density")
ax.set_title("Revenue Distribution among Converters")
ax.legend()
fig.tight_layout()
fig.savefig(OUT / "revenue_dist.png", dpi=150)
plt.close(fig)

# %% [markdown]
# ## 5. 护栏指标与多重比较校正
# 护栏指标（如会话时长）不应显著恶化：它保证改版不是靠牺牲体验换转化。
# 同时检验多个次要指标会放大「假阳性」风险，因此用 Holm 校正控制整体误报率。

# %%
from statsmodels.stats.multitest import multipletests

g1 = treatment["session_duration"]
g0 = control["session_duration"]

# 会话时长的两组均值差异检验
t_guard, p_guard = stats.ttest_ind(g1, g0, equal_var=False)
print(
    f"会话时长: 对照 {g0.mean():.2f}s vs 实验 {g1.mean():.2f}s, "
    f"t = {t_guard:.3f}, p = {p_guard:.4f}"
)

# Holm 校正：按 p 值从小到大逐步调整阈值，比 Bonferroni 更不保守
pvals = [p_rev, p_guard]
reject, pvals_corr, _, _ = multipletests(pvals, alpha=0.05, method="holm")
print("Holm 校正前 p 值:", [round(x, 4) for x in pvals])
print("Holm 校正后 p 值:", [round(x, 4) for x in pvals_corr])
print("校正后是否仍显著:", reject.tolist())

# %% [markdown]
# ## 6. 统计功效与最小可检测效应
# 实验设计阶段应先确定「最小可检测效应（MDE）」并据此估算所需样本量，避免样本不足导致真效应测不出来。
# 这里事后计算：在当前每组约 2 万人的样本量下，检测不同幅度提升的功效是多少。

# %%
from scipy.stats import norm

# 合并转化率，作为计算标准误的基准
p = (c1 + c2) / (n1 + n2)


def power_for_delta(delta: float, n: int = n1) -> float:
    """给定可检测的绝对提升 delta（如 0.01 表示 1 个百分点），计算当前样本量下的统计功效。

    原理：功效 = 真实差异为 delta 时，检验能拒绝原假设（判定显著）的概率。
    """
    p_a = p
    p_b = p + delta
    se_delta = np.sqrt(p_a * (1 - p_a) / n + p_b * (1 - p_b) / n)
    return 1 - norm.cdf(norm.ppf(0.975) - delta / se_delta)


# 扫描不同 delta，画出功效曲线
deltas = np.linspace(0.002, 0.02, 50)
powers = [power_for_delta(d) for d in deltas]

fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(deltas * 100, powers)
ax.axhline(0.8, color="red", ls="--", label="80% power")      # 常见目标功效 80%
ax.axvline(1.0, color="gray", ls=":", label="observed +1.0 pp")  # 设计时的 MDE
ax.set_xlabel("Minimum detectable effect (percentage points)")
ax.set_ylabel("Power")
ax.set_title("Power vs Detectable Effect (n = 20,000 per group)")
ax.legend()
fig.tight_layout()
fig.savefig(OUT / "power_curve.png", dpi=150)
plt.close(fig)

print(f"本次实验检测 +1.0pp 的功效: {power_for_delta(0.010):.3f}")

# %% [markdown]
# ## 7. 结论与业务建议
# - 新版落地页显著提升了注册转化率，且置信区间不跨 0；客单价与页面停留时长无显著变化，说明提升不以牺牲体验或质量为前提。
# - 建议可全量上线新版；上线后如需持续监控，应预设决策规则，避免连续观测带来的假阳性膨胀。

# %%
print("分析完成，图表已输出至:", OUT)
