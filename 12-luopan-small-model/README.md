# 传播罗盘 · Luopan（传播学 × 小模型）

**一句话定位**：把传播学理论（议程设置、使用与满足、创新扩散）转成可交互评估量表的轻量网页应用，接入真实 LLM（DeepSeek），采用「免费版 / BYOK / 演示」三层结构。

## 背景
源自「传播学背景如何结合小模型创业」的咨询项目：从方向梳理 → 产品方案（定位、目标用户、MVP 路线、风险对策）→ 可交互 DEMO → 真实模型接入与免费付费分层，全链路完成并线上部署验证。

## 产物清单
- `传播罗盘-产品DEMO.html` — 初版可交互 DEMO
- `传播罗盘-v0.2-真模型版.html` — 接入真实 DeepSeek 模型
- `传播罗盘-v0.3-免费付费版.html` — 免费/BYOK/演示三层结构版
- `传播罗盘-v0.4-含免费改写.html` — 含免费改写功能最终版
- `chuanbo-luopan/index.html`、`luopan-site/index.html` — 站点版
- `site-worker.js`、`wrangler.jsonc`、`migrations/0001_init.sql` — Cloudflare Workers 部署件与数据库迁移

## 如何运行
单文件版直接用浏览器打开任一 HTML。站点版：`wrangler dev`（需 Cloudflare 账号）；SQL 用于初始化 D1 数据库。

## 原项目
本项目完整代码存档

## 状态
✅ 可展示可运行。待补：线上实例 URL 已失效（沙箱回收），需重新 `wrangler deploy`。
