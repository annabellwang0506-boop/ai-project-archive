# 媒体情绪 + 扩散速度因子 · 量化策略包

**一句话定位**：把计算传播学概念（媒体情绪、议程设置、SIR 扩散模型）做成 A 股另类数据 alpha 因子的完整研究代码。

## 背景与产物
| 文件 | 内容 |
|---|---|
| `factor_5x5_test.py` | 5×5 双维度检验（含修复 IndexingError 版） |
| `ic_factor_test.py` | IC/ICIR 测试（实测 RankIC -0.041、ICIR -0.43） |
| `strategy_attention_reversal_B.py` | attention（换手率激增）反转策略，BigQuant v6 可运行 |
| `ptrade_repo_sweeper.py` | PTrade 回购扫单脚本 |

数据源：东方财富股吧、雪球（akshare/Tushare）。实证结论：attention 组9最热 -0.29%，H2 假设"悄悄涨"漂移最优。

## 运行
BigQuant v6 / 本地 pandas 环境。

## 原项目
本项目完整代码存档

## 状态
✅ 代码完整。教学研究用途，非投资建议。
