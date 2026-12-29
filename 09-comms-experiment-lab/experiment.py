# -*- coding: utf-8 -*-
"""
计算传播学小实验:信息流排序算法如何重塑信息扩散
================================================
设计:单因素两水平仿真实验(Monte Carlo, 配对随机种子, 可重复)

  条件A 时间序排序   :信息流按帖子新旧排序,且只显示最近 W 步内的"新鲜"帖子,最多 k 条
  条件B 互动加权排序 :信息流按发布者热度(度数^alpha)排序,最多 k 条,不受时间窗限制
                      (热度=度数,是"点赞/转发多 → 更常被推荐"的最简抽象)

除排序规则外,网络结构、种子用户、每一步的随机数完全相同 → 处理效应被因果隔离。
指标:最终触达率 / 到达25%触达的步数 / 曝光集中度(基尼) / 信源多样性。
"""
import csv
import numpy as np
import networkx as nx
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ---------------- 可调参数(改这里,重新运行体会) ----------------
N        = 800    # 用户数
M        = 3      # BA 模型连边数(控制网络的"枢纽化"程度)
FEED_K   = 5      # 信息流容量:每步最多看到的帖子数
P_BASE   = 0.12   # 单条曝光的基础采纳概率
W_WINDOW = 8      # 条件A 的新鲜度窗口(步)
ALPHA_B  = 1.0    # 条件B 热度放大指数:score = degree**alpha (试试 2.0 更激进)
T        = 36     # 仿真步数
SEED_PCT = 0.02   # 种子用户比例
RUNS     = 100    # Monte Carlo 次数(两条件各 RUNS 次,随机种子一一配对)

# ---------------- 中文字体 ----------------
zh = None
for name in ["Noto Sans CJK SC", "Noto Serif CJK SC", "AR PL UMing TW", "WenQuanYi Micro Hei"]:
    if any(f.name == name for f in font_manager.fontManager.ttflist):
        zh = name
        break
if zh:
    plt.rcParams["font.family"] = zh
    plt.rcParams["axes.unicode_minus"] = False

C_A, C_B = "#3B6FB6", "#E07B39"   # 时间序=蓝, 互动序=橙

# ---------------- 网络(固定一张,两组共享 → 控制变量) ----------------
G = nx.barabasi_albert_graph(N, M, seed=42)
degrees = np.array([G.degree(u) for u in range(N)], dtype=float)
K_PAD = int(degrees.max()) + 1
adj = np.full((N, K_PAD), -1, dtype=int)
for u in range(N):
    nb = list(G.neighbors(u))
    adj[u, :len(nb)] = nb
deg_pad = np.where(adj >= 0, degrees[np.clip(adj, 0, None)], 0.0)
hot_pad = deg_pad ** ALPHA_B          # 条件B 的排序分
print(f"网络: BA  N={N}, M={M} | 平均度={degrees.mean():.2f} | 最大度={int(degrees.max())}")

def gini(x):
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    if n == 0 or x.sum() == 0:
        return 0.0
    cum = np.cumsum(x)
    return float((n + 1 - 2 * (cum / cum[-1]).sum()) / n)

def run_once(mode, rng):
    """mode: 'chrono'=时间序 | 'engage'=互动加权。返回各指标。"""
    adopted = np.zeros(N, bool)
    adopt_t = np.full(N, -1, dtype=int)
    seeds = rng.choice(N, size=int(N * SEED_PCT), replace=False)
    adopted[seeds] = True
    adopt_t[seeds] = 0
    curve = [int(adopted.sum())]
    feats = np.zeros(N)                    # 每个用户的帖子被展示的次数
    seen = np.zeros((N, N), bool)          # 每个用户看过的不同信源
    rows = np.arange(N)[:, None]
    for t in range(1, T + 1):
        valid = adj >= 0
        tN = adopt_t[adj]                  # pad 处经 valid 掩蔽, 无实际影响
        elig = valid & adopted[adj] & (tN >= 0)      # 已采纳邻居 = 有帖子在信息流里
        if mode == "chrono":
            elig = elig & ((t - tN) <= W_WINDOW)     # 只保留新鲜帖
            score = tN.astype(float)                 # 越新越大
        else:
            score = hot_pad                          # 热度排序
        s = np.where(elig, score, -np.inf)
        idx = np.argsort(-s, axis=1)[:, :FEED_K]     # 每人信息流 top-k
        picked = np.take_along_axis(s, idx, axis=1)
        expo = np.zeros_like(elig)
        expo[rows, idx] = np.isfinite(picked)
        expo &= (~adopted)[:, None]                  # 只统计未采纳者的曝光
        n_exp = expo.sum(axis=1)
        p_step = 1 - (1 - P_BASE) ** n_exp           # 多源曝光强化
        new = (~adopted) & (rng.random(N) < p_step)
        pu, pc = np.where(expo)
        if pu.size:
            vv = adj[pu, pc]
            feats += np.bincount(vv, minlength=N)
            seen[pu, vv] = True
        adopt_t[new] = t
        adopted |= new
        curve.append(int(adopted.sum()))
    curve = np.array(curve, float) / N
    t25 = next((i for i, v in enumerate(curve) if v >= 0.25), np.nan)
    adopters = np.where(adopted)[0]
    return dict(reach=curve[-1], t25=t25,
                gini=gini(feats[adopters]),
                div=seen[adopters].sum(axis=1).mean(), curve=curve)

