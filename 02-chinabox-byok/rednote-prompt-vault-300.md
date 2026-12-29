# The RedNote Prompt Vault — 300+ 完整体系（v2）
> 结构：**30 核心框架 × 10 行业包 = 300 个可组合 prompt**，另加 **30 个进阶框架**（合计 330+）。
> 使用方式：任选 1 个框架（A–E 类，见 v1 文档）+ 插入对应行业包（本文第 3 部分）→ 得到该行业的定制版 prompt。
> 本文档新增：F–K 六大类 30 个进阶框架（全文可复制）+ 10 个行业包（全文）。

---

# 第 1 部分：矩阵逻辑（产品说明页用）

```
你的产品是什么行业？→ 选行业包（美妆/服饰/食品/保健/家居/母婴/宠物/户外/数码/服务）
你要做什么任务？      → 选框架（写笔记/起标题/回评论/查合规/做直播/投广告/做复盘…）
两者相乘 → 精准适配你行业的、带合规规则的、可复制即用的 prompt
```

为什么这是 300 个而不是 30 个换皮：每个行业包不是形容词替换，而是携带该类目的**专属敏感词、爆款钩子、消费者决策逻辑、平台审核重点**——#25 敏感类目审查对保健品和对面霜给出的结果完全不同。

---

# 第 2 部分：30 个进阶框架（F–K 类，全文可复制）

## F 类：视觉与图文（6 个）

### #31 封面图文案生成器
```
You are a RedNote cover designer. My note content is below — write the TEXT that goes ON the cover image (Chinese users decide from the cover first).

NOTE CONTENT: 【paste】

Deliver 3 cover options, each with:
- Main text: ≤ 10 Chinese characters, big-bold-title energy
- Sub text: ≤ 15 characters
- Layout hint in English (top-heavy / centered / split)
- Why it works (English, 1 line)
Rules: no superlatives (ad law), must be readable at thumbnail size, include the core keyword in option 1.
```

### #32 图片内嵌文字清单
```
RedNote notes are image-first. Generate the text elements for my 4-image note.

CONTENT: 【paste note topic + key points】
IMAGE STYLE AVAILABLE: 【photos I have / can shoot】

For each of the 4 images give: on-image text (≤ 12 Chinese characters), what the photo should show (English shot list), and the one idea each image must carry alone.
Sequence rule: image 1 = hook, images 2-3 = value, image 4 = summary + CTA. Output as a table + English translation.
```

### #33 场景图拍摄脚本
```
Plan a 6-photo set for my RedNote note that LOOKS native, not like ads (Chinese users swipe past polished ad photos).

PRODUCT: 【paste】
SETTING I HAVE ACCESS TO: 【home / office / cafe / outdoors…】

Deliver: shot list in English (angle, styling, prop), the caption text for each (Chinese, ≤ 10 chars), and 3 "看起来真实" tricks RedNote creators use (e.g. natural light, half-used product, hand in frame). End with the one shot that must NOT look staged.
```

### #34 图文转视频脚本（分镜）
```
Convert my RedNote image-note into a 20-30 second video script.

NOTE CONTENT: 【paste】

Output a storyboard table: 分镜 # | seconds | 画面 (English shot description) | 口播 (Chinese, spoken-style, ≤ 15 chars per line) | on-screen text (Chinese).
Rules: hook in the first 2 seconds, one idea per shot, end with a comment-bait question. Total spoken lines ≤ 90 characters (RedNote voiceover pace).
```

### #35 卖点标注文案
```
My product photo needs annotation labels (like RedNote product-review images have).

PRODUCT PHOTO SHOWS: 【describe】
TOP 3 SELLING POINTS: 【paste English】

Write for each point: the label text (Chinese, ≤ 8 characters), the supporting micro-copy (≤ 15 characters), and where to place it (English: arrow/circle/corner).
Rule: labels state facts only, no claims — save persuasion for the caption (compliance).
```

