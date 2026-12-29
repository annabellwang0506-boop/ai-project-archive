# AI Crawler Access Report

_Generated 2026-11-01 01:55 UTC by AI Crawler Access Checker v0.1.0_

## https://www.example.com

**AI Visibility Score: 90/100 — Open to AI**

| AI crawler | Operator | Purpose | Access to / | Matched rule |
|---|---|---|---|---|
| GPTBot | OpenAI | ChatGPT model training | ✅ allowed | — |
| OAI-SearchBot | OpenAI | ChatGPT search index | ✅ allowed | — |
| ChatGPT-User | OpenAI | Live browsing requested by ChatGPT users | ✅ allowed | — |
| ClaudeBot | Anthropic | Claude model training | ✅ allowed | — |
| Claude-User | Anthropic | Live browsing requested by Claude users | ✅ allowed | — |
| Claude-SearchBot | Anthropic | Claude search index | ✅ allowed | — |
| PerplexityBot | Perplexity | Perplexity answer-engine index | ✅ allowed | — |
| Perplexity-User | Perplexity | Live browsing requested by Perplexity users | ✅ allowed | — |
| Google-Extended | Google | Gemini model training (does not affect Google Search) | ✅ allowed | — |
| Applebot-Extended | Apple | Apple Intelligence model training | ✅ allowed | — |
| meta-externalagent | Meta | Meta AI model training | ✅ allowed | — |
| Bytespider | ByteDance | ByteDance AI data collection | ✅ allowed | — |
| Amazonbot | Amazon | Amazon AI data collection (Alexa, Rufus) | ✅ allowed | — |
| CCBot | Common Crawl | Open web corpus reused by many model trainers | ✅ allowed | — |
| cohere-ai | Cohere | Cohere model training | ✅ allowed | — |

- robots.txt: **missing**
- llms.txt: **missing**
- llms-full.txt: **missing**
- AI opt-out signals: **none**

### Recommendations

- **No robots.txt found** — AI crawlers are allowed by default, but you have no explicit control.
  - Fix: Publish a robots.txt at the site root. Start from the official bot lists of OpenAI, Anthropic and Perplexity.
- **No /llms.txt** — AI models get no curated map of your site and may index it poorly.
  - Fix: Add an llms.txt file at the site root describing your key pages in Markdown.

## https://docs.apify.com

**AI Visibility Score: 100/100 — Open to AI**

| AI crawler | Operator | Purpose | Access to / | Matched rule |
|---|---|---|---|---|
| GPTBot | OpenAI | ChatGPT model training | ✅ allowed | — |
| OAI-SearchBot | OpenAI | ChatGPT search index | ✅ allowed | — |
| ChatGPT-User | OpenAI | Live browsing requested by ChatGPT users | ✅ allowed | — |
| ClaudeBot | Anthropic | Claude model training | ✅ allowed | — |
| Claude-User | Anthropic | Live browsing requested by Claude users | ✅ allowed | — |
| Claude-SearchBot | Anthropic | Claude search index | ✅ allowed | — |
| PerplexityBot | Perplexity | Perplexity answer-engine index | ✅ allowed | — |
| Perplexity-User | Perplexity | Live browsing requested by Perplexity users | ✅ allowed | — |
| Google-Extended | Google | Gemini model training (does not affect Google Search) | ✅ allowed | — |
| Applebot-Extended | Apple | Apple Intelligence model training | ✅ allowed | — |
| meta-externalagent | Meta | Meta AI model training | ✅ allowed | — |
| Bytespider | ByteDance | ByteDance AI data collection | ✅ allowed | — |
| Amazonbot | Amazon | Amazon AI data collection (Alexa, Rufus) | ✅ allowed | — |
| CCBot | Common Crawl | Open web corpus reused by many model trainers | ✅ allowed | — |
| cohere-ai | Cohere | Cohere model training | ✅ allowed | — |

- robots.txt: **found** · sitemaps: https://docs.apify.com/sitemap.xml
- llms.txt: **found** — “Apify Documentation”
- llms-full.txt: **found**
- AI opt-out signals: **none**

### Recommendations

