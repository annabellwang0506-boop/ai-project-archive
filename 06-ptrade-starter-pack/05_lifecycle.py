# -*- coding: utf-8 -*-
"""
策略 05｜时间线骨架（看清策略什么时候跑）
------------------------------------------------------------
不用下单，只打印日志，用来搞明白 PTrade 的回调函数在什么时刻被调用。
建议频率：日线，回测区间选 3~5 个交易日就够看。
观察：一天里【盘前】->【开盘前定时】->【handle_data】->【盘后】的先后顺序。
"""


def initialize(context):
    g.security = '510300.SS'
    set_universe(g.security)
    set_benchmark('000300.SS')
    # 盘前定时任务：9:15 之后可用（仿真/回测都支持）
    run_daily(context, my_morning_job, time='09:20')
    log.info('【初始化】只执行一次')


def before_trading_start(context, data):
    log.info('【盘前】before_trading_start：每天开盘前一次')


def my_morning_job(context):
    log.info('【定时】run_daily 09:20 触发')


def handle_data(context, data):
    price = data[g.security].price
    log.info('【盘中】handle_data：日线频率下每天一次，现价=%.3f' % price)


def after_trading_end(context, data):
    log.info('【盘后】after_trading_end：收盘后一次，可做统计/落盘')