### #36 一鱼多吃：多格式改写
```
Turn ONE piece of my content into a full week of RedNote formats.

SOURCE CONTENT: 【paste one blog post / product page / email】

Generate: (1) image-note version, (2) 20s video voiceover script, (3) 3 search-optimized tips notes, (4) 1 poll/interaction note, (5) 1 founder-perspective note.
Each with Chinese title + English brief. Note which format to post first and why (sequence: value → interaction → soft-sell).
```

## G 类：直播与短视频口播（6 个）

### #37 直播开场话术
```
Write my RedNote livestream opening script.

MY PRODUCT + TONIGHT'S THEME: 【paste】
AUDIENCE EXPECTED: 【new / returning / mixed】

Chinese output, 60-90 seconds spoken (~200-250 characters):
- First 10 seconds: greet + tease tonight's value (never start with "welcome everyone" filler)
- Introduce myself as the foreign founder IF that's my persona (【yes/no】)
- One interactive hook in the first 30 seconds (comment prompt)
- Preview the offer without naming the price yet
Also give 3 alternate opening lines to A/B. English translation below.
```

### #38 直播产品讲解脚本
```
Write the 3-minute segment script for presenting my product in a RedNote livestream.

PRODUCT: 【paste details, price, promotion tonight】

Structure (Chinese, spoken style):
1. 场景引入 (30s): the problem my target user had this week
2. 产品登场 (60s): show-and-tell beats, what to hold/show to camera
3. 信任时刻 (45s): one honest limitation + who should NOT buy (this skyrockets trust)
4. 价格与赠品 (30s): value stack, honest urgency only
5. 互动指令 (15s): comment keyword to type
Mark each beat with [SHOW: what to do on camera] cues in English.
```

### #39 直播救场话术包
```
My RedNote livestream hit one of these awkward moments — give me graceful exits in Chinese.

SITUATIONS: 【pick: low viewer count / hostile comment / technical issue / dead silence / someone asks a question I can't answer / price challenge "太贵了"】

For each: 2 spoken responses (Chinese, natural not scripted-sounding, ≤ 30 characters each) + what body language to pair (English note). Then 5 filler phrases that add value while buying time (e.g. re-explaining a use case) — Chinese with English translation.
```

### #40 短视频口播稿（15s/30s/60s）
```
Write the SAME message as three RedNote video lengths.

MESSAGE: 【paste product/point】
PERSONA ON CAMERA: 【founder / UGC-style / no-face voiceover】

15s: one hook + one point + one CTA (Chinese ≤ 40 characters spoken)
30s: hook + problem + point + proof + CTA (≤ 80 characters)
60s: full mini-story (≤ 160 characters)
Mark spoken pauses and where on-screen text carries the message instead. All Chinese spoken-style (short sentences, no written-language grammar) + English translation.
```

### #41 视频钩子 A/B 池
```
Generate 10 opening hooks for my RedNote video, split by trigger type.

VIDEO TOPIC: 【paste】

3 curiosity, 3 pain-point, 2 contrarian ("大家都以为…其实…"), 2 identity-call ("如果你是【人群】").
Each ≤ 12 Chinese characters, honest (must match the video), no banned superlatives.
Output table: hook | trigger | predicted retention risk (low/med/high) | English translation.
```

### #42 直播促销合规逼单
```
Write closing lines for my livestream that create urgency WITHOUT violating Chinese ad rules or platform pressure tactics policy.

OFFER: 【real discount, real deadline, stock situation】

Chinese output: 5 closing lines that use honest urgency (real countdown, real stock, real bonus expiry).
For each, also give the non-compliant "aggressive" version so I can SEE the difference and avoid it (e.g. 最后X件! unless true stock, 虚假原价).
English translation + one-line compliance note per pair.
```

## H 类：付费广告（4 个）

### #43 聚光广告标题文案
```
Write ad copy for RedNote's paid traffic (聚光平台) for my product.

PRODUCT + TARGET AUDIENCE + LANDING: 【note / store page】
DAILY BUDGET LEVEL: 【small test / scaling】

Deliver 5 ad title options (Chinese ≤ 20 characters) + 2 body copy versions (≤ 100 characters each), each pairing title+body.
Rules: paid ads are held to STRICTER compliance than organic — zero superlatives, zero efficacy promises, landing page must match the ad claim (write the matching landing line too).
Output with English back-translation + which pairing to test first.
```

