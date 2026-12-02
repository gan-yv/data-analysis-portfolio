"""
A/B 实验模拟数据生成脚本
========================

【数据来源说明】
本文件生成的是「模拟数据（合成数据）」，不是从某个真实公司或公开平台抓取的数据。
原因：真实的业务 A/B 实验日志属于公司私密数据，几乎不会对外公开，因此我们按照
真实电商实验日志的字段结构，用带随机种子的方式合成一份高度仿真的数据，用来演示
完整的 A/B 实验分析方法。随机种子固定为 42，保证任何人重跑都能得到完全相同的数据，
满足「可复现」的要求。

【业务场景】
某电商 App 对注册落地页进行改版，把访问用户随机分成两组：
  - control   对照组：看到旧版落地页
  - treatment 实验组：看到新版落地页
实验要回答的问题：新版页面能否显著提升「注册转化率」，并且不损害其他指标。

【指标定义】
  - converted         主要指标：是否完成注册（0/1）
  - revenue           次要指标：注册后的首单金额（只有注册成功的用户才有值，否则为 NaN）
  - session_duration  护栏指标：页面停留时长（改版不应该让它显著变差，用来防止只顾转化牺牲体验）
"""
from pathlib import Path

import numpy as np
import pandas as pd

# 固定随机种子：保证每次运行生成的数据完全一致，结果可复现
rng = np.random.default_rng(42)

# 总样本量：4 万名用户，按 50/50 分流后每组约 2 万人
N = 40_000

# ---------- 1. 生成协变量（用户自身属性，与实验处理无关） ----------
# 年龄：近似正态分布，裁剪并取整到 18~65 岁
age = rng.normal(32, 9, N).clip(18, 65).round(0).astype(int)

# 性别：三分类，按近似真实互联网用户的比例生成
gender = rng.choice(["male", "female", "other"], N, p=[0.49, 0.49, 0.02])

# 设备：移动端为主（约 72%），桌面端较少
device = rng.choice(["mobile", "desktop"], N, p=[0.72, 0.28])

# 地区：五个地区，模拟国内电商的流量分布
region = rng.choice(
    ["east", "south", "north", "southwest", "other"],
    N,
    p=[0.30, 0.25, 0.20, 0.15, 0.10],
)

# 是否新访客：约 65% 为首次访问的新访客
is_new_visitor = rng.binomial(1, 0.65, N)

# ---------- 2. 随机分流 ----------
# 关键：分组必须「随机」且与协变量无关，这是 A/B 实验有效性的前提。
# 这里用 50/50 概率随机分配，因此后面的「随机化检验」应当显示两组协变量平衡。
group = rng.choice(["control", "treatment"], N, p=[0.5, 0.5])

# ---------- 3. 生成结果指标 ----------
# 转化率模型：基准 10%，再叠加两部分效应
#   device_effect：移动端转化率略高（+0.8pp）、桌面端略低（-0.6pp）——真实存在的异质性
#   treat_effect ：新版落地页带来 +1.0pp 的转化提升——这是我们要检验的「处理效应」
base_prob = 0.10
device_effect = np.where(device == "mobile", 0.008, -0.006)
treat_effect = np.where(group == "treatment", 0.010, 0.0)

# 把概率裁剪到合理区间，避免出现负概率或超过 1
p_convert = np.clip(base_prob + device_effect + treat_effect, 0.01, 0.5)

# 用二项分布抽样，得到每个用户是否转化（0/1）
converted = rng.binomial(1, p_convert)

# 首单金额：对数正态分布，均值约 120 元，只对转化用户生成，未转化用户为 NaN。
# 注意：这里没有给实验组加金额差异，即客单价在两组间没有真实差异。
# 这样后面的分析就能演示「转化显著提升、但客单价不显著」这种真实又克制的结论。
revenue = np.where(
    converted == 1,
    np.round(rng.lognormal(mean=4.7, sigma=0.45, size=N), 2),
    np.nan,
)

# 会话时长：护栏指标，组间无真实差异（只保留随机噪声）。
# 设计意图：如果改版靠牺牲体验换转化，这个指标会显著下降，帮助我们识别风险。
session_duration = rng.gamma(shape=2.0, scale=30.0, size=N).round(1)

# ---------- 4. 组装 DataFrame 并保存 ----------
df = pd.DataFrame({
    "user_id": np.arange(1, N + 1),        # 用户唯一标识，从 1 开始
    "group": group,                        # 实验分组：control / treatment
    "age": age,                            # 年龄
    "gender": gender,                      # 性别
    "device": device,                      # 设备类型
    "region": region,                      # 地区
    "is_new_visitor": is_new_visitor,      # 是否新访客（0/1）
    "session_duration": session_duration,  # 会话时长（护栏指标）
    "converted": converted,                # 是否转化（主要指标）
    "revenue": revenue,                    # 首单金额（次要指标，可能为 NaN）
})

# 输出到项目 data 目录；路径基于脚本自身位置，从任意目录运行都正确
out = Path(__file__).resolve().parent / "data" / "ab_test_data.csv"
out.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(out, index=False)

# 打印简单校验信息，方便快速确认数据生成是否符合预期
print(f"已生成 {len(df):,} 行数据 -> {out}")
print("分组人数:")
print(df["group"].value_counts())
print("各组转化率:")
print((df.groupby("group")["converted"].mean()).round(4))
