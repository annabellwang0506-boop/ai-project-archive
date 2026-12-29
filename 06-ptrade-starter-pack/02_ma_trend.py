# -*- coding: utf-8 -*-
"""
策略 02｜双均线趋势（单只 ETF）
------------------------------------------------------------
逻辑：
  1. 用最近 N 日收盘价算快线 MA5、慢线 MA20（含当日）。
  2. MA5 > MA20（多头排列）且空仓 -> 用 95% 仓位买入。
  3. MA5 < MA20（空头排列）且持仓 -> 清仓。
  4. 持仓期间，若价格较成本价回撤超过 8% -> 无条件止损。
建议频率：日线
学什么：取历史数据、算指标、按目标市值下单、状态判断、简单风控。
注意：if 结尾的 return 是为了同一天不做两件事，养成习惯。
"""


def initialize(context):
    g.security = '510300.SS'
    g.fast = 5                  # 快线周期
    g.slow = 20                 # 慢线周期
    g.position_pct = 0.95       # 目标仓位
    g.stop_loss = 0.08          # 止损线：-8%
    g.entry_price = 0.0         # 记录建仓价
    set_universe(g.security)
    set_benchmark('000300.SS')
    # 回测时才有意义；若你的券商版本报参数错，整行删掉即可
    set_commission(commission_ratio=0.0003, min_commission=5.0, type='STOCK')
    set_slippage(slippage=0.002)


def handle_data(context, data):
    df = get_history(g.slow, '1d', 'close', g.security, fq='pre', include=True)
    if df is None or len(df) < g.slow:
        log.info('【跳过】历史数据不足 %d 条' % g.slow)
        return

    closes = df[g.security].values
    ma_fast = sum(closes[-g.fast:]) / g.fast
    ma_slow = sum(closes[-g.slow:]) / g.slow
    price = data[g.security].price

    holding = 0
    if g.security in context.portfolio.positions:
        holding = context.portfolio.positions[g.security].amount

    # 1) 止损优先：先保命，再谈趋势
    if holding > 0 and g.entry_price > 0 and price <= g.entry_price * (1 - g.stop_loss):
        order_target_value(g.security, 0)
        log.info('【止损】现价=%.3f 成本=%.3f 清仓' % (price, g.entry_price))
        g.entry_price = 0.0
        return

    # 2) 多头排列 -> 建仓
    if ma_fast > ma_slow:
        if holding == 0:
            target = context.portfolio.portfolio_value * g.position_pct
            order_value(g.security, target)          # 按金额买入
            g.entry_price = price
            log.info('【买入】MA5=%.3f > MA20=%.3f 目标金额=%.0f 现价=%.3f'
                     % (ma_fast, ma_slow, target, price))
        return

    # 3) 空头排列 -> 清仓
    if holding > 0:
        order_target_value(g.security, 0)            # 目标市值 0 = 全部卖出
        log.info('【卖出】MA5=%.3f < MA20=%.3f 清仓' % (ma_fast, ma_slow))
        g.entry_price = 0.0