### #44 信息流广告原生感改写
```
My ad looks like an ad. Rewrite it to feel native in the RedNote feed while staying compliant as paid promotion.

AD DRAFT: 【paste】

Rewrite checklist: remove 姐妹们冲! hype, add one specific detail (number/scenario), soften to recommendation tone, keep the disclosure-friendly structure (广告 content must remain identifiable — do NOT help disguise ads as organic; flag if my draft crosses that line).
Output: native version (Chinese ≤ 120 characters) + English translation + compliance flags.
```

### #45 详情页/落地页文案
```
Write my RedNote store product detail page.

PRODUCT: 【paste full details】
MAIN BUYER CONCERNS: 【paste or infer from category pack】

Chinese structure (RedNote detail pages are read top-to-bottom on mobile):
1. 一句话价值 (≤ 15 chars) 2. 3 selling points with proof each (≤ 25 chars) 3. 使用场景 3 则 4. 规格信息块 5. FAQ 3 条 6. 售后承诺 (honest only).
No superlatives; claims must match ad law for my category (apply my industry pack rules). Output Chinese + English translation.
```

### #46 A/B 测试文案矩阵
```
Design a 2-week A/B test plan for my RedNote content.

GOAL: 【saves / comments / store clicks / sales】
CURRENT BASELINE: 【paste any numbers you have】

Deliver: 3 test tracks (title style × cover style × offer framing), each with A and B variants in Chinese, what metric decides the winner, minimum sample (rule of thumb: ~500 impressions per variant before judging), and a one-line note on what NOT to test simultaneously.
Output as a table + English notes.
```

## I 类：数据与复盘（4 个）

### #47 数据复盘分析师
```
Analyze my RedNote account data and tell me what to fix.

PASTE METRICS: 【last 10-30 notes: impressions, reads, likes, saves, comments, follows, store clicks】

Diagnose in this order (each problem has a different fix):
1. 曝光低 → 标题/封面问题 or 限流
2. 点击率低 (reads/impressions) → cover-title mismatch
3. 读完互动低 → content quality/format
4. 互动高转化低 → CTA/store page problem
5. 收藏高但粉丝涨不动 → series/pillar strategy
Output: top 3 problems ranked by revenue impact + the exact fix for each (English, referencing which of my prompt frameworks to re-run).
```

### #48 爆款复制流水线
```
One of my notes performed way above average. Build a repeatable series from it.

THE WINNING NOTE: 【paste it + its stats】

Deliver: (1) the success hypothesis in one line (WHY it worked: hook type / topic / format), (2) 5 follow-up notes in the same series with Chinese titles, (3) how to vary the format so the series doesn't fatigue (image→video→list), (4) when to stop the series (engagement decay signal to watch).
Output in English with Chinese titles.
```

### #49 负面舆情复盘
```
Something went wrong on my RedNote account. Build the response plan.

WHAT HAPPENED: 【bad review went viral / product complaint / misunderstanding / compliance warning】
FACTS: 【paste the true facts】

Deliver: (1) triage in English: is this a one-off or a pattern? (2) the public response draft (Chinese, honest, no excuses — Chinese audiences forgive mistakes, not denial), (3) DM/1-on-1 remediation script, (4) what to change in product/content so it can't recur, (5) what NOT to do: delete-and-pray, buying positive comments, attacking the commenter (each gets named as a ban-risk move).
```

### #50 竞品账号对标分析
```
Analyze this competitor's RedNote account so I can position against it.

COMPETITOR DATA: 【paste their last 10 note titles + engagement + follower count】
MY ACCOUNT: 【paste equivalent】

Deliver: (1) their content pillar mix (percentage estimate), (2) their best-performing format and why, (3) the gap they're NOT covering (my opening), (4) 3 differentiation angles with Chinese title examples, (5) realistic expectation: what share of their engagement a new account can reach in 90 days (be honest).
Output in English.
```

## J 类：店铺与活动运营（5 个）