# ---------------- Monte Carlo:两条件各 RUNS 次,随机数流配对 ----------------
res = {"chrono": [], "engage": []}
curves = {"chrono": [], "engage": []}
for r in range(RUNS):
    for mode in ("chrono", "engage"):
        out = run_once(mode, np.random.default_rng(r))
        curves[mode].append(out.pop("curve"))
        res[mode].append(out)
print(f"完成 {RUNS}×2 次仿真(随机种子配对)")

# ---------------- 统计推断 ----------------
print("\n===== 结果(均值±标准差 | Welch t 检验 | Cohen's d | Mann-Whitney) =====")
rows_csv = []
def summarize(metric, name):
    a = np.array([r[metric] for r in res["chrono"]], float)
    b = np.array([r[metric] for r in res["engage"]], float)
    t, p = stats.ttest_ind(a, b, equal_var=False)
    _, pu = stats.mannwhitneyu(a, b)
    sp = np.sqrt(((len(a)-1)*a.var(ddof=1) + (len(b)-1)*b.var(ddof=1)) / (len(a)+len(b)-2))
    d = (b.mean() - a.mean()) / sp
    print(f"{name:14s} 时间序 {a.mean():7.3f}±{a.std():.3f} | 互动序 {b.mean():7.3f}±{b.std():.3f} "
          f"| t={t:6.2f}, p={p:.2e} | d={d:5.2f} | MW p={pu:.2e}")
    for i in range(RUNS):
        rows_csv.append([i, metric, a[i], b[i]])
    return a, b

a_reach, b_reach = summarize("reach", "最终触达率")
summarize("t25", "到达25%步数")
a_gini, b_gini = summarize("gini", "曝光基尼系数")
a_div, b_div = summarize("div", "信源多样性")

with open("results.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["run", "metric", "chronological", "engagement"])
    for row in rows_csv:
        w.writerow(row)

# ---------------- 图1:扩散曲线 ----------------
fig, ax = plt.subplots(figsize=(8, 4.6), dpi=150)
for key, c, lab in [("chrono", C_A, "时间序排序(A)"), ("engage", C_B, "互动加权排序(B)")]:
    arr = np.array(curves[key]) * 100
    m = arr.mean(0)
    se = 1.96 * arr.std(0) / np.sqrt(arr.shape[0])
    ax.plot(m, color=c, lw=2.2, label=lab)
    ax.fill_between(np.arange(arr.shape[1]), m - se, m + se, color=c, alpha=0.15)
    ax.annotate(f"最终 {m[-1]:.1f}%", xy=(len(m) - 1, m[-1]), xytext=(len(m) - 6.5, m[-1] + 3.5),
                color=c, fontsize=10, fontweight="bold")
ax.axhline(25, ls="--", lw=0.8, color="gray", alpha=0.6)
ax.set_xlabel("仿真步"); ax.set_ylabel("累计触达率 (%)")
ax.set_title("同一网络、同一种子,只改变排序规则:信息扩散曲线(均值±95%CI)")
ax.legend(loc="lower right", frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("fig1_curves.png"); plt.close(fig)

# ---------------- 图2:触达率与曝光集中度分布 ----------------
fig, axes = plt.subplots(1, 2, figsize=(10, 4), dpi=150)
for ax_, (a, b, name) in zip(axes, [(a_reach, b_reach, "最终触达率"), (a_gini, b_gini, "曝光集中度(基尼系数)")]):
    ax_.hist(a, bins=20, alpha=0.65, color=C_A, label="时间序")
    ax_.hist(b, bins=20, alpha=0.65, color=C_B, label="互动加权")
    ax_.axvline(a.mean(), color=C_A, ls="--", lw=1.5)
    ax_.axvline(b.mean(), color=C_B, ls="--", lw=1.5)
    ax_.set_title(f"{name}分布({RUNS}次仿真)")
    ax_.set_xlabel(name); ax_.set_ylabel("次数")
    ax_.legend(frameon=False)
    ax_.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("fig2_distributions.png"); plt.close(fig)

# ---------------- 图3:信源多样性(过滤气泡) ----------------
fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=150)
ax.hist(a_div, bins=22, alpha=0.65, color=C_A, label="时间序")
ax.hist(b_div, bins=22, alpha=0.65, color=C_B, label="互动加权")
ax.axvline(a_div.mean(), color=C_A, ls="--", lw=1.5)
ax.axvline(b_div.mean(), color=C_B, ls="--", lw=1.5)
ax.set_xlabel("普通用户平均看过的不同信源数"); ax.set_ylabel("用户数")
ax.set_title("信源多样性:互动加权排序是否制造了\"信息茧房\"?")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("fig3_diversity.png"); plt.close(fig)

print("\n输出: results.csv, fig1_curves.png, fig2_distributions.png, fig3_diversity.png")
