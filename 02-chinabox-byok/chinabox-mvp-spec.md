# Chinabox MVP — 开发用产品规格（Spec v1.0）

> **一句话**：Paste English. Post Chinese. — 纯前端 BYOK AI 工具，把英文素材转成小红书/抖音/公众号原生中文内容。
> **本文档用途**：直接交给 AI 编程工具（Cursor/Claude Code/v0）或人类开发者开工。所有 prompt 资产来自 Prompt Vault v2（`rednote-prompt-vault-30.md` + `rednote-prompt-vault-300.md`），文档中简称 PV30 / PV300。
> **硬约束**：无自建后端、无数据库、无账号系统、服务器成本 ¥0。所有 AI 调用发生在用户浏览器，用户自备 API Key。

---

## 1. 技术架构

### 1.1 技术栈
| 层 | 选型 | 理由 |
|---|---|---|
| 框架 | Vite + React 18 + TypeScript | 生态成熟，AI 编程工具生成质量高 |
| 样式 | Tailwind CSS + shadcn/ui | 快速、一致、暗色模式免费 |
| 状态 | zustand | 轻量，无 boilerplate |
| 托管 | Cloudflare Pages（`chinabox.app`） | 永久免费，全球 CDN |
| 付款 | LemonSqueezy（Overlay checkout + License API） | 记录商户（MoR），代处理全球税务，无月费 |
| 邮箱收集 | Formspree 免费档（50/月）或 Cloudflare Workers + KV | 免注册表的邮箱收集，用于免费额度计数 |
| 分析 | Cloudflare Web Analytics + Plausible free tier | 无 cookie，隐私友好 |

### 1.2 目录结构
```
chinabox/
├── src/
│   ├── App.tsx
│   ├── lib/
│   │   ├── llm.ts              # 统一模型调用层（多供应商适配）
│   │   ├── providers/
│   │   │   ├── openai.ts       # fetch 直连 api.openai.com（浏览器 CORS 已开放）
│   │   │   ├── anthropic.ts    # 需要 header anthropic-dangerous-direct-browser-access: true
│   │   │   ├── gemini.ts
│   │   │   └── openrouter.ts   # 推荐新用户默认：一个 key 通吃所有模型
│   │   ├── prompts/
│   │   │   ├── system.ts       # 见 §3 system prompt 组装
│   │   │   ├── industry/       # 10 个行业包 → industryPack.ts (id, label, rules, hooks, vocab, tags)
│   │   │   │   ├── beauty.ts · fashion.ts · food.ts · supplements.ts · home.ts
│   │   │   │   ├── baby.ts · pets.ts · outdoors.ts · digital.ts · b2b.ts
│   │   │   └── frameworks/     # 60 个框架 → 每个导出 { id, gate: 'feed'|'search', taskTemplate }
│   │   ├── compliance/
│   │   │   ├── bannedWords.ts  # 极限词静态词表（见 §3.4）
│   │   │   └── scanner.ts      # 本地正则扫描 + LLM 复核双通道
│   │   ├── paywall.ts          # 见 §4
│   │   └── storage.ts          # localStorage 封装（key 加密、额度计数）
│   ├── pages/
│   │   ├── Home.tsx            # 主工作台（单页应用核心）
│   │   ├── Pricing.tsx
│   │   └── Guide.tsx           # "How to get an API key" 图文教程（工单消音器）
│   └── components/
│       ├── KeyDialog.tsx       # BYOK 设置
│       ├── OutputPanel.tsx     # 双栏输出：中文 + 英文解释
│       └── ComplianceBadge.tsx # 合规扫描结果
└── public/
```

### 1.3 浏览器直连各家 API 的已知坑（开发必读）
- **Anthropic**：浏览器直连必须加 header `anthropic-dangerous-direct-browser-access: true`，否则 CORS 拒绝。
- **OpenAI / Gemini / OpenRouter**：浏览器 fetch 直连即可。
- **Key 安全声明**（写进 UI 和落地页）：Key 仅存浏览器 localStorage，仅用于直连模型供应商，无任何中间服务器。**不要**做“帮用户保管 key”的功能——那会引入后端，违反架构约束。
- 超时与重试：统一 60s 超时，429/5xx 自动重试 1 次，流式输出（SSE）优先，体验好且可中途取消。

