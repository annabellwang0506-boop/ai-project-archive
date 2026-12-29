# -*- coding: utf-8 -*-
# ============================================================
# 双维度 5×5 分组检验脚本(BigQuant AIStudio 专用,notebook cell 运行)
# ------------------------------------------------------------
# 检验假设(H2):扩散/热度(attention)会不会改变"涨跌幅(ret5)"的预测力?
#   每天把全市场股票按 attention 分 5 组 × ret5 分 5 组 = 25 个格子,
#   算每个格子未来 5 日平均收益,拼成收益矩阵 + 热力图。
#
# 重点看三个格子(行=attention 低->高,列=ret5 低->高):
#   (a4,r4) 最热+大涨   = 追热追涨  -> 预期全场最差
#   (a0,r4) 最冷清+大涨 = 悄悄地涨  -> 预期最好(信息未扩散完)
#   (a0,r0) 最冷清+大跌 = 无人问津的下跌 -> 看是错杀还是阴跌
# ============================================================
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from bigquant import dai

# ---------------- 参数(与 IC 检验脚本一致,保证可对比) ----------------
START_DATE = "2022-01-01"
END_DATE   = "2026-11-18"
HOLD_DAYS  = 5
MIN_CAP    = 2e9

# ---------------- 第 1 步:拉数据(与 IC 脚本相同) ----------------
print("正在拉取数据 ...")
sql = f"""
SELECT date, instrument, close, turn, float_market_cap
FROM cn_stock_prefactors
WHERE
    st_status = 0 AND suspended = 0 AND is_risk_warning = 0
    AND list_days > 120 AND float_market_cap > {MIN_CAP}
    AND turn IS NOT NULL AND close IS NOT NULL
"""
df = dai.query(sql, filters={"date": [START_DATE, END_DATE]}).df()
print(f"原始数据 {len(df):,} 行")

# ---------------- 第 2 步:构造两个因子 + 前瞻收益 ----------------
df = df.sort_values(["instrument", "date"])
g = df.groupby("instrument", group_keys=False)

df["turn_ma20"] = g["turn"].transform(lambda s: s.rolling(20, min_periods=10).mean())
df["attention"] = df["turn"] / (df["turn_ma20"] + 1e-4)
df["ret5"]      = g["close"].transform(lambda s: s / s.shift(5) - 1)
df["fwd_ret"]   = g["close"].transform(lambda s: s.shift(-HOLD_DAYS) / s - 1)
df = df.dropna(subset=["attention", "ret5", "fwd_ret"])

# ---------------- 第 3 步:每天做 5×5 交叉分组 ----------------
# 用百分位 cut(qcut)保证每天每组股票数量均衡(不受极端值影响)
def tag5(s):
    return pd.qcut(s, 5, labels=False, duplicates="drop")

df["a_grp"] = df.groupby("date")["attention"].transform(tag5)   # 0=最冷清 ... 4=最热
df["r_grp"] = df.groupby("date")["ret5"].transform(tag5)        # 0=跌最多 ... 4=涨最多

# 25 个格子的平均前瞻收益(先按日期平均,再对时间平均 -> 每天等权)
cell = (df.groupby(["date", "a_grp", "r_grp"])["fwd_ret"].mean()
          .unstack(["a_grp", "r_grp"]))          # 按日期的 DataFrame,列为 (a_grp,r_grp)
mat = (cell.mean() * 100).unstack("r_grp")       # 时间平均后是压扁序列,再展开成 5×5 二维表 (%/5日)

# ---------------- 第 4 步:输出矩阵 + 热力图 ----------------
row_labels = ["a0 最冷清", "a1 较冷清", "a2 中间",   "a3 较热",   "a4 最热"]
col_labels = ["r0 跌最多", "r1 小跌",   "r2 中间",   "r3 小涨",   "r4 涨最多"]

print("\n====== 5×5 收益矩阵(%/5日,行=attention 冷->热,列=ret5 跌->涨)======")
hdr = "        " + "".join(f"{c:>10}" for c in col_labels)
print(hdr)
for i in range(5):
    row = "  ".join(f"{mat.iloc[i, j]:+.2f}%" for j in range(5))
    print(f"{row_labels[i]:<10}{row}")

mid = mat.iloc[1:4, 1:4].mean().mean()   # 中间 9 格的平均 = "平庸基准"
print(f"\n中间9格平均(平庸基准): {mid:+.2f}%/5日")
print("\n三个关键格子 vs 基准:")
for (i, j, name) in [(4, 4, "最热+大涨(a4,r4)"),
                     (0, 4, "最冷清+大涨(a0,r4)"),
                     (0, 0, "最冷清+大跌(a0,r0)")]:
    v = mat.iloc[i, j]
    print(f"  {name}: {v:+.2f}%/5日  ({(v - mid) * 50:+.1f}%/年 vs 基准)")

# 热力图
fig, ax = plt.subplots(figsize=(7.5, 5.5))
im = ax.imshow(mat.values, cmap="RdYlGn", aspect="auto")
ax.set_xticks(range(5)); ax.set_xticklabels(col_labels, rotation=30, fontsize=9)
ax.set_yticks(range(5)); ax.set_yticklabels(row_labels, fontsize=9)
ax.set_title("5×5 收益矩阵热力图(%/5日)\n红=差,绿=好 | H2 检验:行=热度,列=涨跌", fontsize=11)
for i in range(5):
    for j in range(5):
        ax.text(j, i, f"{mat.iloc[i, j]:+.2f}", ha="center", va="center", fontsize=10)
plt.colorbar(im, ax=ax, shrink=0.8)
plt.tight_layout()
plt.show()

# ---------------- 第 5 步:分年度稳定性(检验规律是否某一年独有) ----------------
print("\n====== 分年度:三个关键格子的收益(%/5日)======")
df_year = pd.to_datetime(df["date"]).dt.year          # 兼容 date 为字符串或日期类型
cell_y = df.groupby([df_year, "a_grp", "r_grp"])["fwd_ret"].mean() * 100
tab = cell_y.unstack(["a_grp", "r_grp"])              # 按年份的 DataFrame,列为 (a_grp,r_grp)
for (i, j, name) in [(4, 4, "最热+大涨"), (0, 4, "冷清+大涨"), (0, 0, "冷清+大跌")]:
    series = tab[(i, j)]
    line = "  ".join(f"{y}: {series.get(y, np.nan):+.2f}" for y in sorted(series.index))
    print(f"  {name}: {line}")
print("\n判读:三个格子的方向如果在每一年都保持(尤其 a0r4>0、a4r4 差),")
print("说明'扩散速度调节涨跌预测力'的 H2 假设成立,可以作为策略核心结构。")
