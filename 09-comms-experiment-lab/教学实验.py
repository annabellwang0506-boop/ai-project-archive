#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ==================================================================
#  《信息流算法如何改变信息扩散》—— 零基础教学版
# ------------------------------------------------------------------
#  这个实验在做什么(30 秒版):
#    造一个 800 人的虚拟社交网络(有"大V"有"普通人",形状和真实
#    社交网络一样),让同一条消息、带着同一种随机命运,分别在两种
#    信息流算法下传播 100 次:
#      A 时间序:按新旧排序,老帖子沉底(像早期朋友圈)
#      B 互动序:按发布者热度排序,大V帖子永远靠前(像推荐流)
#    然后用统计检验回答:两种算法造成的差异,是"真的"还是"碰巧"?
#
#  怎么运行(三选一,详见《手把手运行指南.md》):
#    ① 零安装(推荐):Google Colab,5 分钟出结果
#    ② 本机命令行:  python 教学实验.py
#    ③ 甩给 AI:     把整个文件发给 AI 助手:"帮我跑一下,再讲讲结果"
#
#  做实验:
#    改下方"参 数 区"里带 ◆ 的参数,重新运行,
#    对照《手把手运行指南.md》第 4 节的 5 个练习。
# ==================================================================

# ==================================================================
# 第 0 步 | 导入工具箱 —— 相当于做菜前把锅碗瓢盆摆上桌
# ------------------------------------------------------------------
#  小知识:Python 本体很精简,干活靠"库"(别人写好的工具箱)。
#  如果运行时报 ModuleNotFoundError,说明缺工具箱,在终端运行:
#      pip install numpy networkx scipy matplotlib
# ==================================================================
import csv                              # 把结果存成 CSV 表格(Excel 能直接打开)
import warnings                         # 屏蔽一些对结果无害的数值提示,保持输出清爽
import numpy as np                      # 数值计算:大数组运算、掷骰子,快
import networkx as nx                   # 社交网络专用:造网络、数邻居
from scipy import stats                 # 统计检验:t 检验、秩和检验都在这
import matplotlib                       # 画图总开关
matplotlib.use("Agg")                   # 把图画成 PNG 保存(不弹窗口,任何电脑都能跑)
import matplotlib.pyplot as plt         # 画图命令的常用缩写叫 plt
from matplotlib import font_manager     # 查看/设置字体,让图里能显示中文

warnings.filterwarnings("ignore", category=RuntimeWarning)
                                        # 统计工具遇到"两组数完全一样"的极端情况会
                                        # 唠叨一句精度警告——无害,先屏蔽

