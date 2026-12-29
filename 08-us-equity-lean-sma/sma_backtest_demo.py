"""
第一课：SPY 双均线择时策略回测（教学示例，可直接运行）
======================================================
策略假设：短期均线在长期均线上方 → 趋势向上 → 持有 SPY；
         短期均线在长期均线下方 → 趋势转弱 → 空仓持币。

这个脚本演示新手最容易忽略的四个工程要点：
1. 无前视偏差：今天收盘算出的信号，最早"明天"才能产生持仓（pos = sig.shift(1)）
2. 交易成本：每次换仓按单边 bps 计入（佣金 + 滑点）
3. 样本内 / 样本外切分：前半段调参，后半段检验，绝不合并评估
4. 基准对照：任何策略都必须和"买入持有"比较

依赖：pip install yfinance pandas numpy matplotlib
运行：python3 sma_backtest_demo.py
"""

import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TICKER = "SPY"
START = "2005-01-01"
FAST, SLOW = 10, 50          # 默认参数：10 日 / 50 日均线
COST_BPS = 5                 # 单边成本（佣金+滑点），对 SPY 属于偏保守假设
IS_END = "2015-12-31"        # 2005-2015 为样本内（调参区），2016 至今为样本外（考试区）


# ---------- 数据 ----------
def download(ticker: str = TICKER, start: str = START) -> pd.Series:
    df = yf.download(ticker, start=start, progress=False, auto_adjust=True)
    if isinstance(df.columns, pd.MultiIndex):          # 兼容 yfinance 多层列
        df = df.xs(ticker, axis=1, level="Ticker")
    return df["Close"].dropna()


# ---------- 回测引擎（向量化） ----------
def run_backtest(close: pd.Series, fast: int, slow: int, cost_bps: float = COST_BPS):
    ret = close.pct_change()
    sig = (close.rolling(fast).mean() > close.rolling(slow).mean()).astype(float)
    pos = sig.shift(1).fillna(0.0)          # 核心：明日仓位 = 今日信号（无前视偏差）
    strat_ret = pos * ret - pos.diff().abs().fillna(0) * cost_bps / 1e4
    return pd.DataFrame({"ret": ret.fillna(0), "pos": pos, "strat": strat_ret})


# ---------- 绩效指标 ----------
def metrics(daily: pd.Series, freq: int = 252) -> dict:
    d = daily.dropna()
    eq = (1 + d).cumprod()
    years = len(d) / freq
    cagr = eq.iloc[-1] ** (1 / years) - 1
    vol = d.std() * np.sqrt(freq)
    sharpe = d.mean() / d.std() * np.sqrt(freq)
    max_dd = (eq / eq.cummax() - 1).min()
    return dict(cagr=cagr, vol=vol, sharpe=sharpe, max_dd=max_dd)


def fmt(m: dict) -> str:
    return (f"年化 {m['cagr']:7.2%} | 波动 {m['vol']:6.2%} | "
            f"夏普 {m['sharpe']:5.2f} | 最大回撤 {m['max_dd']:7.2%}")


def slice_report(df: pd.DataFrame, label: str) -> None:
    n_trades = int((df["pos"].diff().abs() > 0).sum())
    held = (df["pos"] != 0).mean()
    print(f"\n[{label}]  ({df.index[0].date()} ~ {df.index[-1].date()})")
    print(f"  策略     : {fmt(metrics(df['strat']))}")
    print(f"  买入持有 : {fmt(metrics(df['ret']))}")
    print(f"  换仓次数 {n_trades}（约 {n_trades / (len(df) / 252):.1f} 次/年），"
          f"持仓时间占比 {held:.0%}")


# ---------- 参数扫描（观察过拟合） ----------
def sweep(close: pd.Series) -> pd.DataFrame:
    rows = []
    for f in (5, 10, 15, 20):
        for s in (40, 60, 80, 100, 120, 150):
            if f >= s:
                continue
            bt = run_backtest(close, f, s)
            is_m = metrics(bt.loc[:IS_END, "strat"])
            oos_m = metrics(bt.loc[IS_END:, "strat"])
            rows.append(dict(fast=f, slow=s, is_sharpe=is_m["sharpe"],
                             oos_sharpe=oos_m["sharpe"]))
    return pd.DataFrame(rows)


# ---------- 主流程 ----------
def main() -> None:
    close = download()
    print(f"数据：{TICKER} 复权日线 {close.index[0].date()} ~ {close.index[-1].date()}，"
          f"共 {len(close)} 个交易日")

    bt = run_backtest(close, FAST, SLOW)
    slice_report(bt, "全样本 2005-2026")
    slice_report(bt.loc[:IS_END], "样本内 2005-2015（调参区）")
    slice_report(bt.loc[IS_END:], "样本外 2016-2026（考试区）")

    sw = sweep(close)
    best = sw.loc[sw["is_sharpe"].idxmax()]
    oos_rank = int(sw["oos_sharpe"].rank(ascending=False)[best.name])
    print(f"\n参数扫描（夏普比率，样本内 vs 样本外）——共 {len(sw)} 组参数：")
    print(sw.pivot(index="fast", columns="slow", values="is_sharpe")
            .round(2).to_string())
    print(sw.pivot(index="fast", columns="slow", values="oos_sharpe")
            .round(2).to_string())
    print(f"\n样本内最优参数 fast={int(best['fast'])}/slow={int(best['slow'])}"
          f"（IS 夏普 {best['is_sharpe']:.2f}），"
          f"它在样本外的夏普排名只有第 {oos_rank}/{len(sw)} 名"
          f"（OOS 夏普 {best['oos_sharpe']:.2f}）——这就是过拟合的直观证据。")

    # ---------- 画图 ----------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 8), sharex=True)
    ax1.plot(close.index, close, lw=0.8, color="#1f77b4", label=f"{TICKER} (adj close)")
    ax1.plot(close.index, close.rolling(FAST).mean(), lw=0.8, color="#ff7f0e",
             label=f"SMA {FAST}")
    ax1.plot(close.index, close.rolling(SLOW).mean(), lw=0.8, color="#2ca02c",
             label=f"SMA {SLOW}")
    ax1.set_yscale("log")
    ax1.set_title(f"{TICKER} price with SMA{FAST}/SMA{SLOW} (log scale)")
    ax1.legend(loc="upper left")

    eq_s = (1 + bt["strat"]).cumprod()
    eq_b = (1 + bt["ret"]).cumprod()
    ax2.plot(eq_s.index, eq_s, lw=1.0, color="#d62728",
             label=f"SMA {FAST}/{SLOW} strategy (net of costs)")
    ax2.plot(eq_b.index, eq_b, lw=1.0, color="#7f7f7f", label="Buy & hold")
    ax2.set_yscale("log")
    ax2.set_title("Equity curve: strategy vs buy & hold ($1 initial)")
    ax2.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig("sma_backtest.png", dpi=140)
    print("\n图表已保存：sma_backtest.png")


if __name__ == "__main__":
    main()
