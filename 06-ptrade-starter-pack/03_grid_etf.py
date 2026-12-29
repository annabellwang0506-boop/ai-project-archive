# -*- coding: utf-8 -*-
"""
策略 03｜ETF 网格（震荡市专用）
------------------------------------------------------------
逻辑：
  1. 首次运行时按 base_value 建底仓，并记下基准价 anchor。
  2. 之后价格每偏离 anchor 一个 step（3%），就把目标市值挪动一格 grid_value。
     跌 1 格 -> 加仓，跌 2 格 -> 再加，最多加 max_grid 格；
     涨 1 格 -> 减仓，最多减 max_grid 格。
  3. 用 order_target_value 把市值直接调整到"应有的位置"，不用自己算股数。
建议频率：日线（想做日内网格就切分钟频率 + run_daily 定时）
学什么：状态变量、分批建仓、目标市值调仓。
风险：单边下跌会一路加仓到满仓，单边上涨会一路减到空仓——网格只适合震荡。
"""


def initialize(context):
    g.security = '510300.SS'
    g.base_value = 30000        # 底仓金额
    g.grid_value = 5000         # 每格金额
    g.step = 0.03               # 网格间距 3%
    g.max_grid = 4              # 上下各最多 4 格
    g.anchor = 0.0              # 基准价
    g.level = 0                 # 当前格数：正=加仓侧，负=减仓侧
    set_universe(g.security)
    set_benchmark('000300.SS')


def handle_data(context, data):
    price = data[g.security].price
    if price is None or price <= 0:
        return

    # 1) 还没底仓：建底仓并定锚
    if g.anchor <= 0:
        order_value(g.security, g.base_value)
        g.anchor = price
        g.level = 0
        log.info('【建底仓】anchor=%.3f 金额=%d' % (price, g.base_value))
        return

    # 2) 计算当前应该在第几格（int 向 0 取整，正负都正确）
    diff = (price - g.anchor) / g.anchor
    level = int(-diff / g.step)
    if level > g.max_grid:
        level = g.max_grid
    if level < -g.max_grid:
        level = -g.max_grid

    if level == g.level:
        return                                  # 没跨格，不动

    # 3) 把市值调到目标位置
    target_value = g.base_value + level * g.grid_value
    if target_value < 0:
        target_value = 0
    if target_value > context.portfolio.portfolio_value:
        target_value = context.portfolio.portfolio_value
    order_target_value(g.security, target_value)
    log.info('【网格】%d -> %d 格 现价=%.3f 目标市值=%.0f'
             % (g.level, level, price, target_value))
    g.level = level