- **No blocking issues detected** — Major AI crawlers can access your homepage and llms.txt is present.
  - Fix: Re-run this audit periodically — bot lists change often.

## https://www.reddit.com

**AI Visibility Score: 0/100 — Closed to AI**

| AI crawler | Operator | Purpose | Access to / | Matched rule |
|---|---|---|---|---|
| GPTBot | OpenAI | ChatGPT model training | ⛔ blocked | Disallow: / |
| OAI-SearchBot | OpenAI | ChatGPT search index | ⛔ blocked | Disallow: / |
| ChatGPT-User | OpenAI | Live browsing requested by ChatGPT users | ⛔ blocked | Disallow: / |
| ClaudeBot | Anthropic | Claude model training | ⛔ blocked | Disallow: / |
| Claude-User | Anthropic | Live browsing requested by Claude users | ⛔ blocked | Disallow: / |
| Claude-SearchBot | Anthropic | Claude search index | ⛔ blocked | Disallow: / |
| PerplexityBot | Perplexity | Perplexity answer-engine index | ⛔ blocked | Disallow: / |
| Perplexity-User | Perplexity | Live browsing requested by Perplexity users | ⛔ blocked | Disallow: / |
| Google-Extended | Google | Gemini model training (does not affect Google Search) | ⛔ blocked | Disallow: / |
| Applebot-Extended | Apple | Apple Intelligence model training | ⛔ blocked | Disallow: / |
| meta-externalagent | Meta | Meta AI model training | ⛔ blocked | Disallow: / |
| Bytespider | ByteDance | ByteDance AI data collection | ⛔ blocked | Disallow: / |
| Amazonbot | Amazon | Amazon AI data collection (Alexa, Rufus) | ⛔ blocked | Disallow: / |
| CCBot | Common Crawl | Open web corpus reused by many model trainers | ⛔ blocked | Disallow: / |
| cohere-ai | Cohere | Cohere model training | ⛔ blocked | Disallow: / |

- robots.txt: **found**
- llms.txt: **missing**
- llms-full.txt: **missing**
- AI opt-out signals: **none**

### Recommendations

- **GPTBot is blocked (Disallow: /)** — OpenAI uses this bot for: ChatGPT model training.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **OAI-SearchBot is blocked (Disallow: /)** — OpenAI uses this bot for: ChatGPT search index.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **ChatGPT-User is blocked (Disallow: /)** — OpenAI uses this bot for: Live browsing requested by ChatGPT users.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **ClaudeBot is blocked (Disallow: /)** — Anthropic uses this bot for: Claude model training.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **Claude-User is blocked (Disallow: /)** — Anthropic uses this bot for: Live browsing requested by Claude users.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **Claude-SearchBot is blocked (Disallow: /)** — Anthropic uses this bot for: Claude search index.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **PerplexityBot is blocked (Disallow: /)** — Perplexity uses this bot for: Perplexity answer-engine index.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **Perplexity-User is blocked (Disallow: /)** — Perplexity uses this bot for: Live browsing requested by Perplexity users.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **Google-Extended is blocked (Disallow: /)** — Google uses this bot for: Gemini model training (does not affect Google Search).
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **Applebot-Extended is blocked (Disallow: /)** — Apple uses this bot for: Apple Intelligence model training.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **meta-externalagent is blocked (Disallow: /)** — Meta uses this bot for: Meta AI model training.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **Bytespider is blocked (Disallow: /)** — ByteDance uses this bot for: ByteDance AI data collection.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **Amazonbot is blocked (Disallow: /)** — Amazon uses this bot for: Amazon AI data collection (Alexa, Rufus).
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **CCBot is blocked (Disallow: /)** — Common Crawl uses this bot for: Open web corpus reused by many model trainers.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **cohere-ai is blocked (Disallow: /)** — Cohere uses this bot for: Cohere model training.
  - Fix: If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.
- **No /llms.txt** — AI models get no curated map of your site and may index it poorly.
  - Fix: Add an llms.txt file at the site root describing your key pages in Markdown.
- **Homepage returned HTTP 403** — Neither users nor AI agents can see your site.
  - Fix: Fix the server error on the homepage.
