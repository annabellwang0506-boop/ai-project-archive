# -*- coding: utf-8 -*-
# ============================================================
# PTrade 国债逆回购"自动扫货"策略(仿真/交易环境专用,不用于回测)
# ------------------------------------------------------------
# 逻辑(每天 14:55 自动执行一次):
#   1. 判断窗口:是否处于"月末 / 季末 / 长假前"的高利率窗口
#   2. 查 GC001(沪市 204001.SS) / R-001(深市 131810.SZ) 实时年化
#   3. 年化 > 阈值时,把闲置资金按逆回购最小单位下单(方向=卖出)
#
# 规则备忘(以实际券商为准):
#   - 逆回购方向是"卖出"(把钱借出去),amount 必须为负数
#   - 沪市 GC001:1000张起(=10万元),1000张整数倍递增
#   - 深市 R-001:10张起(=1000元),10张整数倍递增
#   - 逆回购年化在月末/季末/节前1~2天规律性冲高(平日约1.2%~1.5%)
# ============================================================

def initialize(context):
    # ---------- 策略参数(按需修改) ----------
    g.gc_sh = '204001.SS'        # 沪市 GC001(1天期),10万元起投
    g.gc_sz = '131810.SZ'        # 深市 R-001(1天期),1000元起投
    g.yield_threshold = 1.8      # 年化阈值(%):高于它才出手(平日约1.2~1.5)
    g.reserve_cash = 0.0         # 保留现金(不参与出借的金额)
    g.month_end_day = 24         # 每月24日(含)之后视为月末窗口
    g.long_gap_days = 3          # 今天距下一交易日 >= 3个自然日 => 节前窗口
    g.run_time = '14:55'         # 每天执行时间(收盘前;逆回购交易到15:30)
    g.log_tag = '[逆回购扫货]'

    set_universe([g.gc_sh, g.gc_sz])
    # 每天定时执行一次(交易环境有效)
    run_daily(scan_and_lend, time=g.run_time)


# ---------- 工具函数:判断是否高息窗口 ----------
def _in_high_rate_window(context):
    """
    满足任一条件即认为处于高息窗口:
      a) 月末窗口:今天是每月 g.month_end_day 日及之后
      b) 节前窗口:下一交易日距今 >= g.long_gap_days 个自然日(长假前)
    季末是月末的特例(3/6/9/12月),不需要单独判断
    """
    import datetime
    today = datetime.datetime.now()

    # a) 月末窗口
    if today.day >= g.month_end_day:
        return True

    # b) 节前窗口:找下一个交易日
    try:
        nxt = get_trading_day(1)             # 下一个交易日(各券商返回格式略有差异)
        if nxt is None:
            return False
        nxt_dt = None
        if isinstance(nxt, str):
            try:
                nxt_dt = datetime.datetime.strptime(nxt[:10], '%Y-%m-%d')
            except:
                nxt_dt = None
        elif isinstance(nxt, (list, tuple)) and len(nxt) > 0:
            n0 = nxt[0]
            nxt_dt = n0 if hasattr(n0, 'date') else None
        elif hasattr(nxt, 'date'):
            nxt_dt = nxt
        if nxt_dt is None:
            return False
        gap_days = (nxt_dt.date() - today.date()).days
        if gap_days >= g.long_gap_days:
            log.info('%s 节前窗口:距下一交易日 %d 个自然日' % (g.log_tag, gap_days))
            return True
    except Exception as e:
        log.warning('%s 节前判断出错(不影响月末判断): %s' % (g.log_tag, e))
    return False


# ---------- 工具函数:查逆回购实时年化 ----------
def _get_rate(context, security):
    """优先用 get_snapshot 实时快照取最新价(=年化%);失败则退回 get_price"""
    px = None
    try:
        snap = get_snapshot(security)
        if snap:
            if isinstance(snap, dict):
                for k in ('last_px', 'last', 'price', 'close'):
                    v = snap.get(k)
                    if v:
                        px = float(v)
                        break
            elif isinstance(snap, (list, tuple)) and len(snap) > 0:
                s0 = snap[0]
                for k in ('last_px', 'last', 'price', 'close'):
                    v = s0.get(k) if isinstance(s0, dict) else None
                    if v:
                        px = float(v)
                        break
    except Exception as e:
        log.warning('%s get_snapshot(%s) 失败: %s' % (g.log_tag, security, e))
    if px is None:
        try:
            df = get_price(security, count=1, fields=['close'])
            if df is not None and len(df) > 0:
                px = float(df['close'].iloc[-1])
        except Exception as e:
            log.warning('%s get_price(%s) 失败: %s' % (g.log_tag, security, e))
    return px


# ---------- 主逻辑:每天定时执行 ----------
def scan_and_lend(context):
    import datetime
    try:
        # ---- 第 1 步:窗口判断,平日直接跳过(不浪费成交与资金占用) ----
        if not _in_high_rate_window(context):
            log.info('%s 非高息窗口,今天不出手' % g.log_tag)
            return

        # ---- 第 2 步:查两个市场 1 天期逆回购的实时年化 ----
        rate_sh = _get_rate(context, g.gc_sh)
        rate_sz = _get_rate(context, g.gc_sz)
        log.info('%s GC001=%s%%  R-001=%s%%' % (g.log_tag, rate_sh, rate_sz))

        # ---- 第 3 步:按可用资金确定"买得起"的品种 ----
        cash = context.portfolio.cash - g.reserve_cash
        if cash < 1000:
            log.info('%s 闲置资金不足1000元,跳过' % g.log_tag)
            return

        candidates = []          # (品种代码, 年化, 张数)
        # 深市 R-001:10张(1000元)起,10张整数倍
        if rate_sz is not None:
            vol_sz = int(cash // 100 // 10) * 10
            if vol_sz >= 10:
                candidates.append((g.gc_sz, float(rate_sz), vol_sz))
        # 沪市 GC001:1000张(10万元)起,1000张整数倍
        if rate_sh is not None:
            vol_sh = int(cash // 100 // 1000) * 1000
            if vol_sh >= 1000:
                candidates.append((g.gc_sh, float(rate_sh), vol_sh))

        if not candidates:
            log.info('%s 资金量无法满足任何品种最小单位' % g.log_tag)
            return

        # 谁年化高出谁(资金够两个市场时自动挑利率高的)
        best = max(candidates, key=lambda c: c[1])
        code, rate, vol = best

        # ---- 第 4 步:年化高于阈值才下单(方向=卖出,amount 为负) ----
        if rate < g.yield_threshold:
            log.info('%s 年化 %.3f%% 低于阈值 %.1f%%,不出手' % (
                g.log_tag, rate, g.yield_threshold))
            return

        # 限价 = 年化利率,保留3位小数(逆回购价格最小变动0.005)
        px = round(rate, 3)
        ret = order(code, -vol, limit_price=px)
        log.info('%s 下单:卖出 %s %d 张 @ 年化 %.3f%%,预计占用资金约 %.0f 元,委托返回=%s'
                 % (g.log_tag, code, vol, px, vol * 100, ret))

    except Exception as e:
        log.error('%s 出错: %s' % (g.log_tag, e))