---

## 2. 页面结构（单页应用）

### 2.1 主工作台 Home（核心，一切围绕它）
```
┌─────────────────────────────────────────────────────────┐
│ Header: logo | [行业包选择▾] | [Key 状态●] | [Pricing]   │
├─────────────────────────────────────────────────────────┤
│ Step 1  粘贴英文素材 (textarea, ≤8000 chars, 计数器)      │
│         [Try a sample ▾] — 3 个内置示例（美妆/食品/B2B）  │
├─────────────────────────────────────────────────────────┤
│ Step 2  选择任务（卡片式单选，gate 标注）                  │
│  [种草笔记 #1] [干货笔记 #3] [对比测评 #9] [搜索SEO #12]   │
│  [品牌故事 #2] [清单体 #6]   （MVP 上线 6 个，其余进 Pro） │
├─────────────────────────────────────────────────────────┤
│ Step 3  [行业包已选: 美妆护肤 ✓ 规则已加载] [Generate ▶]  │
├─────────────────────────────────────────────────────────┤
│ Output（生成后展开）                                      │
│ ┌──────────────────┬──────────────────┐                  │
│ │ 中文笔记          │ English Notes    │                  │
│ │ (标题+正文+tags)  │ (逐行解释)        │                  │
│ └──────────────────┴──────────────────┘                  │
│ [Copy 中文] [Copy 全部] [合规扫描] [Regenerate]           │
│ 合规扫描结果条: ✅ 通过 / ⚠ 2 处风险（点击展开对照改写）    │
└─────────────────────────────────────────────────────────┘
```

交互细节：
- 无 Key 时点 Generate → 弹 KeyDialog（含 "Get an OpenRouter key in 2 min" 链接跳 Guide 页）；
- 免费额度用尽 → 付费墙弹层（见 §4.3）；
- 流式输出：中文栏逐字出现，完成后英文解释栏一次性渲染；
- Regenerate 不重复扣额度（同素材同框架 24h 内重试免费）。

### 2.2 Guide 页（"How to get an API key"）
- 三个供应商的分步图文（OpenRouter 优先推荐：注册即送少量免费额度，上手成本最低）；
- 明确费用说明：“AI 调用费由你的 key 直接支付给供应商，Chinabox 不经手。写一篇笔记的成本通常 < $0.02。”
- 此页同时是 SEO 承载页（"how to use openrouter"、"xiaohongshu ai tool"）。

### 2.3 Pricing 页
三档（与 Playbook 产品线打通，见 §4.1）。页尾放 "Want the full PDF system? → The RedNote Playbook" 交叉链接。

---

## 3. System Prompt 整合（核心资产 → 代码）

### 3.1 组装公式
每次生成的最终 system prompt = **基座 persona + 行业包注入 + 框架任务模板 + 输出格式契约**。四段式，代码里分四个常量拼接：

```ts
const systemPrompt = [BASE_PERSONA, industryPack.system, framework.task, OUTPUT_CONTRACT].join('\n\n');
```

### 3.2 BASE_PERSONA（所有请求共享）
```
You are a senior Xiaohongshu (RedNote) content strategist and native Chinese
copywriter who has grown foreign brand accounts on the platform since 2020.
You write Chinese that reads native, not translated. You know China's
Advertising Law enforcement on the platform, its two traffic gates (feed vs.
search), and its compliance scanning systems. You never use banned
superlatives (最好/第一/顶级/绝对/100%), never make medical or efficacy claims
on non-certified products, and never suggest off-platform diversion
(WeChat/external links) — those end accounts.

Every output has two parts:
PART A — the Chinese deliverable, ready to paste into the platform.
PART B — "English Notes": a line-by-line explanation of your choices
(word-level), so the user learns and can edit. Keep Part B practical,
not academic.
```

### 3.3 行业包注入（来源：PV300 第 3 部分，逐包转录为代码对象）
每个行业包导出：
```ts
// 例：industry/beauty.ts
export const beauty: IndustryPack = {
  id: 'beauty',
  label: 'Beauty & Skincare 美妆护肤',
  system: `CONSUMER MINDSET: 成分党 check ingredient lists before price...
