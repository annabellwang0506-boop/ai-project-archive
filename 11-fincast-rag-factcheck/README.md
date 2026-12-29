# FinCast / FinVerify Global · 财报新闻 RAG 生成与事实核验

**一句话定位**：北大汇丰技术实验一——财报新闻的 RAG 自动生成 + 归因受限核验（Fact Cards），完成真实 EDGAR 年报抽取、A/B 对照统计与论文定稿，并转化为英文产品 FinVerify Global（工作台 + 核查 API）。

## 背景与产物（22 个文件，节选）
| 文件 | 内容 |
|---|---|
| `exp1_fincast.zip` | 原型管线（爬虫、事实卡 Schema、抽取、RAG 生成、核验） |
| `finverify-demo.html` | 英文产品 Demo 工作台 |
| `ecosystem.config.js`、`nginx-finverify.conf`、`README_DEPLOY.md` | 部署三件套 |
| `manuscript.md` / `manuscript_A4.pdf` / `manuscript_US.pdf` | 论文投稿稿 |
| `PROTOCOL.md`、`coding_manual.md`、`KAPPA.json`、`FINAL_RATES.json` | 实验协议与评分者信度数据 |
| `300750_B.json` 等 | 宁德时代/比亚迪实测样例 |

## 运行
解压 exp1_fincast 后按 README_DEPLOY 部署（PM2 + Nginx）。

## 原项目
本项目完整代码存档

## 状态
✅ 管线/论文/产品 Demo 齐全。待补：2 个 `.doc` 云文档未导出（论文 PDF 已替代）。
