# -*- coding: utf-8 -*-
# ============================================================
# 做法 B:低关注度 + 温和回调 策略(BigQuant AIStudio 专用)
# ------------------------------------------------------------
# 核心逻辑(只有一句话):
#   "近5日温和回调(-6%~-2%) 且 讨论热度平静(换手<平时1.5倍)"
#   的股票 = 无人关注的过度反应 -> 买入等修复
#   (对照实验:上一版"高关注度+暴跌"策略,回测累计 -18.96%)
#
# 使用方法:
#   1. 登录 bigquant.com -> AIStudio -> 新建"空白代码"策略
#   2. 把整个文件内容粘贴进代码单元格
#   3. 用普通运行(▶ 或 Shift+Enter),不要用调试/逐行运行
#      (BigQuant 策略引擎是编译代码,调试器会导致内核崩溃)
#   4. 先看 initialize 打印的"信号总数":覆盖交易日过半才正常;
#      太少就把 drop_high 放宽到 -0.01 或 attn_ratio 放宽到 2.0
# ============================================================

# ============================================================
# 第 1 部分:导入工具包
#   dai      = 数据查询工具(从 BigQuant 海量数据库捞数据)
#   bigtrader= 交易模拟器(模拟每天下单买卖、生成回测报告)
# ============================================================
from bigquant import dai, bigtrader


# ============================================================
# 第 2 部分:initialize —— 开机总开关(整个回测只跑一次)
# ============================================================
def initialize(context):
    """初始化:设手续费、设参数、一次性查好全期选股信号"""
    # ---- 2.1 设置手续费(防"账面赚钱、交完费亏钱"的自欺欺人)----
    # 买一次收 0.03% 佣金;卖一次收 0.13%(佣金+印花税);每笔最少 5 元
    from bigtrader.finance.commission import PerOrder
    context.set_commission(PerOrder(buy_cost=0.0003, sell_cost=0.0013, min_cost=5))

    # ---- 2.2 策略参数(集中放在 context 背包里,做实验只改这里)----
    context.stock_num = 20        # 每次同时持有几只股票(分散风险)
    context.rebalance_days = 5    # 每 5 个交易日调一次仓(控制换手率)
    context.drop_low = -0.06      # 5日跌幅下限(温和回调区间的下沿)
    context.drop_high = -0.02     # 5日跌幅上限(上沿;暴跌的票不要,会接飞刀)
    context.attn_ratio = 1.5      # 关注度上限:当天换手必须低于平时1.5倍(没人讨论)

    # ---- 2.3 计数器:handle_data 每天让它 +1,用来判断"今天是不是调仓日" ----
    context.extension["bar_index"] = 0

    # ---- 2.4 SQL:一次性算好整个回测期的选股信号 ----
    # SQL 是"向数据库要数据的语言":FROM=从哪张表借,SELECT=要哪几列,
    # WHERE=资格审查(谁没资格),QUALIFY=成绩筛选(够不够格录取)
    # 带 $ 的占位符会在运行时被替换成上面的参数值
    sql = """
    SELECT
        date,                                                   -- 日期
        instrument,                                             -- 股票代码
        close,                                                  -- 收盘价
        -- 近5日涨跌幅 = 今天收盘价 / 5天前收盘价 - 1 (m_lag=取N天前的值)
        close / m_lag(close, 5) - 1 AS ret5,
        -- 关注度 = 今天换手率 / 过去20天平均换手率 (m_ta_sma=N日均值)
        -- 等于1=和平时一样;0.5=冷清一半;+0.0001是防除零
        turn / (m_ta_sma(turn, 20) + 0.0001) AS attention,
        -- 每天各自按关注度从低到高排队编号:1号=最冷清(PARTITION BY=每天各排各的)
        ROW_NUMBER() OVER (PARTITION BY date ORDER BY attention ASC) AS rn,
        -- 等权:每只股票仓位 = 1/20 = 5%
        1.0 / $stock_num AS weight
    FROM cn_stock_prefactors        -- 全市场股票每日预计算因子表
    WHERE
        st_status = 0                       -- 剔除 ST 股(退市风险"差生")
        AND suspended = 0                   -- 剔除停牌(停牌想卖也卖不掉)
        AND is_risk_warning = 0             -- 剔除风险警示名单
        AND list_days > 120                 -- 剔除上市不满120天的新股(走势不正常)
        AND float_market_cap > 2000000000   -- 剔除流通市值<20亿的小票(易被操纵)
        AND turn IS NOT NULL                -- 剔除换手率数据缺失的
        AND close IS NOT NULL               -- 剔除价格数据缺失的
    QUALIFY
        ret5 BETWEEN $drop_low AND $drop_high   -- 温和回调(-6%~-2%),不是暴跌
        AND attention < $attn_ratio             -- 关注度平静(没人讨论)
        AND rn <= $stock_num                    -- 只要当天"最冷清排行"前20名
    ORDER BY date, attention ASC    -- 按日期、关注度排序输出
    """
    # filters:限定日期范围(起始日往前多取40天,保证20日均线有历史数据可算)
    # .df():把查询结果变成 pandas 表格,存进 context 背包供每天取用
    context.data = dai.query(
        sql,
        filters={"date": [context.add_trading_days(context.start_date, -40),
                          context.end_date]},
        params={"stock_num": context.stock_num,
                "drop_low": context.drop_low,
                "drop_high": context.drop_high,
                "attn_ratio": context.attn_ratio},
    ).df()

    # ---- 2.5 自检打印:条件太严会导致"常年空仓",先确认信号够多 ----
    print(f"信号总数: {len(context.data)} 行, 覆盖 {context.data['date'].nunique()} 个交易日")


