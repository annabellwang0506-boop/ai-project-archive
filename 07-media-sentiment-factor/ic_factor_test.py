# -*- coding: utf-8 -*-
# ============================================================
# 单因子 IC 检验脚本(BigQuant AIStudio 专用,普通 notebook cell 运行)
# ------------------------------------------------------------
# 功能:一次跑完 attention 和 ret5 两个因子的——
#   1) 每日 RankIC 序列 + IC 均值 / ICIR / IC>0 占比
#   2) 10 组分层收益(单调性)+ 多空组合(第10组-第1组)累计曲线
#
# 使用方法:
#   1. AIStudio 新建"空白 notebook"(普通研究笔记,不是策略)
#   2. 整段粘贴到一个 cell,Shift+Enter 运行
#   3. 输出:文字报告 + 两张图(IC 走势图 / 分组收益柱状图)
#
# 怎么读结果:
#   |ICIR| > 0.3 且分组收益单调 -> 因子有真规律,再拿去搭策略
#   IC 方向为负 -> 因子反向有效(高分=未来跌),可做反向或过滤用
#   分组忽高忽低 -> 没规律,换因子,别硬调
# ============================================================
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

from bigquant import dai

# ---------------- 可调参数 ----------------
START_DATE = "2022-01-01"
END_DATE   = "2026-11-18"
HOLD_DAYS  = 5          # 前瞻收益持有期(天):5日因子检验
MIN_CAP    = 2e9        # 流通市值下限 20 亿(与之前策略一致)
FACTORS = {
    "attention": "关注度(当日换手/过去20日均换手)",
    "ret5":      "近5日收益(动量/反转)",
}
# 想加新因子,往 FACTORS 里加一行即可,例如:
# "attention60": "关注度60日版(当日换手/过去60日均换手)"

# ---------------- 第 1 步:一次性拉全量原始数据 ----------------
print("正在拉取数据 ...")
sql = f"""
SELECT
    date, instrument, close, turn, float_market_cap
FROM cn_stock_prefactors
WHERE
    st_status = 0
    AND suspended = 0
    AND is_risk_warning = 0
    AND list_days > 120
    AND float_market_cap > {MIN_CAP}
    AND turn IS NOT NULL
    AND close IS NOT NULL
"""
df = dai.query(sql, filters={"date": [START_DATE, END_DATE]}).df()
print(f"原始数据 {len(df):,} 行, {df['instrument'].nunique()} 只股票, "
      f"{df['date'].nunique()} 个交易日")

# ---------------- 第 2 步:构造因子和前瞻收益(全部在 pandas 里算)----------------
df = df.sort_values(["instrument", "date"])

# 每只股票内部滚动计算(按 instrument 分组,防止跨股票串数据)
g = df.groupby("instrument", group_keys=False)

# 因子1:attention = 当日换手 / 过去20日均换手
df["turn_ma20"] = g["turn"].transform(lambda s: s.rolling(20, min_periods=10).mean())
df["attention"] = df["turn"] / (df["turn_ma20"] + 1e-4)

# 因子2:ret5 = 近5日收益(过去信息,不涉及未来)
df["ret5"] = g["close"].transform(lambda s: s / s.shift(5) - 1)

# 前瞻收益:fwd_ret = 5天后的收盘价 / 今天收盘价 - 1
# (负 shift = 往"未来"取值,只用于算答案,不进因子)
df["fwd_ret"] = g["close"].transform(lambda s: s.shift(-HOLD_DAYS) / s - 1)

df = df.dropna(subset=["fwd_ret"])
print(f"有效样本 {len(df):,} 行(剔除了尾部无前瞻收益的行)\n")

# ---------------- 第 3 步:IC 检验 + 分组检验,循环每个因子 ----------------
dates = sorted(df["date"].unique())

