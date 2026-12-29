# 核衡 FinVerify · 海外市场 Go-to-Market 备忘录

**日期**：2026-12-05 ｜ **依据**：SEC EDGAR 管线已验证（16 家美股 8-K 全通）、CN/US 双语料、论文跨市场论证

## 1. 市场定位

不与 AlphaSense 等研究平台正面竞争（其 $700M ARR、$4B+ 估值是 8 年积累的结果），而是做其生态与所有 LLM 内容管线的**可信性层**：claim-level verification API。

- 客户画像：
  - 金融内容平台/通讯（AI 生成 earnings brief 的媒体）
  - IR/上市公司内容团队（发布前自查）
  - 企业 AI 平台团队（RAG 应用的事实核查层）
  - LLM 供应商（模型输出的领域校准核查）
- 定价参照：Verification API 按调用计费（B2B 常见 $0.01–0.10/claim 量级）；私有化部署 $50–150k/年起

## 2. 双语料优势

CN 半年报 + US 8-K 同一管线的跨市场验证，是海外客户眼中最强差异化：
- 证明 verifier 的 trap classes（语境符号、量级、汇报精度）是领域规律而非 locale artifact
- 天然服务跨国金融机构（需同时覆盖 ADR 发行人与中概股）

## 3. 合规即卖点（2026 关键窗口）

- **EU AI Act Article 50**（2026-08-02 已生效，2026-12-02 为机器可读标注合规节点）：AI 生成内容需可追溯——溯源标签设计与法规要求天然对齐，"audit trail" 从卖点变为合规刚需
- SEC/SEC-adjacent 合规场景（金融内容的准确性后果）比通用 hallucination 检测更可卖
- 建议跟进：digital-strategy.ec.europa.eu 的 Code of Practice on Transparency of AI-generated Content

## 4. 三阶段路线

| 阶段 | 时间 | 动作 | 里程碑 |
|---|---|---|---|
| 0 | 0–2 月 | 公司注册（建议 Delaware C-Corp 或新加坡，视融资地）；EDGAR pipeline 产品化为 daily-updating API；README/API docs 英文化 | 公开 API sandbox + 10 家设计伙伴 |
| 1 | 2–6 月 | 种子轮：锚定"中文金融垂直 + 跨市场证据链"；参加 Money20/20、Web Summit、SXSW 的 AI+Finance 赛道 | $1.5–3M 种子（参照 Probably 2026-06 $9M 先例） |
| 2 | 6–18 月 | 双产品线：CN 核衡（国内）+ FinVerify Global（海外）；补 8-K 之外的 10-K/10-Q/20-F 覆盖 | ARR $1M / 30–50 付费客户 |

## 5. 风险

1. **巨头吞并风险**：OpenAI/Anthropic 自建核查层 → 防御 = 垂直评测集 + 勾稽审计 know-how + 多市场覆盖速度
2. **数据权益**：EDGAR 是 USG 公共领域（无权益问题，与国内交易所数据不同）——海外市场合规负担显著更轻，这是选美股做国际版首发的根本原因
3. **Dow Jones/Bloomberg 自研**：速度是其短板，垂直深度是切入点
4. **监管变化**：AI Act 细则仍在滚动，法务预算需预留

## 6. 与国内版本的协同

- 国内「核衡」继续服务本土媒体/券商（监管场景），海外「FinVerify」服务 API-first 客户
- 同一核心引擎、两套合规外壳（国内：信披合规；海外：EU AI Act / SEC）
- 交叉引用论文（CN + US 实验）作为品牌公信力资产

## 7. 立即可执行

- [ ] 英文化 README/API docs（已有英文论文母本）
- [ ] EDGAR daily-crawler 产品化（已在实验中跑通，cron 即可）
- [ ] 定价页 A/B：per-claim vs per-seat
- [ ] 申请 domain finverify.io / finverify.ai