### #51 店铺 FAQ 自动回复库
```
Build my RedNote store's FAQ auto-reply library.

PRODUCT: 【paste】TOP 10 BUYER QUESTIONS (or I'll infer): 【paste if you have them】

For each question: the customer question in Chinese (as buyers would phrase it, 2 phrasing variants), my answer (Chinese ≤ 60 characters, direct answer first), and English translation.
Cover: shipping time from abroad, customs, returns, authenticity, sizing/spec, payment. Include the 3 questions that MUST be answered in the first line or buyers leave.
```

### #52 大促 SOP 清单生成
```
Build my promotion-day SOP for 【Double 11 / 618 / CNY / brand anniversary】.

MY STORE + OFFER: 【paste】

Deliver as a checklist in English with Chinese copy assets:
- T-14: preview notes (2 Chinese drafts included)
- T-7: KOL seeding reminders
- T-3: livestream announcement
- T-0: opening script + hourly engagement plan
- T+7: review-collection follow-up message (Chinese draft)
Include the platform's key rules that get sellers penalized (fake original prices, 混淆 discounts) as a red-flag list.
```

### #53 新品上市全案生成
```
Generate my full new-product launch plan for RedNote, 3 weeks.

PRODUCT: 【paste】LAUNCH DATE: 【date】

Week 1 种草期: 5 seeding notes (no links, pure value/curiosity) — Chinese titles + briefs
Week 2 集中期: founder note + KOL posts + first review notes — Chinese titles + briefs
Week 3 转化期: offer note + livestream + search notes targeting high-intent keywords — Chinese titles + briefs
Include: what to do if week-1 notes flop (pump brakes, don't push links into a cold audience).
Output in English with all Chinese assets written out.
```

### #54 复购与会员话术（合规版）
```
Design my repeat-purchase messaging for RedNote buyers. NOTE: RedNote restricts pulling buyers off-platform — my strategy stays INSIDE RedNote.

PRODUCT (consumable/refill nature: 【yes/no】):

Deliver: (1) post-purchase thank-you DM (Chinese, ≤ 50 chars, no off-platform mention), (2) usage-tip note idea that keeps buyers engaged with the brand account, (3) refill reminder note concept (honest timing based on typical usage cycle), (4) what gets accounts banned: 引导加微信, off-platform payment, external links — named explicitly so I avoid them.
Chinese + English for all copy.
```

### #55 平台活动报名文案
```
RedNote is running a platform campaign/hashtag event. Write my entry.

CAMPAIGN: 【name/theme/mechanics as announced】
MY PRODUCT: 【paste】

Deliver: (1) whether it fits my account stage (new accounts SHOULD join platform events for traffic — one line why), (2) entry note title + copy (Chinese, follows the campaign format exactly), (3) how to ride the event hashtag with my product angle WITHOUT looking like an ad, (4) 2 backup angles if the first feels forced.
Chinese + English translation.
```

## K 类：长期资产（5 个）

### #56 月度内容日历生成
```
Generate next month's RedNote content calendar for my account.

ACCOUNT POSITION + PRODUCT: 【paste】
MONTH CONTEXT: 【festivals, shopping events, seasonal moments in this month (China calendar)】

Output: a 30-row table — date | pillar (value:lifestyle:product = 4:3:3) | note type | Chinese title (≤ 20 chars) | English brief | best posting hour (CST).
Seasonal rule: hook Chinese festivals 7-10 days BEFORE they peak. Flag the 3 dates that matter most this month.
```

### #57 品牌词库建设
```
Build my brand's Chinese keyword bank for RedNote SEO.

MY PRODUCT/CATEGORY: 【paste】

Deliver 4 tiers, each as a table with Chinese term + English meaning + search-intent type:
1. 品类词 (category: what people search to find products like mine)
2. 场景词 (usage occasions)
3. 人群词 (identity: 敏感肌/打工人/学生党…)
4. 长尾问题词 (怎么选/避坑/推荐)
30+ terms total. Mark the 5 terms a NEW account can realistically rank for (low competition, specific) vs the 5 that need authority first.
```