def run_one_factor(col):
    """对单个因子做 RankIC 序列、IC 统计、10组分层收益"""
    sub = df[["date", "instrument", col, "fwd_ret"]].dropna()

    # 3.1 每个交易日内,把因子值和前瞻收益都转成截面百分位排名(rank 消除量纲)
    sub["f_rank"] = sub.groupby("date")[col].rank(pct=True)
    sub["r_rank"] = sub.groupby("date")["fwd_ret"].rank(pct=True)

    # 3.2 每日 RankIC = 当日两列排名的截面相关系数
    ic = sub.groupby("date").apply(
        lambda x: np.corrcoef(x["f_rank"], x["r_rank"])[0, 1]
        if len(x) > 30 else np.nan
    ).dropna()

    # 3.3 IC 统计量
    ic_mean, ic_std = ic.mean(), ic.std()
    icir = ic_mean / ic_std if ic_std > 0 else np.nan
    pos_rate = (ic > 0).mean()

    # 3.4 10 组分层:每天按因子分 10 组,算每组平均前瞻收益,再对时间求均值
    sub["group"] = sub.groupby("date")[col].transform(
        lambda s: pd.qcut(s, 10, labels=False, duplicates="drop"))
    grp_ret = sub.groupby(["date", "group"])["fwd_ret"].mean().unstack()
    grp_mean = grp_ret.mean() * 100          # 转成百分数(5日收益)
    # 多空组合:每日 第9组(因子最高)- 第0组(因子最低)
    ls_daily = grp_ret[9] - grp_ret[0]
    ls_cum = (1 + ls_daily).cumprod() - 1     # 多空累计收益(复利)
    ls_ann = ls_daily.mean() * 250            # 年化近似

    return ic, (ic_mean, icir, pos_rate), grp_mean, ls_cum, ls_ann

# ---------------- 第 4 步:输出报告和图 ----------------
for name, desc in FACTORS.items():
    ic, (ic_mean, icir, pos_rate), grp_mean, ls_cum, ls_ann = run_one_factor(name)

    print("=" * 62)
    print(f"因子: {name} —— {desc}")
    print(f"  样本: {len(ic)} 个交易日 | 持有期: {HOLD_DAYS} 天")
    print(f"  RankIC 均值: {ic_mean:+.4f}  (方向: {'正' if ic_mean>0 else '负'}向)")
    print(f"  ICIR: {icir:+.2f}   |ICIR|>0.3 算稳定;0.1~0.3 弱;小于0.1 基本没规律")
    print(f"  IC>0 占比: {pos_rate:.1%}  (越偏离50%越稳定)")
    print(f"  10组分层收益(%/5日,第0组=因子最低,第9组=因子最高):")
    for i, v in enumerate(grp_mean):
        bar = "#" * int(abs(v) * 200)
        tag = "+" if v >= 0 else "-"
        print(f"    组{i}: {v:+.2f}% {bar}")
    mono = grp_mean.is_monotonic_increasing or grp_mean.is_monotonic_decreasing
    print(f"  单调性: {'✓ 单调(好信号)' if mono else '✗ 不单调(警惕)'}")
    print(f"  多空(高组-低组)年化: {ls_ann:+.1f}%")

    # 图1:IC 累计走势 + 图2:分组收益柱状
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.2))
    ax1.plot(pd.to_datetime(ic.index), ic.cumsum(), lw=1.2)
    ax1.axhline(0, color="gray", lw=0.8, ls="--")
    ax1.set_title(f"{name}: IC 累计走势(持续上扬=稳定有效)")
    ax1.grid(alpha=0.3)
    colors = ["green" if v >= 0 else "red" for v in grp_mean]
    ax2.bar(range(10), grp_mean, color=colors)
    ax2.set_xticks(range(10))
    ax2.set_xlabel("组0(因子最低) → 组9(因子最高)")
    ax2.set_title(f"{name}: 10组平均收益(%/5日)")
    ax2.grid(alpha=0.3, axis="y")
    plt.tight_layout()
    plt.show()

print("=" * 62)
print("解读口诀:")
print("  1. IC 累计曲线持续同向爬升 = 规律稳定;来回震荡 = 噪声")
print("  2. 分组收益像楼梯一样单调 = 因子和收益关系干净")
print("  3. attention 若 IC 为负:热度越高未来越差 -> '回避高热度'有依据")
print("  4. ret5 若 IC 为负:短期反转存在(负的动量) -> 幅度决定是否够扣成本")