# --- 中文字体:按顺序找你电脑里装了哪个中文字体,找到就用 ---
# 找不到也不影响数据计算,只是图里的中文可能显示成方块
for name in ["Noto Sans CJK SC",        # Linux 常见
             "PingFang SC",             # Mac 常见
             "Hiragino Sans GB",        # Mac 备选
             "Microsoft YaHei",         # Windows 常见
             "Arial Unicode MS",        # Mac 备选
             "WenQuanYi Micro Hei",     # Linux 备选
             "AR PL UMing TW"]:         # Linux 备选
    if any(f.name == name for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = name          # 全局使用这个字体
        plt.rcParams["axes.unicode_minus"] = False  # 修复负号显示
        break
else:                                   # 注意:这个 else 属于上面的 for——
    print("[提示] 没找到中文字体,图里的中文可能显示为方块(数据不受影响)")

C_A, C_B = "#3B6FB6", "#E07B39"         # 配色:条件A用蓝色,条件B用橙色

# ==================================================================
# 参 数 区 | 实验设计卡 —— 做实验只改这里(搜索"◆"跳到每个可改参数)
# ------------------------------------------------------------------
#  铁律:一次只改一个参数,其他不动(这叫"控制变量")。
# ==================================================================
N        = 800    # 用户数:虚拟社会有多少人。◆练习可改:400(跑得更快)
M        = 3      # 每个新用户接入网络时连几条边,越大网络越"密集"。
                  # ◆练习可改:改成 2,网络变稀疏,算法效应会急剧放大(练习5)
FEED_K   = 5      # 信息流容量:每人每步最多看到几条帖子。
                  # ◆练习可改:改成 1,注意力极端稀缺,看"赢家通吃"(练习2)
P_BASE   = 0.12   # 基础采纳概率:看到 1 条帖子后有 12% 概率采纳。
                  # 看到 k 条时概率叠加成 1-(1-0.12)^k ——被越多人种草越容易入坑
W_WINDOW = 8      # 条件A(时间序)的新鲜度窗口:帖子发布 8 步后"沉底"不再展示。
                  # ◆练习可改:改成 999,时间序几乎不过期,看它劣势缩小多少(练习3)
ALPHA_B  = 1.0    # 条件B(互动序)的热度放大指数:排序分 = 邻居度数^ALPHA_B。
                  # 1.0=线性放大;◆练习可改:改成 2.0,大V优势被"平方"放大(练习1)
T        = 36     # 仿真总步数(一步 ≈ 信息流刷新一轮)
SEED_PCT = 0.02   # 种子用户比例:开局就有 2%(16 人)发布了消息。
                  # ◆练习可改:改成 0.10(80人),看种子够多时时间序能否翻盘(练习4)
RUNS     = 100    # Monte Carlo 次数:两条件各跑 100 遍取平均。
                  # 电脑慢?◆练习可改:30,结论方向不变,只是误差棒略宽
# ▲▲▲ 参 数 区 结 束 ▲▲▲

# ==================================================================
# 第 1 步 | 造一个虚拟社会(只造一次,两种算法共用同一张网)
# ------------------------------------------------------------------
#  用 Barabási–Albert(BA)模型造网络。它模拟现实社交网络的
#  "富者愈富"机制:新用户更愿意关注已经很有名的人 → 自动长出
#  少数超级枢纽(大V)+ 大量普通用户。
#  seed=42 表示固定随机种子:任何人任何时间运行,得到的都是
#  完全相同的一张网 —— 这是"可重复研究"的第一步。
# ==================================================================
G = nx.barabasi_albert_graph(N, M, seed=42)
degrees = np.array([G.degree(u) for u in range(N)], dtype=float)
                                        # 每个人的"度"= 他有多少条关注/粉丝关系
K_PAD = int(degrees.max()) + 1          # 全网最大度+1:把邻接表每行补齐到同一宽度
adj = np.full((N, K_PAD), -1, dtype=int)
                                        # 邻接表大表格:第 u 行存 u 的邻居编号,
                                        # 多余位置填 -1,意思是"没有更多邻居了"
#   直观印象(每行是一个用户,数字是他的邻居编号):
#       用户0:   3   7  11  -1  -1
#       用户1:   2   5  -1  -1  -1     ← 普通人,邻居少
#       用户57:  0   1   2   4   9 ... ← 大V,关注他的人遍布全网
for u in range(N):
    nb = list(G.neighbors(u))
    adj[u, :len(nb)] = nb
deg_pad = np.where(adj >= 0, degrees[np.clip(adj, 0, None)], 0.0)
                                        # 查表:每个邻居的热度(度数);填充位算 0
hot_pad = deg_pad ** ALPHA_B            # 条件B的排序分:度数^alpha
print(f"[第1步] 虚拟社会造好了:{N} 人,平均每人 {degrees.mean():.1f} 个关注,")
print(f"        最红的大V有 {int(degrees.max())} 个关注(新用户只认识 {M} 个人)")

# ==================================================================
# 第 2 步 | 小工具:基尼系数 —— 注意力"贫富差距"测量仪
# ------------------------------------------------------------------
#  0 = 每个人被展示的次数完全平均;1 = 所有曝光集中在一个人身上。
#  后面用它回答:"互动序是不是让注意力更垄断?"
# ==================================================================
def gini(x):
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    if n == 0 or x.sum() == 0:
        return 0.0
    cum = np.cumsum(x)
    return float((n + 1 - 2 * (cum / cum[-1]).sum()) / n)

# ==================================================================
# 第 3 步 | 核心引擎:让消息传播一轮(run_once 函数)
# ------------------------------------------------------------------
#  每一步(=信息流刷新一轮)发生 4 件事:
#    (1) 谁发了帖?    已采纳的邻居,他的帖子躺在你的信息流候选区
#    (2) 算法怎么排?  条件A按新旧排+淘汰过期帖;条件B按发布者热度排
#    (3) 你看到几条?  只看排名前 FEED_K 条(注意力有限)
#    (4) 你转发吗?    掷骰子:看到 k 条相关帖,采纳概率 = 1-(1-p)^k
# ==================================================================
def run_once(mode, rng):
    """
    mode = 'chrono' : 时间序信息流(条件A)
    mode = 'engage' : 互动加权信息流(条件B)
    rng  = 随机数发生器。同一颗种子在两种条件下产生完全相同的
           随机数 —— 这就是"配对设计":两种算法面对同一种命运,
           结果差异只能来自算法本身。
    """
    adopted = np.zeros(N, bool)         # 每个人是否已采纳消息;初始全 False
    adopt_t = np.full(N, -1, dtype=int) # 每人是在第几步采纳的;-1=还没采纳
    seeds = rng.choice(N, size=int(N * SEED_PCT), replace=False)
                                        # 随机挑种子用户(replace=False=不重复)
    adopted[seeds] = True               # 种子用户开局就已"发布/转发"
    adopt_t[seeds] = 0                  # 他们的采纳时间记为第 0 步
    curve = [int(adopted.sum())]        # 扩散曲线第 0 个点:当前采纳人数
    feats = np.zeros(N)                 # 每个人的帖子累计被展示几次(算基尼用)
    seen = np.zeros((N, N), bool)       # seen[i,j]=True 表示 i 看到过 j 的帖(算多样性用)
    rows = np.arange(N)[:, None]        # 行号列向量 [[0],[1],...],花式索引用的小工具

    for t in range(1, T + 1):           # ===== 主循环:第 1 步到第 T 步 =====
        valid = adj >= 0                # 哪些位置是真邻居(不是 -1 填充位)
        tN = adopt_t[adj]               # 我的每个邻居是第几步采纳的
        elig = valid & adopted[adj] & (tN >= 0)
                                        # 帖子进入我信息流候选区的条件:
                                        #   是真邻居 & 他已采纳(发了帖) & 时间戳合法
        if mode == "chrono":            # ---- 条件A:时间序 ----
            elig = elig & ((t - tN) <= W_WINDOW)
                                        # 发布超过 W_WINDOW 步的帖子,直接淘汰(过气)
            score = tN.astype(float)    # 排序分 = 发布时间:越新分越大
        else:                           # ---- 条件B:互动加权 ----
            score = hot_pad             # 排序分 = 发布者热度:大V永远靠前,且不过期
        s = np.where(elig, score, -np.inf)
                                        # 不合格的帖子分数设为 -inf(永远排不上)
        idx = np.argsort(-s, axis=1)[:, :FEED_K]
                                        # 每人:候选帖按分数从高到低排,取前 FEED_K 条
        picked = np.take_along_axis(s, idx, axis=1)
                                        # 取出被选中帖子的实际分数
        expo = np.zeros_like(elig)
        expo[rows, idx] = np.isfinite(picked)
                                        # 分数有限的才真的上了信息流 → 标记"这步我看到了谁"
        expo &= (~adopted)[:, None]     # 只统计"未采纳者"的曝光(已采纳的无需再说服)
        n_exp = expo.sum(axis=1)        # 每人这一步看到几条相关帖
        p_step = 1 - (1 - P_BASE) ** n_exp
                                        # 采纳概率随曝光条数叠加(独立事件公式)
        new = (~adopted) & (rng.random(N) < p_step)
                                        # 掷骰子:这一步谁新采纳了
        pu, pc = np.where(expo)         # 列出所有(观看者, 被观看者)配对
        if pu.size:
            vv = adj[pu, pc]            # 配对对应的真实邻居编号
            feats += np.bincount(vv, minlength=N)
                                        # 每被展示一次,热度+1(为基尼累计)
            seen[pu, vv] = True         # 记录"i 看过 j"
        adopt_t[new] = t                # 新采纳者盖时间戳
        adopted |= new                  # 更新全员采纳状态
        curve.append(int(adopted.sum()))
                                        # 扩散曲线新增一个点

    curve = np.array(curve, float) / N  # 人数转成比例(0~1)
    t25 = next((i for i, v in enumerate(curve) if v >= 0.25), np.nan)
                                        # 扩散到 25% 用了几步(速度指标)
    adopters = np.where(adopted)[0]
    return dict(reach=curve[-1],        # 成绩单①:最终触达率
                t25=t25,                #        ②:到达25%的步数
                gini=gini(feats[adopters]),               # ③:曝光基尼系数
                div=seen[adopters].sum(axis=1).mean(),    # ④:平均看过的不同信源数
                curve=curve)            #        ⑤:完整扩散曲线(画图用)

# ==================================================================
# 第 4 步 | Monte Carlo:重复 100 次(随机化设计的仿真版)
# ------------------------------------------------------------------
#  关键:两种条件用同一颗种子 r。default_rng(r) 像一场既定的
#  命运——同样的种子用户、同样的骰子点数。于是两组差异只能
#  归因于算法本身。这就是"控制变量"在仿真里的实现。
# ==================================================================
res = {"chrono": [], "engage": []}      # 两种条件的成绩单仓库
curves = {"chrono": [], "engage": []}   # 两种条件的扩散曲线仓库
print(f"[第4步] Monte Carlo 开始:两种算法各跑 {RUNS} 次(随机种子一一配对)…")
for r in range(RUNS):                   # 第 r 次重复实验
    for mode in ("chrono", "engage"):   # 同一颗种子,两条件各跑一遍
        out = run_once(mode, np.random.default_rng(r))
        curves[mode].append(out.pop("curve"))
        res[mode].append(out)
print("        完成!")

# ==================================================================
# 第 5 步 | 统计检验:差异是"真的"还是"碰巧"?
# ------------------------------------------------------------------
#  Welch t 检验 :两组均值的差距,用"运气"能解释吗?
#                p < 0.05 → 运气很难解释 → 称为"统计显著"
#  Mann-Whitney :不看均值看排名,是 t 检验的稳健版,两法一致更放心
#  Cohen's d    :差距有多大?0.2 小 / 0.5 中 / 0.8 大;>2 就是"肉眼可见"
# ==================================================================
print("\n[第5步] 结果表(条件A 时间序  vs  条件B 互动序):")
print("===== 均值±标准差 | Welch t 检验 | Cohen's d | Mann-Whitney =====")
rows_csv = []
def summarize(metric, name):
    a = np.array([r[metric] for r in res["chrono"]], float)   # A 条件 100 次的成绩
    b = np.array([r[metric] for r in res["engage"]], float)   # B 条件 100 次的成绩
    t, p = stats.ttest_ind(a, b, equal_var=False)             # Welch t 检验
    _, pu = stats.mannwhitneyu(a, b)                          # 秩和检验(交叉验证)
    sp = np.sqrt(((len(a)-1)*a.var(ddof=1) + (len(b)-1)*b.var(ddof=1)) / (len(a)+len(b)-2))
    d = (b.mean() - a.mean()) / sp                            # Cohen's d 效应量
    print(f"{name:12s} 时间序 {a.mean():7.3f}±{a.std():.3f} | 互动序 {b.mean():7.3f}±{b.std():.3f} "
          f"| t={t:7.2f}, p={p:.2e} | d={d:6.2f} | MW p={pu:.2e}")
    for i in range(RUNS):
        rows_csv.append([i, metric, a[i], b[i]])              # 逐次数据存档
    return a, b

a_reach, b_reach = summarize("reach", "最终触达率")
summarize("t25", "到达25%步数")
a_gini, b_gini = summarize("gini", "曝光基尼系数")
a_div, b_div = summarize("div", "信源多样性")

with open("results_tutorial.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)                   # utf-8-sig:让 Excel 打开不乱码
    w.writerow(["run", "metric", "chronological", "engagement"])
    for row in rows_csv:
        w.writerow(row)

# ==================================================================
# 第 6 步 | 画三张图(一图胜千言)
# ------------------------------------------------------------------
#  图1 扩散曲线:横轴步数,纵轴累计触达率;阴影=95%置信区间,
#      区间越窄说明 100 次实验的结果越稳定
#  图2 分布直方图:100 次成绩的分布,两色分开=差异真实存在
#  图3 信源多样性:检验"过滤气泡"假说
# ==================================================================
fig, ax = plt.subplots(figsize=(8, 4.6), dpi=150)
for key, c, lab in [("chrono", C_A, "时间序排序(A)"), ("engage", C_B, "互动加权排序(B)")]:
    arr = np.array(curves[key]) * 100
    m = arr.mean(0)                                            # 100 次的平均曲线
    se = 1.96 * arr.std(0) / np.sqrt(arr.shape[0])             # 95% 置信区间半宽
    ax.plot(m, color=c, lw=2.2, label=lab)
    ax.fill_between(np.arange(arr.shape[1]), m - se, m + se, color=c, alpha=0.15)
    ax.annotate(f"最终 {m[-1]:.1f}%", xy=(len(m) - 1, m[-1]),
                xytext=(len(m) - 6.5, m[-1] + 3.5), color=c, fontsize=10, fontweight="bold")
ax.axhline(25, ls="--", lw=0.8, color="gray", alpha=0.6)
ax.set_xlabel("仿真步"); ax.set_ylabel("累计触达率 (%)")
ax.set_title("同一网络、同一种子,只改变排序规则:信息扩散曲线(均值±95%CI)")
ax.legend(loc="lower right", frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("tutorial_fig1_curves.png"); plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(10, 4), dpi=150)
for ax_, (a, b, name) in zip(axes, [(a_reach, b_reach, "最终触达率"),
                                    (a_gini, b_gini, "曝光集中度(基尼系数)")]):
    ax_.hist(a, bins=20, alpha=0.65, color=C_A, label="时间序")
    ax_.hist(b, bins=20, alpha=0.65, color=C_B, label="互动加权")
    ax_.axvline(a.mean(), color=C_A, ls="--", lw=1.5)          # 蓝色虚线=A平均
    ax_.axvline(b.mean(), color=C_B, ls="--", lw=1.5)          # 橙色虚线=B平均
    ax_.set_title(f"{name}分布({RUNS}次仿真)")
    ax_.set_xlabel(name); ax_.set_ylabel("次数")
    ax_.legend(frameon=False)
    ax_.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("tutorial_fig2_distributions.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=150)
ax.hist(a_div, bins=22, alpha=0.65, color=C_A, label="时间序")
ax.hist(b_div, bins=22, alpha=0.65, color=C_B, label="互动加权")
ax.axvline(a_div.mean(), color=C_A, ls="--", lw=1.5)
ax.axvline(b_div.mean(), color=C_B, ls="--", lw=1.5)
ax.set_xlabel("普通用户平均看过的不同信源数"); ax.set_ylabel("用户数")
ax.set_title("信源多样性:互动加权排序是否制造了\"信息茧房\"?")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("tutorial_fig3_diversity.png"); plt.close(fig)

print("""
[完成] 三句话带走结论:
  1) 密集网络里两种算法都能传遍全网,差异在"谁被看见":
     互动序的曝光基尼显著更高 —— 算法制造注意力垄断。
  2) "过滤气泡"并非铁律:本配置下互动序降低信源多样性,
     但去指南做练习5(稀疏社会),你会看到效应反转。
  3) 方法论收获:同一张网 + 同一种随机命运 + 只改算法 = 因果隔离;
     t 检验给 p 值,Cohen's d 给大小,两个都报才算完整。

生成的文件(和本脚本在同一文件夹):
  results_tutorial.csv            逐次数据,Excel 可打开
  tutorial_fig1_curves.png        扩散曲线
  tutorial_fig2_distributions.png 触达率与基尼分布
  tutorial_fig3_diversity.png     信源多样性

下一步:打开《手把手运行指南.md》,做第 4 节的 5 个练习。
""")
