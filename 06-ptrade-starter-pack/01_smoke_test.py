# -*- coding: utf-8 -*-
"""
策略 01｜冒烟测试（Smoke Test）
------------------------------------------------------------
目的：确认「写代码 -> 回测 -> 仿真运行 -> 看日志/持仓」这条链路是通的。
做法：每天打印一次行情和账户；第一次运行时买 1 万元沪深300ETF。
建议频率：日线
预期日志：每天一条【心跳】；第一条之后多一条【持仓】
"""


def initialize(context):
    g.security = '510300.SS'        # 沪深300ETF：上交所 .SS，深交所 .SZ（不是 .SH）
    g.bought = False                # 是否已经下过单（g 是策略级全局变量）
    set_universe(g.security)        # 设置股票池，必填
    set_benchmark('000300.SS')      # 业绩基准
    log.info('【初始化】标的=%s 初始资金=%.2f'
             % (g.security, context.portfolio.cash))


def handle_data(context, data):
    price = data[g.security].price

    # 1) 心跳：确认策略在跑、数据正常
    log.info('【心跳】最新价=%.3f 可用资金=%.2f 总资产=%.2f'
             % (price, context.portfolio.cash, context.portfolio.portfolio_value))

    # 2) 只下一次单，验证下单链路
    if not g.bought:
        order_value(g.security, 10000)      # 按金额买入，自动取整到 100 股
        g.bought = True
        log.info('【下单】按金额买入 10000 元')

    # 3) 打印持仓：amount=总持仓，enable_amount=今天可卖（T+1）
    for sec in context.portfolio.positions:
        pos = context.portfolio.positions[sec]
        log.info('【持仓】%s 数量=%d 可用=%d 成本价=%.3f'
                 % (sec, pos.amount, pos.enable_amount, pos.cost_basis))
