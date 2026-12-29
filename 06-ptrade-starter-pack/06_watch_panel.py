# -*- coding: utf-8 -*-
"""
策略 06｜看盘面板（把你在行情软件里看到的指标，每天打印成一行日志）
------------------------------------------------------------
用途：这不是交易策略，是一只"自动复盘器"。
      每天收盘后，把截图里那些数字（涨跌幅、均线、量能、MACD、位置、相对强度）
      算出来打到日志里，用来练习读盘，也用来核对软件界面上的数字。

用法：
  1. 把 g.watch_list 改成你要盯的票（建议 3~5 只）。
  2. 回测或仿真，频率选「日线」。
  3. 看日志里每天一段【看盘】，对照软件的 K 线图核一遍。

字段含义见每一行的注释；缩写：MA=均线，DIF/DEA=MACD 双线，RS=相对强度。
"""


def initialize(context):
    # 平安银行是 000001.SZ（深市）；000001.SS 是上证指数，别搞混 —— 这是最常见的坑
    g.watch_list = ['000001.SZ', '600519.SS', '510300.SS']
    g.benchmark = '000300.SS'      # 相对强度的参照物
    g.n = 120                      # 取 120 根日线，够算 MA60 和稳定的 EMA
    set_universe(g.watch_list)
    set_benchmark(g.benchmark)
    log.info('【初始化】看盘标的=%s' % g.watch_list)


def handle_data(context, data):
    bench = get_history(g.n, '1d', 'close', g.benchmark, fq='pre', include=True)
    bench_chg = _ret(bench[g.benchmark].values, 20) if bench is not None else 0.0

    for sec in g.watch_list:
        _print_one(sec, bench_chg)


def _print_one(sec, bench_chg):
    df = get_history(g.n, '1d', 'close', sec, fq='pre', include=True)
    vdf = get_history(g.n, '1d', 'volume', sec, fq='pre', include=True)
    if df is None or vdf is None or len(df) < 30:
        log.info('【看盘】%s 数据不足，跳过' % sec)
        return

    c = [float(x) for x in df[sec].values]
    v = [float(x) for x in vdf[sec].values]

    price = c[-1]
    chg1 = (c[-1] / c[-2] - 1) * 100 if len(c) >= 2 else 0.0   # 当日涨跌幅 %
    ma5 = _ma(c, 5)
    ma10 = _ma(c, 10)
    ma20 = _ma(c, 20)
    ma60 = _ma(c, 60)
    vol = v[-1]
    vol_ma5 = _ma(v, 5)
    vol_x = vol / vol_ma5 if vol_ma5 > 0 else 0.0               # 量能倍数（非按时段折算的量比）

    hi20, lo20 = max(c[-20:]), min(c[-20:])
    pos = (price - lo20) / (hi20 - lo20) * 100 if hi20 > lo20 else 50.0  # 20日区间位置 %

    dif, dea, bar = _macd(c)
    ret20 = _ret(c, 20) * 100
    rs = ret20 - bench_chg * 100                                # 相对强度：跑赢基准多少 %

    # 均线排列
    if ma5 > ma10 > ma20 > ma60:
        trend = '多头排列'
    elif ma5 < ma10 < ma20 < ma60:
        trend = '空头排列'
    else:
        trend = '纠缠'

    # MACD 状态
    if dif > dea and dif > 0:
        mstate = '零轴上金叉(强)'
    elif dif > dea:
        mstate = '零轴下金叉(反弹)'
    elif dif > 0:
        mstate = '零轴上死叉(回调)'
    else:
        mstate = '零轴下死叉(弱)'

    # 量能状态
    if vol_x >= 1.5:
        vstate = '显著放量'
    elif vol_x >= 1.1:
        vstate = '温和放量'
    elif vol_x >= 0.9:
        vstate = '量能持平'
    else:
        vstate = '缩量'

    log.info('【看盘】%s 收%.2f 涨跌%+.2f%% | 均线: MA5=%.2f MA10=%.2f MA20=%.2f MA60=%.2f %s'
             % (sec, price, chg1, ma5, ma10, ma20, ma60, trend))
    log.info('         量: %.1f万手 量能%.2f倍 %s | 位置: 20日区间%.0f%% (低%.2f 高%.2f)'
             % (vol / 1e4, vol_x, vstate, pos, lo20, hi20))
    log.info('         MACD: DIF=%.3f DEA=%.3f 柱=%.3f %s | 20日%+.1f%% 相对强度%+.1f%%'
             % (dif, dea, bar, mstate, ret20, rs))


def _ma(vals, n):
    if len(vals) < n:
        n = len(vals)
    return sum(vals[-n:]) / float(n)


def _ret(vals, n):
    """n 个交易日涨幅（小数，非百分比）"""
    if len(vals) <= n or vals[-n - 1] <= 0:
        return 0.0
    return vals[-1] / vals[-n - 1] - 1


def _ema(vals, n):
    k = 2.0 / (n + 1)
    e = vals[0]
    out = [e]
    for x in vals[1:]:
        e = x * k + e * (1 - k)
        out.append(e)
    return out


def _macd(closes, fast=12, slow=26, signal=9):
    """返回 (DIF, DEA, 柱)，柱 = 2*(DIF-DEA)，与通达信/PTrade 显示口径一致"""
    if len(closes) < slow + signal:
        return 0.0, 0.0, 0.0
    ef = _ema(closes, fast)
    es = _ema(closes, slow)
    dif = [a - b for a, b in zip(ef, es)]
    dea = _ema(dif, signal)
    return dif[-1], dea[-1], 2 * (dif[-1] - dea[-1])
