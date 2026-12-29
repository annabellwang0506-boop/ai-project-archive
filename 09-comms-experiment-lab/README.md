# 计算传播学实验实验室 · 三项目合并（#45 + #46 + #44）

**一句话定位**：把「计算传播学」从知识点变成可运行实验与产品原型的三个子项目合并库——教学实验代码、推荐系统审计产品站、AI 搜索时代产品原型。

## 背景（三个子项目合并）
- **#45 计算传播学实验设计**：`experiment.py` / `experiment_sparse.py` / `教学实验.py` 三套实验代码 + 复现结果（results*.csv）+ 四张结果图 + 手把手运行指南——知识点落成可跑代码。
- **#46 推荐系统创业产品思路**：`reco-audit/`、`reco-audit-v2/`、`reco-audit-site/` 三版推荐算法审计工具站 + `site-worker.js`。
- **#44 推荐系统与 NLP 产品变现**：`readback-preflight.html`（AI 搜索/Cookie 消亡时代的产品预检原型）。

## 产物清单（15 文件）
`experiment.py`、`experiment_sparse.py`、`教学实验.py`、`results.csv`、`results_sparse.csv`、`fig1..3*.png`、`手把手运行指南.md`、`reco-audit*/index.html`×3、`site-worker.js`、`readback-preflight.html`

## 如何运行
实验：`python3 experiment.py`（依赖见运行指南）；审计站与预检页浏览器直开。

## 原项目
 · [#46 / #44 见总表 LINK.md]

## 状态
✅ 三源合并完成。待补：#46 的 wrangler.jsonc 云端配置未导出（site-worker.js 已在，可手写补）。
