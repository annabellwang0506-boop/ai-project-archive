# Cold-Start Promo Posts — AI Crawler Access & GPTBot Checker

> 使用说明：发布前把 `YOUR-USERNAME` 换成你的 Apify 用户名。三个版本按平台文化写，语气不同但事实一致。都是"零沟通"设计：帖子本身把价格、用途、限制讲清楚，评论区只需简单回复。

---

## Version A — Apify Discord（发布在 actor 展示/自宣频道，如 #actor-showcase）

**I shipped an Actor: AI Crawler Access Checker — see your site the way AI does 🤖🔎**

AI assistants now send their *own* crawlers (GPTBot, ClaudeBot, PerplexityBot, Google-Extended…). If robots.txt blocks them — or an old `noai` meta tag is still in your templates — your site is invisible in AI answers and nothing in Google Search Console will ever tell you.

The Actor audits any site and returns:

- ✅/⛔ per-bot access matrix for 15 AI crawlers (editable list)
- 📄 llms.txt / llms-full.txt detection
- 🏷️ AI opt-out meta tags & X-Robots-Tag headers
- 🚦 an AI Visibility Score (0–100) + prioritized fix list
- 📝 shareable markdown report in the KV store

Pure HTTP — no headless browser, so runs are fast and cheap. Priced at **$0.05 per site audit** (pay-per-event).

🔗 https://apify.com/YOUR-USERNAME/ai-crawler-audit

Feedback welcome — especially: is the scoring weighting sensible? The default bot list is as of Nov 2026 and gets updated as new crawlers ship.

---

## Version B — r/SEO（Reddit 语气：先给认知价值，工具放第二位，声明开发者身份）

**Title: The AI-crawler basics most sites get wrong (robots.txt, llms.txt, noai tags) — I built a free-ish checker, full disclosure below**

Quick context: besides Googlebot, AI systems now run their own crawlers — GPTBot (OpenAI), ClaudeBot (Anthropic), PerplexityBot, Google-Extended (Gemini training), Bytespider, and more. Three things silently decide whether AI answers cite you:

1. **robots.txt groups** — many sites have a leftover `Disallow: /` under a specific bot group (often added in 2023–24 during the "AI panic") and forget it. That bot is still blocked today.
2. **llms.txt** — the emerging standard that gives LLMs a curated map of your site. Almost nobody has it yet, which is exactly why it's cheap to get ahead on.
3. **Opt-out tags** — `noai` / `noimageai` meta tags and X-Robots-Tag headers from the same era. They only need to exist once in your CMS template to opt your whole site out.

Check all three in 5 minutes: open `https://yoursite.com/robots.txt`, look for the bot names above; visit `/llms.txt`; view-source on your homepage and search for "noai".

**Full disclosure:** I got tired of doing this by hand, so I built an Apify Actor that automates it (per-bot matrix, llms.txt check, opt-out tag scan, 0–100 visibility score, markdown report you can hand to a client). It's paid — $0.05 per audit — but here's the manual checklist above so nobody needs to buy anything to Audit their own site: https://apify.com/YOUR-USERNAME/ai-crawler-audit

Happy to answer questions about AI-crawler robots.txt semantics (the old `*` group vs. per-bot groups trips a lot of people up).

---

## Version C — X / Twitter（短版，可带一张 report 截图）

Your site can rank on Google and still be **invisible to AI**.

One leftover `Disallow: /` under GPTBot in robots.txt, and ChatGPT search never sees you. Most sites have no idea which AI crawlers they block.

Built a checker → per-bot matrix + llms.txt + visibility score:
https://apify.com/YOUR-USERNAME/ai-crawler-audit

---

## 发布与零沟通维护建议

1. **顺序**：先 Discord（最容易、氛围友好）→ 隔 1–2 天 r/SEO（读完版规再发；若版规禁止工具推广，把它改写成纯干货帖，工具链接只留在个人资料里）
2. **r/SEO 冷启动技巧**：帖子前 80% 是纯干货（上面的三项自查清单），工具是顺手贡献——这是 Reddit 唯一长期有效的发帖姿势
3. **评论区零沟通话术**：
   - 问题类评论 → 一句话回答 + "the README covers details"
   - "为什么收费" → "$0.05 is less than the coffee it saves — manual check takes 20 min per site"
   - 功能请求 → 记下来，每周维护时挑高频的实现，回一句 "shipped in v0.2"
4. **更新即内容**：每次升级 bot 名单都是一条新帖素材（"Perplexity-User added to default list — your audit coverage now includes live browsing"）——低成本反复曝光