### #58 用户画像生成
```
Build the Chinese consumer persona for my product.

PRODUCT + PRICE: 【paste】

Deliver 2 personas with: Chinese consumer identity (e.g. 一线城市的25-30岁白领), what they compare before buying, what trust signals they need (成分党? 口碑? 品牌故事?), which RedNote content formats they engage, the objection that kills the sale, and the Chinese phrase that describes their pain point (with English translation) — I will reuse that exact phrase in hooks.
Output in English with Chinese phrases embedded.
```

### #59 品牌 Voice Guide（中文风格指南）
```
Create my brand's Chinese voice guide so every future prompt/post stays consistent.

BRAND: 【personality, values, product category, audience】
TONE DIRECTION: 【pick: 朋友聊天 / 专业研究 / 温暖治愈 / 高级克制】

Deliver: (1) 3 "我们这样说" example sentences (Chinese), (2) 3 "我们永远不这样说" examples, (3) emoji policy (density + which emojis fit), (4) 15 brand vocabulary words (Chinese) to reuse across all content, (5) a reusable system-prompt block (in English) I can paste before ANY future AI request to keep my Chinese copy on-brand. That block is the main deliverable — make it complete.
```

### #60 季度策略 Review
```
Quarterly review of my RedNote presence. Play consultant.

PASTE: 【notes published, follower growth, best/worst notes, sales if any, hours I spent】

Deliver an honest review: (1) what the data says worked (not what I believe worked), (2) the one metric to optimize next quarter (only one), (3) what to STOP doing, (4) whether to add paid traffic now (criteria-based answer, not upsell), (5) the honest question: is the bottleneck content quality, consistency, or product-market fit — and the next action for each case.
Output in English, direct, no sugar-coating.
```

---

# 第 3 部分：10 个行业包（每个包插入任意框架）

> 用法：把行业包的内容粘贴到框架 prompt 末尾，框架即获得该行业的合规规则、钩子库和消费心理。行业包 = 每个行业沉淀的知识，这是 30×10 ≠ 30 的原因。

## 行业包 1：美妆护肤（Beauty & Skincare）

```
INDUSTRY PACK — BEAUTY & SKINCARE (insert into any framework)

PRODUCT CATEGORY: 【skincare / makeup / hair care】
CONSUMER MINDSET: 成分党 (ingredient-literate buyers) check 成分表 before price; they distrust 玄学 claims and love before/after with honest timelines (28天 = skin cycle).

HIGH-CONVERT HOOKS:
- "油皮亲测" / "干皮救星" (skin-type calling)
- " labsTS 分" style: 用成分说话
- "平价替代" (dupes) — strongest format in this category

BANNED / LIMIT-FLOW RISKS (China specific):
- 医美级/修复屏障/抗炎/美白 (美白 needs special certification 特证) — use 提亮/改善暗沉 instead
- 7天见效 claims → platform limits reach
- Before/after photos that overstate → note flagged

VOCABULARY TO USE: 成分党, 肤感, 推开不油腻, 搓泥, 回购, 空瓶, 油皮/干皮/敏感肌, 早C晚A, 以油养肤
5 TAGS: #护肤 #【品类】推荐 #成分党 #肤质【油皮/干皮】#好物分享
```

## 行业包 2：服饰时尚（Fashion）

```
INDUSTRY PACK — FASHION & APPAREL

CONSUMER MINDSET: buys the LOOK not the item; needs styling scenarios (通勤/约会/度假); sizing doubt is the #1 purchase blocker for foreign brands.

HIGH-CONVERT HOOKS:
- "微胖女孩穿什么" (body-type calling)
- "一衣多穿" (versatility)
- "157小个子" (height/fit specificity)

RISKS: 极限词 in fabric claims (最舒适→改 体感柔软); do not use 明星同款 without authorization (侵权+限流); size charts must be honest — 中外尺码差 is a top complaint driver.

VOCABULARY: 版型, 垂感, 磨毛, 直筒/阔腿, 显瘦, 通勤, 甜酷, 多巴胺穿搭, 微胖, 小个子
5 TAGS: #穿搭 #【单品】#显瘦穿搭 #每日穿搭 #穿搭分享
```

## 行业包 3：食品饮料（Food & Beverage）

