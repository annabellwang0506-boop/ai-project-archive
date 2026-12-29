# -*- coding: utf-8 -*-
"""
策略 04｜动量轮动（指数成分股，等权持有前 N）
------------------------------------------------------------
逻辑：
  1. 每个交易日盘前取一次指数成分股（这里用沪深300）。
  2. 每 20 个交易日调仓一次：算每只成分股最近 20 个交易日的涨幅，取前 5 名。
  3. 清掉不在名单里的持仓，前 5 名等权买入（用 98% 仓位，留点手续费余量）。
建议频率：日线
学什么：批量取数据、排序选股、组合调仓、定时任务（用计数器实现，不依赖日期接口）。
注意：这里用"交易日计数器"而不是自然月，回测和仿真表现一致，也好理解。
"""


def initialize(context):
    g.index_code = '000300.SS'      # 沪深300；中证500 换成 '000905.SS'
    g.hold_num = 5                  # 持有几只
    g.lookback = 20                 # 动量回看天数
    g.rebalance_every = 20          # 每 20 个交易日轮动一次
    g.day_count = 0                 # 已运行交易日计数
    g.stocks = []
    set_benchmark('000300.SS')


def before_trading_start(context, data):
    """每天开盘前刷新一次成分股与股票池，避免用到过期名单。"""
    g.stocks = get_index_stocks(g.index_code)
    if g.stocks:
        set_universe(g.stocks)
    log.info('【盘前】成分股数量=%d' % len(g.stocks))


def handle_data(context, data):
    g.day_count += 1
    if (g.day_count - 1) % g.rebalance_every != 0:
        return
    rebalance(context, data)


def rebalance(context, data):
    if not g.stocks:
        log.info('【调仓】成分股为空，跳过')
        return

    # 1) 批量取收盘价，算区间涨幅
    df = get_history(g.lookback, '1d', 'close', g.stocks, fq='pre')
    if df is None or len(df) < g.lookback:
        log.info('【调仓】历史数据不足，跳过')
        return

    scores = []
    for sec in g.stocks:
        if sec not in df.columns:
            continue
        col = df[sec].dropna()
        if len(col) < g.lookback:
            continue                        # 次新股 / 长期停牌
        if col.iloc[0] <= 0 or col.iloc[-1] <= 0:
            continue
        scores.append((sec, col.iloc[-1] / col.iloc[0] - 1))

    if len(scores) < g.hold_num:
        log.info('【调仓】可用标的不足 %d 只，跳过' % g.hold_num)
        return

    scores.sort(key=lambda x: x[1], reverse=True)
    top = [s for s, r in scores[:g.hold_num]]
    log.info('【调仓】前 %d 名：%s' % (g.hold_num, top))

    # 2) 先卖不在名单里的（卖出资金当日可用于买入）
    for sec in list(context.portfolio.positions.keys()):
        if sec not in top:
            order_target_value(sec, 0)

    # 3) 再等权买入
    target_value = context.portfolio.portfolio_value * 0.98 / len(top)
    for sec in top:
        order_target_value(sec, target_value)
