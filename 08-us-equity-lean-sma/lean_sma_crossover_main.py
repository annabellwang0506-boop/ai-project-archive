# ============================================================
# QuantConnect 入门算法：SPY 双均线择时
# 与本地教学脚本 sma_backtest_demo.py 同参数（10/50 日均线），
# 方便你在两个环境之间对比结果。
#
# 使用方法（云端，推荐新手）：
#   1. 注册 https://www.quantconnect.com（免费）
#   2. Create Project → Equity/Python
#   3. 用本文件内容替换生成的 main.py
#   4. 点 Backtest，几秒后看结果页（夏普、回撤、年化、交易明细）
#
# 使用方法（本地 LEAN CLI）：
#   pip install lean
#   lean login && lean init && lean create-project "SmaCrossover"
#   用本文件替换 main.py 后：lean cloud backtest "SmaCrossover" --open
#   （或 lean backtest "SmaCrossover" 本地跑，需要 Docker + 本地数据）
# ============================================================

from AlgorithmImports import *


class SmaCrossoverAlgorithm(QCAlgorithm):

    def initialize(self):
        # 回测区间从 2016 年起，对齐本地 demo 的"样本外"起点
        self.set_start_date(2016, 1, 1)
        self.set_cash(100_000)          # 初始资金
        self.set_benchmark("SPY")       # 基准 = 买入持有 SPY，结果页自动对比

        # 添加标的：LEAN 自动处理交易日历、复权、休市日
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol

        # 内置指标：云端增量计算，不需要自己写 rolling/shift
        self.fast = self.simple_moving_average(self.spy, 10, Resolution.DAILY)
        self.slow = self.simple_moving_average(self.spy, 50, Resolution.DAILY)

        # 用 IBKR 费率模型：比默认零佣金更接近实盘
        self.set_brokerage_model(
            BrokerageName.INTERACTIVE_BROKERS_BROKERAGE, AccountType.MARGIN
        )

    def on_data(self, data: Slice):
        # 预热期：50 日均线填满之前不交易（对应本地 demo 里前 50 天无信号）
        if self.is_warming_up:
            return
        if not (self.fast.is_ready and self.slow.is_ready):
            return

        holdings = self.portfolio[self.spy]

        # 金叉：短期均线在长期均线上方 → 全仓持有
        if self.fast.current.value > self.slow.current.value:
            if not holdings.invested:
                self.set_holdings(self.spy, 1.0)   # 100% 仓位
        # 死叉：短期均线在长期均线下方 → 清仓持币
        elif holdings.invested:
            self.liquidate(self.spy)

    # ---------- 课后练习（改完重新 Backtest）----------
    # 1. 把 10/50 改成 20/100，结论变吗？
    # 2. 把 SPY 换成 QQQ 或 SPY+QQG 双标的轮动
    # 3. initialize 里加 self.set_start_date(2006, 1, 1) 看完整历史
    # 4. 进阶：用 self.schedule.on(...) 改成每周调仓一次，换手率下降多少？