# ============================================================
# 第 3 部分:handle_data —— 每天上班的机器人
# ============================================================
def handle_data(context, data):
    """每个交易日执行:调仓日按信号换仓,其他日子直接下班"""
    import pandas as pd

    # ---- 3.1 判断今天是不是调仓日 ----
    # 计数器 +1;只有第 1, 6, 11, 16... 天(% 5 余 1)才干活,其余 return 下班
    context.extension["bar_index"] += 1
    if context.extension["bar_index"] % context.rebalance_days != 1:
        return

    # ---- 3.2 从背包总名单里取"今天"的切片 ----
    # data.current_dt=今天日期, strftime=转成 "2026-11-20" 格式
    today = data.current_dt.strftime("%Y-%m-%d")
    today_df = context.data[context.data["date"] == today]

    # 当天没有符合条件的股票 -> 空仓等待
    if today_df is None or len(today_df) == 0:
        print(f"{today} 无信号,空仓")
        return

    target = set(today_df["instrument"].tolist())              # 今天应持有的名单
    holding = set(context.get_account_positions().keys())      # 当前实际持仓

    # ---- 3.3 先卖:拿着但不在新名单里的,全部清仓(先卖回笼资金,才能买)----
    for inst in holding - target:
        context.order_target_percent(inst, 0)

    # ---- 3.4 再买:名单内每只买到 5% 仓位 ----
    # order_target_percent = "不管之前多少,调到目标比例为止"
    # (比例没变就不会下单,自动降低换手)
    for _, row in today_df.iterrows():
        pos = row.get("weight", 0)
        pos = 0.0 if pd.isnull(pos) else float(pos)   # 防御:权重缺失按0处理,不崩溃
        context.order_target_percent(row["instrument"], pos)


# ============================================================
# 第 4 部分:bigtrader.run —— 启动命令(把一切串起来)
# ============================================================
perf = bigtrader.run(
    market=bigtrader.Market.CN_STOCK,        # 市场:A股
    frequency=bigtrader.Frequency.DAILY,     # 频率:每天(日K线)
    start_date="2022-01-01",                 # 虚拟时间从这里开始演
    end_date="2026-11-18",                   # 演到这里结束
    capital_base=1000000,                    # 初始虚拟资金 100 万
    benchmark="000300.SH",                   # 对手盘:沪深300指数
    initialize=initialize,                   # 挂上开机总开关
    handle_data=handle_data,                 # 挂上每日机器人
    order_price_field_buy="open",            # 次日开盘价成交 —— 防前视偏差:
    order_price_field_sell="open",           #   今天收盘后算的信号,最早明天才能买
)