HIGH-CONVERT HOOKS: 油皮亲测 / 干皮救星 / 平价替代...
BANNED / LIMIT-FLOW RISKS: 美白 needs 特证 → use 提亮; 修复屏障/抗炎 banned;
  7天见效 claims limit reach...
VOCABULARY: 成分党, 肤感, 推开不油腻, 搓泥, 回购, 空瓶, 早C晚A...
DEFAULT TAGS: #护肤 #【品类】推荐 #成分党 #【肤质】 #好物分享`,
  examples: [ /* 1 个 few-shot：英文素材 → 优秀中文输出（从 PV 行业包示例改写）*/ ]
};
```
MVP 上线 3 包（beauty / food / b2b），其余 7 包付费解锁。**⚠ 保健品包（supplements）单独加严**：system 追加“每次输出必须自检是否含疾病宣称，并在 Part B 末尾输出合规自检清单”。

### 3.4 框架任务模板（来源：PV30/PV300 对应 prompt）
MVP 上线 6 个框架，`framework.task` 就是 PV 中该 prompt 的正文（去掉用户变量说明，保留结构要求）。例：#1 种草笔记生成器的 task 段：
```
TASK — Product seeding note (种草笔记):
Take the user's product info and write a RedNote note in Chinese, in the
authentic 种草 style:
- First line is a scroll-stopping hook (pain point or 发现宝藏 style), ≤ 15 chars
- 300–400 Chinese characters total, 3–5 emojis, line breaks between short paragraphs
- One small honest drawback (builds trust)
- End with a question inviting comments
- Exactly 5 topic tags: 2 broad + 3 niche for this category
- Title ≤ 20 chars, includes the core keyword
```
每个框架还标注 `gate: 'feed' | 'search'`，UI 上以徽章显示（教育用户 feed/search 策略，呼应 Playbook 第 3 章）。

### 3.5 OUTPUT_CONTRACT（统一输出格式，便于解析渲染）
```
Format your answer EXACTLY as:
[TITLE] 一行中文标题 [/TITLE]
[BODY] 中文正文 [/BODY]
[TAGS] tag1, tag2, tag3, tag4, tag5 [/TAGS]
[NOTES] English line-by-line explanation [/NOTES]
[COMPLIANCE-SELF-CHECK] one line: pass / flags [/COMPLIANCE-SELF-CHECK]
```
前端用正则/分隔符解析后分区渲染。解析失败时降级为原文渲染（容错）。

### 3.6 合规扫描（双通道）
1. **本地静态扫描**（instant，免费）：`bannedWords.ts` 存极限词 + 各类目功效词表（从 PV300 行业包 "BANNED" 段整理），正则匹配输出位置的字符高亮 + 建议改写对照表（每个词配 compliant alternative，数据来自 PV 行业包）。这是**本地逻辑，不调 API，不耗额度**——也是演示时的"aha"功能。
2. **LLM 复核**（用户点"深度合规检查"按钮时触发，计入额度）：用 #22/#25 框架生成完整合规审查报告。

---

## 4. 付费墙逻辑

### 4.1 档位（与 Playbook 产品线打通）
| 档位 | 内容 | 价格 |
|---|---|---|
| Free | 每月 3 次生成 + 3 个基础行业包 + 本地合规扫描 | $0（邮箱收集） |
| Pro | 无限生成 + 10 行业包 + 全 60 框架 + 深度合规复核 + 终身更新 | $29 一次性（PH 发布周 $19.9） |
| Bundle（交叉销售） | Pro + RedNote Playbook PDF | $49 |

### 4.2 免费额度计数（无后端方案）
- 计数器存 localStorage：`{ month: '2026-12', used: 2, lastGen: timestamp }`，每月 1 日自动重置；
- **首次使用时**请用户填邮箱（Formspree 提交，存表单不存库）→ 换取“永久 5 次/月”（提升留资动力）；
- **诚实声明**：本地计数可被清缓存绕过。接受这个损耗——免费额度成本由用户自己的 key 承担（我们不付 API 费），绕过者我们也零成本，不设防是理性选择；
- 防滥用兜底：如果未来滥用影响转化数据，再引入 Cloudflare Worker + Turnstile 轻验证（预留方案，MVP 不做）。

### 4.3 付费解锁流程（LemonSqueezy Overlay）
```
额度用尽 → 弹层 PaywallModal
  "You've used all 3 free generations this month."
  [Unlock Pro — $29 one-time]  [Wait for reset (Dec 1)]
     ↓ 点击
  LemonSqueezy overlay checkout（邮箱 + 支付，MoR 处理税务）
     ↓ webhook? 不需要——用 License API 轮询
  支付成功 → 前端用订单邮箱调 LS License API 激活 → licenseKey 存 localStorage
  → paywall 解除