```
INDUSTRY PACK — FOOD & BEVERAGE (incl. imported snacks)

CONSUMER MINDSET: 配料表干净 is the new trust signal; 口感描述 must be specific (咸甜比/回甘/气泡感); imported food sells on 原产地 story.

HIGH-CONVERT HOOKS:
- "配料表只有X行" (clean label)
- "办公室零食天花板→改 办公室囤货" 
- "德国人/澳洲人从小吃到大" (origin trust)

RISKS: 治病/养生功效 claims on regular food = violation (益生菌/助消化/降火 need care); 婴幼儿 related claims are extra-sensitive; import channel legitimacy (.parallel import 水货 risk).

VOCABULARY: 配料表干净, 0添加, 代餐, 解馋, 回购N次, 出口版, 原装进口, 追剧零食
5 TAGS: #零食推荐 #进口零食 #办公室零食 #【品类】#囤货
```

## 行业包 4：保健品/滋补（Supplements — HIGH RISK）

```
INDUSTRY PACK — SUPPLEMENTS & WELLNESS (⚠ strictest compliance in this vault)

CONSUMER MINDSET: 熬夜党/养生年轻化 demand is real and growing; buyers research ingredients heavily; distrust is the default.

HARD BANS (these kill accounts, not just notes):
- ANY disease claim: 治疗/预防/降三高/改善失眠 — blue-字样 保健食品 claims are regulated to approved function list only
- 搭配 cure narratives; dosing advice beyond label
- Testimonial-driven efficacy ("吃了X我的病好了")

SAFE ANGLES (what works instead):
- 成分科普 (ingredient education, no product claim)
- 生活方式 framing: 熬夜党的自我修养
- 原产地 + 工艺 story (Nordic omega-3 cold extraction etc.)

VOCABULARY: 养生, 内调, 日常保养, 成分党, 蓝帽子 (China's health-food cert — reference honestly), 熬夜党
5 TAGS: #养生 #内调 #成分党 #日常保健 #自律
⚠ Run #25 (sensitive-category review) on EVERY output from this pack. Non-negotiable.
```

## 行业包 5：家居生活（Home & Living）

```
INDUSTRY PACK — HOME & LIVING

CONSUMER MINDSET: buys transformation of SPACE; 收纳/出租屋改造/氛围感 are evergreen searches; price-per-use logic over luxury language.

HIGH-CONVERT HOOKS:
- "租房也要好好生活" (renter-friendly)
- "XX元改造" (budget transformation with real numbers)
- "第一次见这么能装的" → 改 "收纳力惊人"

RISKS: 环保/零甲醛 claims need certification proof (材料检测报告); otherwise use 符合国标 wording; before/after must be same room/angle (平台查摆拍造假).

VOCABULARY: 收纳, 出租屋改造, 氛围感, 入住新家, 拯救手残, 平替, 动线, 全屋
5 TAGS: #家居好物 #收纳 #出租屋改造 #家居分享 #提升幸福感的家居小物
```

## 行业包 6：母婴（Mother & Baby — HIGH RISK）

```
INDUCTION PACK — MOTHER & BABY (⚠ extra care)

CONSUMER MINDSET: moms research exhaustively; 成分安全 > price; they trust other moms' long-term use reports (空瓶/复购) over any ad; dad/family angle underused.

HARD BANS: any 婴幼儿食品 therapeutic claim; 益智/增强免疫 on food; using 宝妈 test anxiety as fear-marketing (平台严打焦虑营销).

SAFE ANGLES: 妈妈自己也要好 (self-care angle converts); development milestones as content (not product claims); safety certifications story told honestly (which certs we have, which we don't).

VOCABULARY: 母婴好物, 新手妈妈, 辅食, 亲测, 空瓶记, 避雷, 待产包
5 TAGS: #母婴好物 #新手妈妈 #育儿好物 #待产包 #宝妈日常
```

## 行业包 7：宠物（Pets）

```
INDUSTRY PACK — PETS

CONSUMER MINDSET: 宠物家人化; 毛孩子 spending is emotional + researched; 猫/狗双受众 split hard — never blend them in one note.

HIGH-CONVERT HOOKS:
- "猫咪根本不理？因为你买错了" 
- "狗子拆家救星" 
- "养宠5年才明白的事" (experience authority)

RISKS: medical claims on pet food (治病/防病 → 改 呵护/支持); imported pet food channel legitimacy questions are common in comments — prepare honest answer in #51 FAQ.

VOCABULARY: 毛孩子, 主子, 铲屎官, 猫粮狗粮测评, 拆家, 遛狗, 猫抓板, 冻干
5 TAGS: #宠物好物 #铲屎官日常 #猫咪用品 #狗狗用品 #养宠必备
```

## 行业包 8：户外/旅行/健身（Outdoors, Travel, Fitness）

```
INDUSTRY PACK — OUTDOORS / TRAVEL / FITNESS

CONSUMER MINDSET: scenario-first buying (滑雪穿什么/徒步新手装备清单); 小白 to 进阶 journey content performs; gear lists get saved heavily (收藏 = ranking fuel).

HIGH-CONVERT HOOKS:
- "徒步新手别买错第一件装备"
- "健身房不去也能练" (home fitness)
- "【目的地】自由行保姆级攻略" (travel saves magnet)

RISKS: 减脂/瘦身 promises on fitness products (改 体态/线条/坚持记录); travel content with 攻略 must be genuinely useful or saves won't come.

VOCABULARY: 装备清单, 小白, 进阶, 保姆级攻略, 徒步, 露营, 氛围感, 出片
5 TAGS: #户外装备 #旅行攻略 #健身日常 #【目的地】攻略 #新手友好
```

## 行业包 9：数码配件（Digital & Accessories）

```
INDUCTION PACK — DIGITAL & TECH ACCESSORIES

CONSUMER MINDSET: 参数党 + 生态党; compare 才买; battery/compatibility doubts dominate comments; 值不值 (value) reviews are the native format.

HIGH-CONVERT HOOKS:
- "百元价位能打的" (value-for-money)
- "iPhone用户别错过" (device calling)
- "用了30天来交作业" (long-term review trust)

RISKS: 兼容所有机型 unless verified (false compat = complaint flood + refund ratio penalty); 认证 (MFi/CE) claims must be real and shown in images.

VOCABULARY: 数码好物, 百元价位, 充电快, 兼容, 做工, 值不值, 交作业, 生产力
5 TAGS: #数码好物 #【设备】配件 #开箱 #测评 #生产力工具
```

## 行业包 10：B2B/专业服务（Services & B2B）

```
INDUSTRY PACK — SERVICES, EDUCATION & B2B (incl. agencies, SaaS, courses)

CONSUMER MINDSET: 决策链长; buyers are 采买者 not users; case studies + 数据 proof beat adjectives; they fear being pitched — give value first, aggressively.

HIGH-CONVERT HOOKS:
- "我们帮【行业】客户做完【项目】后，总结了X条" (case authority)
- "老板们别再花冤枉钱了" (cost truth-telling)
- "免费工具清单" (value-first magnet)

RISKS: guaranteed results (包 taught/保效果) = advertising law violation for services too; education products: no 就业率/收入 promises without proof; note that RedNote B2B buyers read in evening commute hours (post 20-22 CST).

VOCABULARY: 干货, 踩坑, 案例, 效率工具, 打工人, 老板, 降本增效, 保姆级
5 TAGS: #职场干货 #效率工具 #创业者 #【行业】知识 #行业分享
```

---

# 第 4 部分：上架页的数字呈现方式

Listing 上的表述（Gumroad/Etsy 通用）：

```
✓ 330+ prompts total: 60 battle-tested frameworks (write posts, titles, comments,
  compliance checks, livestreams, ads, analytics) × 10 industry packs
  (beauty, fashion, food, supplements, home, baby, pets, outdoors, digital, B2B)
✓ Not generic prompts: every industry pack carries China-specific compliance rules,
  native hooks, and buyer psychology for that category
✓ Works with any AI: ChatGPT, Claude, Gemini — paste your English material, get
  native-level Chinese output with English explanations
```

定价对应调整：单品 $49（数量与密度支撑），Bundle $89。