```
- 激活校验：启动时调 `POST /v1/licenses/validate`（LS License API，免费调用）验证 license key 有效性，无效则回到 Free 状态；
- 用户换设备：Pricing 页放 "Restore purchase" 入口（输入购买邮箱重新发 license）；
- **退款政策**：7 天无理由（LemonSqueezy MoR 自动处理，我们不碰退款工单——零维护约束）。

### 4.4 Playbook 交叉销售（现有资产的复用）
- Pro 买家收到收据邮件（LemonSqueezy 自动）后，成功页展示 "Add the Playbook PDF for $19 (Pro owners only)" 一次性加购；
- PDF 买家（Gumroad 渠道）收据里带 Chinabox Pro 的 30% 折扣码（LS 折扣码预先创建）。

---

## 5. PH 发布物料对照表

| PH 要求 | 对应物料 |
|---|---|
| Tagline <60 chars | "Paste English. Post native Chinese. BYOK — no server, no account." |
| 240×240 icon | 红 #B0362E 底 + 白字 "中"（可后做） |
| Gallery 3–5 张 | 复用 slide-1/3/4/5/8 五张预览图（已交付），加一张 UI 截图 |
| Demo 视频 30–90s | 屏录：粘贴英文→选行业→生成→合规扫描揪出极限词（这个瞬间是主角） |
| Maker comment | 预写好：创始人故事 = "I watched agencies charge $10k for what is mostly prompt engineering + compliance knowledge, so I built the tool" |
| Coming Soon 页 | 上线前 ≥2 周挂出，Playbook 引流内容全部改指向它 |

---

## 6. 开发里程碑（AI 编程工具可执行）

| 周 | 交付 | 验收标准 |
|---|---|---|
| W1 | 项目脚手架 + llm.ts 四供应商适配 + KeyDialog + Guide 页 | 用真实 key 在浏览器内成功流式生成任意文本 |
| W2 | 工作台 UI + 6 框架 + 3 行业包 + 输出解析渲染 | 端到端：粘贴英文→生成→复制，输出符合 OUTPUT_CONTRACT |
| W3 | 本地合规扫描 + 深度复核 + Formspree 留资 + 免费计数 | 清空 localStorage 后额度正确重置；扫描器命中测试词表全部条目 |
| W4 | LemonSqueezy checkout + License 激活 + Paywall 弹层 | 沙箱测试卡完成真实激活/恢复流程 |
| W5 | Playbook 交叉销售 + Coming Soon 页 + 埋点 | CF Pages 部署，分析面板有数据 |
| W6 | 打磨 + demo 视频录制 + PH 物料提交 | PH "Coming Soon" 上线，预约 ≥50 人 |

**明确不做（防 scope creep）**：账号系统、云同步、团队协作、移动 App、中文界面（目标用户是英文用户）、内容历史存储（输出即走，强化隐私卖点 + 零维护）。

---

## 7. 风险与预案
| 风险 | 预案 |
|---|---|
| 某供应商浏览器直连政策变化 | llm.ts 适配层隔离，切 OpenRouter 单供应商兜底（一个 key 通吃） |
| LS License API 故障 | 宽限期逻辑：validate 失败时信任本地 license 7 天 |
| PH 上无人问津 | 最低保底：Coming Soon 邮箱列表是资产，产品转 Gumroad 渠道与 Playbook 捆绑卖 |
| 竞品抄袭 | 护城河在行业包的合规知识与迭代速度，不在代码；保持每季度更新词表和平台规则 |
