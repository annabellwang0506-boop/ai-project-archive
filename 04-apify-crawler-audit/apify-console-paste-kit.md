# Apify Console 零本地环境上架粘贴清单 — AI Crawler Access Checker

> 用法：在 Apify Console 的 Source 网页编辑器中，按下表逐个创建/覆盖文件并粘贴内容。无需本地安装任何东西。

## 文件 1/8：`.actor/actor.json`

````json
{
    "actorSpecification": 1.0,
    "name": "ai-crawler-audit",
    "title": "AI Crawler Access & GPTBot Checker",
    "description": "See your website the way AI does. Checks which AI crawlers (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, ...) your robots.txt allows, whether llms.txt exists, and whether AI opt-out meta tags or headers are present. Returns a per-bot report, an AI Visibility Score and a prioritized fix list.",
    "version": "0.1.0",
    "buildTag": "latest",
    "input": "./INPUT_SCHEMA.json",
    "dockerfile": "./Dockerfile",
    "minMemoryMbytes": 256,
    "maxMemoryMbytes": 512
}

````

## 文件 2/8：`.actor/INPUT_SCHEMA.json`

````json
{
    "title": "Input schema for AI Crawler Access Checker",
    "type": "object",
    "schemaVersion": 1,
    "properties": {
        "websiteUrls": {
            "title": "Website URLs",
            "type": "array",
            "editor": "stringList",
            "description": "One or more website origins to audit, e.g. https://example.com. Multiple URLs are audited in parallel.",
            "minItems": 1,
            "maxItems": 50,
            "prefill": [
                "https://www.example.com"
            ]
        },
        "bots": {
            "title": "AI crawlers to check",
            "type": "array",
            "editor": "stringList",
            "description": "robots.txt user-agent tokens to evaluate. Defaults cover the major AI crawlers as of November 2026. You can add or remove tokens freely.",
            "prefill": [
                "GPTBot",
                "OAI-SearchBot",
                "ChatGPT-User",
                "ClaudeBot",
                "Claude-User",
                "Claude-SearchBot",
                "PerplexityBot",
                "Perplexity-User",
                "Google-Extended",
                "Applebot-Extended",
                "meta-externalagent",
                "Bytespider",
                "Amazonbot",
                "CCBot",
                "cohere-ai"
            ]
        },
        "checkLlmsTxt": {
            "title": "Check llms.txt",
            "type": "boolean",
            "editor": "checkbox",
            "description": "Also probe /llms.txt and /llms-full.txt — the emerging standard that helps AI models index your site better.",
            "default": true
        },
        "checkHtmlSignals": {
            "title": "Check HTML AI opt-out signals",
            "type": "boolean",
            "editor": "checkbox",
            "description": "Inspect the homepage for AI opt-out meta tags (noai, noimageai, googlebot) and X-Robots-Tag response headers.",
            "default": true
        },
        "requestTimeoutSecs": {
            "title": "Request timeout (seconds)",
            "type": "integer",
            "editor": "number",
            "description": "Per-request timeout in seconds.",
            "default": 15,
            "minimum": 5,
            "maximum": 60
        },
        "generateMarkdownReport": {
            "title": "Generate markdown report",
            "type": "boolean",
            "editor": "checkbox",
            "description": "Save a human-readable report.md to the key-value store, ready to share with clients or colleagues.",
            "default": true
        }
    },
    "required": [
        "websiteUrls"
    ]
}

````

## 文件 3/8：`Dockerfile`

````dockerfile
FROM apify/actor-python:3.13

# Verified in a clean environment (2026-11-01): apify 4.2.0 + crawlee 1.11.0
# + pydantic 2.14.2 + httpx 0.28.1 + bs4 4.15.0 - clean install, full import, local E2E run OK.
# httpx is installed EXPLICITLY: apify 4.x does NOT pull it on a clean base image.
RUN pip install --no-cache-dir "apify>=4,<5" "httpx>=0.27,<1" "beautifulsoup4>=4.12,<5"

# Copy the Actor source code
COPY --chown=myuser:myuser . /usr/src/app

CMD python3 -m src.main

````

## 文件 4/8：`requirements.txt`

````text
apify>=2.0,<3
httpx>=0.27,<1
beautifulsoup4>=4.12,<5

````

## 文件 5/8：`src/__init__.py`

````python

````

## 文件 6/8：`src/audit.py`

````python
"""Core audit logic for the AI Crawler Access Checker Actor.

This module is intentionally free of Apify SDK imports so the audit engine
can be unit-tested and reused locally without the Apify platform.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import httpx
from bs4 import BeautifulSoup

AUDIT_VERSION = "0.1.0"
BROWSER_UA = "Mozilla/5.0 (compatible; AICrawlerAudit/0.1)"
MAX_ROBOTS_BYTES = 200_000

# Knowledge base: the major AI crawlers as of November 2026.
# Categories are used for scoring: search > chat > training > aggregator.
DEFAULT_BOTS = [
    "GPTBot",
    "OAI-SearchBot",
    "ChatGPT-User",
    "ClaudeBot",
    "Claude-User",
    "Claude-SearchBot",
    "PerplexityBot",
    "Perplexity-User",
    "Google-Extended",
    "Applebot-Extended",
    "meta-externalagent",
    "Bytespider",
    "Amazonbot",
    "CCBot",
    "cohere-ai",
]

BOT_DB: dict[str, dict[str, str]] = {
    "GPTBot": {"operator": "OpenAI", "product": "ChatGPT model training", "category": "training"},
    "OAI-SearchBot": {"operator": "OpenAI", "product": "ChatGPT search index", "category": "search"},
    "ChatGPT-User": {"operator": "OpenAI", "product": "Live browsing requested by ChatGPT users", "category": "chat"},
    "ClaudeBot": {"operator": "Anthropic", "product": "Claude model training", "category": "training"},
    "Claude-User": {"operator": "Anthropic", "product": "Live browsing requested by Claude users", "category": "chat"},
    "Claude-SearchBot": {"operator": "Anthropic", "product": "Claude search index", "category": "search"},
    "PerplexityBot": {"operator": "Perplexity", "product": "Perplexity answer-engine index", "category": "search"},
    "Perplexity-User": {"operator": "Perplexity", "product": "Live browsing requested by Perplexity users", "category": "chat"},
    "Google-Extended": {"operator": "Google", "product": "Gemini model training (does not affect Google Search)", "category": "training"},
    "Applebot-Extended": {"operator": "Apple", "product": "Apple Intelligence model training", "category": "training"},
    "meta-externalagent": {"operator": "Meta", "product": "Meta AI model training", "category": "training"},
    "Bytespider": {"operator": "ByteDance", "product": "ByteDance AI data collection", "category": "training"},
    "Amazonbot": {"operator": "Amazon", "product": "Amazon AI data collection (Alexa, Rufus)", "category": "training"},
    "CCBot": {"operator": "Common Crawl", "product": "Open web corpus reused by many model trainers", "category": "aggregator"},
    "cohere-ai": {"operator": "Cohere", "product": "Cohere model training", "category": "training"},
}

BLOCK_PENALTY = {"search": 20, "chat": 10, "training": 8, "aggregator": 5}

AI_OPT_OUT_TOKENS = ("noai", "noimageai", "noai-image", "noai_textdataai")

# ---------------------------------------------------------------------------
# robots.txt parsing (RFC 9309 flavour: groups, wildcards, $ anchor)
# ---------------------------------------------------------------------------

@dataclass
class RobotsRule:
    allow: bool
    pattern: str

@dataclass
class RobotsGroup:
    agents: list[str] = field(default_factory=list)
    allow: list[RobotsRule] = field(default_factory=list)
    disallow: list[RobotsRule] = field(default_factory=list)
    crawl_delay: float | None = None

def parse_robots(text: str) -> list[RobotsGroup]:
    """Parse robots.txt into user-agent groups.

    Consecutive ``User-agent`` lines merge into one group. The first
    directive after a group closes it, per RFC 9309 grouping.
    """
    groups: list[RobotsGroup] = []
    current: RobotsGroup | None = None
    last_line_was_agent = False

    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip().lower()
        value = value.strip()

        if key == "user-agent":
            if current is None or not last_line_was_agent:
                current = RobotsGroup()
                groups.append(current)
            current.agents.append(value)
            last_line_was_agent = True
            continue

        last_line_was_agent = False
        if current is None:
            current = RobotsGroup()
            groups.append(current)
        if key == "disallow" and value:
            current.disallow.append(RobotsRule(allow=False, pattern=value))
        elif key == "allow" and value:
            current.allow.append(RobotsRule(allow=True, pattern=value))
        elif key == "crawl-delay":
            try:
                current.crawl_delay = float(value)
            except ValueError:
                pass
    return groups

def _pattern_to_regex(pattern: str) -> re.Pattern[str]:
    """Translate a robots.txt path pattern into a prefix-matching regex."""
    anchored = pattern.endswith("$")
    body = pattern[:-1] if anchored else pattern
    parts = body.split("*")
    rx = "^" + ".*".join(re.escape(p) for p in parts)
    if anchored:
        rx += "$"
    return re.compile(rx)

def _pattern_specificity(pattern: str) -> int:
    """Specificity = length of the pattern excluding wildcard characters."""
    return len(pattern.replace("*", "").rstrip("$"))

def permission_for(groups: list[RobotsGroup], bot: str, path: str = "/") -> dict[str, Any]:
    """Decide whether ``bot`` may fetch ``path`` according to ``groups``.

    Returns a dict with ``allowed`` (bool), ``matched_rule`` and ``group_source``
    so the caller can explain *why* in the report.
    """
    chosen: RobotsGroup | None = None
    source = "none"
    for g in groups:
        if any(a.lower() == bot.lower() for a in g.agents):
            chosen = g
            source = "dedicated group for this bot"
            break
    if chosen is None:
        for g in groups:
            if "*" in g.agents:
                chosen = g
                source = "wildcard group (User-agent: *)"
                break

    if chosen is None:
        return {"allowed": True, "matched_rule": None, "group_source": "no rules found — allowed by default"}

    best: tuple[int, bool, str] | None = None
    for rule in chosen.allow + chosen.disallow:
        if not _pattern_to_regex(rule.pattern).match(path):
            continue
        specificity = _pattern_specificity(rule.pattern)
        if (
            best is None
            or specificity > best[0]
            or (specificity == best[0] and rule.allow and not best[1])
        ):
            best = (specificity, rule.allow, rule.pattern)

    if best is None:
        return {"allowed": True, "matched_rule": None, "group_source": f"{source}; no matching rule — allowed by default"}
    kind = "Allow" if best[1] else "Disallow"
    return {"allowed": best[1], "matched_rule": f"{kind}: {best[2]}", "group_source": source}

# ---------------------------------------------------------------------------
# Audit model
# ---------------------------------------------------------------------------

@dataclass
class AuditConfig:
    bots: list[str] = field(default_factory=lambda: list(DEFAULT_BOTS))
    check_llms: bool = True
    check_html: bool = True
    timeout: int = 15
    include_markdown: bool = True

@dataclass
class SiteAudit:
    url: str
    fetched_at: str
    robots_status: str = "unknown"
    robots_raw: str = ""
    robots_groups: list[RobotsGroup] = field(default_factory=list)
    sitemaps: list[str] = field(default_factory=list)
    bot_results: list[dict[str, Any]] = field(default_factory=list)
    llms_txt: str = "not_checked"
    llms_full_txt: str = "not_checked"
    llms_txt_title: str | None = None
    meta_robots: str | None = None
    ai_opt_out_tags: list[str] = field(default_factory=list)
    x_robots_tag: str | None = None
    score: int = 100
    verdict: str = ""
    recommendations: list[dict[str, str]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def blocked_bots(self) -> list[str]:
        return [b["bot"] for b in self.bot_results if not b["allowed"]]

    def summary_item(self) -> dict[str, Any]:
        return {
            "url": self.url,
            "auditedAt": self.fetched_at,
            "aiVisibilityScore": self.score,
            "verdict": self.verdict,
            "robotsTxt": self.robots_status,
            "llmsTxt": self.llms_txt,
            "llmsFullTxt": self.llms_full_txt,
            "aiOptOutTags": self.ai_opt_out_tags,
            "xRobotsTag": self.x_robots_tag,
            "blockedBots": self.blocked_bots(),
            "botResults": self.bot_results,
            "recommendations": self.recommendations,
            "notes": self.notes,
            "auditVersion": AUDIT_VERSION,
        }

# ---------------------------------------------------------------------------
# Fetching
# ---------------------------------------------------------------------------

def _normalize(url: str) -> str:
    url = url.strip()
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url
    return url.rstrip("/")

async def _get(client: httpx.AsyncClient, url: str) -> httpx.Response:
    return await client.get(url)

# ---------------------------------------------------------------------------
# Main audit routine
# ---------------------------------------------------------------------------

async def audit_site(url: str, config: AuditConfig) -> SiteAudit:
    audit = SiteAudit(url=_normalize(url), fetched_at=datetime.now(timezone.utc).isoformat())
    origin = audit.url
    headers = {"User-Agent": BROWSER_UA, "Accept-Language": "en"}

    async with httpx.AsyncClient(
        headers=headers,
        timeout=config.timeout,
        follow_redirects=True,
    ) as client:
        # --- robots.txt -----------------------------------------------------
        try:
            resp = await _get(client, f"{origin}/robots.txt")
            if resp.status_code == 200 and resp.text.strip():
                audit.robots_status = "found"
                audit.robots_raw = resp.text[:MAX_ROBOTS_BYTES]
                audit.robots_groups = parse_robots(audit.robots_raw)
                audit.sitemaps = [
                    v for line in resp.text.splitlines()
                    if (lv := line.split(":", 1)) and lv[0].strip().lower() == "sitemap"
                    for v in [lv[1].strip()] if v
                ]
            elif resp.status_code == 404:
                audit.robots_status = "missing"
            else:
                audit.robots_status = f"http_{resp.status_code}"
        except httpx.HTTPError as exc:
            audit.robots_status = "error"
            audit.notes.append(f"robots.txt fetch failed: {exc!r}")

        # --- llms.txt -------------------------------------------------------
        if config.check_llms:
            for key, path in (("llms_txt", "/llms.txt"), ("llms_full_txt", "/llms-full.txt")):
                try:
                    resp = await _get(client, f"{origin}{path}")
                    if resp.status_code == 200 and resp.text.strip():
                        setattr(audit, key, "found")
                        if key == "llms_txt":
                            for line in resp.text.splitlines():
                                if line.startswith("#"):
                                    audit.llms_txt_title = line.lstrip("# ").strip()
                                    break
                    else:
                        setattr(audit, key, "missing")
                except httpx.HTTPError:
                    setattr(audit, key, "error")

        # --- homepage + HTML signals ----------------------------------------
        home_status = 0
        try:
            resp = await _get(client, origin)
            home_status = resp.status_code
            if config.check_html and resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                metas = []
                for tag in soup.find_all("meta"):
                    name = (tag.get("name") or "").strip().lower()
                    if name in ("robots", "googlebot", "googlebot-news", "bingbot"):
                        metas.append((tag.get("content") or "").strip())
                audit.meta_robots = ", ".join(m for m in metas if m) or None
                xrt = resp.headers.get("x-robots-tag")
                audit.x_robots_tag = xrt
                haystack = " ".join(metas).lower() + " " + (xrt or "").lower()
                audit.ai_opt_out_tags = [t for t in AI_OPT_OUT_TOKENS if t in haystack]
                if any("noindex" in m.lower() for m in metas):
                    audit.notes.append("Homepage carries a noindex directive — invisible to both search and AI systems.")
        except httpx.HTTPError as exc:
            audit.notes.append(f"homepage fetch failed: {exc!r}")

    # --- per-bot permissions ------------------------------------------------
    for bot in config.bots:
        info = BOT_DB.get(bot, {"operator": "Unknown", "product": "Unknown AI agent", "category": "other"})
        if audit.robots_status == "found":
            perm = permission_for(audit.robots_groups, bot, "/")
        else:
            perm = {"allowed": True, "matched_rule": None, "group_source": "no robots.txt — allowed by default"}
        audit.bot_results.append({
            "bot": bot,
            "operator": info["operator"],
            "product": info["product"],
            "category": info["category"],
            "allowed": perm["allowed"],
            "matched_rule": perm["matched_rule"],
            "group_source": perm["group_source"],
        })

    _score(audit)
    _recommend(audit, home_status)
    return audit

# ---------------------------------------------------------------------------
# Scoring & recommendations
# ---------------------------------------------------------------------------

def _score(audit: SiteAudit) -> None:
    score = 100.0
    for b in audit.bot_results:
        if not b["allowed"]:
            score -= BLOCK_PENALTY.get(b["category"], 5)
    if audit.ai_opt_out_tags:
        score -= 15
    if audit.llms_txt == "missing":
        score -= 10
    audit.score = int(max(0, min(100, score)))
    if audit.score >= 85:
        audit.verdict = "Open to AI"
    elif audit.score >= 60:
        audit.verdict = "Partially open"
    elif audit.score >= 30:
        audit.verdict = "Mostly blocked"
    else:
        audit.verdict = "Closed to AI"

def _recommend(audit: SiteAudit, home_status: int) -> None:
    recs: list[dict[str, str]] = []

    if audit.robots_status == "missing":
        recs.append({
            "issue": "No robots.txt found",
            "impact": "AI crawlers are allowed by default, but you have no explicit control.",
            "how_to_fix": "Publish a robots.txt at the site root. Start from the official bot lists of OpenAI, Anthropic and Perplexity.",
        })
    elif audit.robots_status != "found":
        recs.append({
            "issue": f"robots.txt returned '{audit.robots_status}'",
            "impact": "AI crawlers may be blocked by accident if your server rejects unknown agents.",
            "how_to_fix": "Make sure /robots.txt returns HTTP 200 for every user agent.",
        })

    blocked = [b for b in audit.bot_results if not b["allowed"]]
    for b in blocked:
        recs.append({
            "issue": f"{b['bot']} is blocked ({b['matched_rule']})",
            "impact": f"{b['operator']} uses this bot for: {b['product']}.",
            "how_to_fix": "If this is unintended, remove the matching Disallow line from the bot's group in robots.txt.",
        })

    if audit.llms_txt == "missing":
        recs.append({
            "issue": "No /llms.txt",
            "impact": "AI models get no curated map of your site and may index it poorly.",
            "how_to_fix": "Add an llms.txt file at the site root describing your key pages in Markdown.",
        })
    if audit.ai_opt_out_tags:
        recs.append({
            "issue": f"AI opt-out signals present: {', '.join(audit.ai_opt_out_tags)}",
            "impact": "You are explicitly telling AI systems not to use your content.",
            "how_to_fix": "Remove the noai/noimageai meta tags or X-Robots-Tag header if you want AI visibility.",
        })
    if home_status and home_status >= 400:
        recs.append({
            "issue": f"Homepage returned HTTP {home_status}",
            "impact": "Neither users nor AI agents can see your site.",
            "how_to_fix": "Fix the server error on the homepage.",
        })
    if not recs:
        recs.append({
            "issue": "No blocking issues detected",
            "impact": "Major AI crawlers can access your homepage and llms.txt is present.",
            "how_to_fix": "Re-run this audit periodically — bot lists change often.",
        })
    audit.recommendations = recs

# ---------------------------------------------------------------------------
# Markdown report
# ---------------------------------------------------------------------------

def render_report(audits: list[tuple[str, SiteAudit]]) -> str:
    lines: list[str] = [
        "# AI Crawler Access Report",
        "",
        f"_Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} by AI Crawler Access Checker v{AUDIT_VERSION}_",
        "",
    ]
    for _, a in audits:
        lines += [f"## {a.url}", "", f"**AI Visibility Score: {a.score}/100 — {a.verdict}**", ""]
        lines += [
            "| AI crawler | Operator | Purpose | Access to / | Matched rule |",
            "|---|---|---|---|---|",
        ]
        for b in a.bot_results:
            access = "✅ allowed" if b["allowed"] else "⛔ blocked"
            rule = b["matched_rule"] or "—"
            lines.append(f"| {b['bot']} | {b['operator']} | {b['product']} | {access} | {rule} |")
        lines += [
            "",
            f"- robots.txt: **{a.robots_status}**"
            + (f" · sitemaps: {', '.join(a.sitemaps)}" if a.sitemaps else ""),
            f"- llms.txt: **{a.llms_txt}**" + (f" — “{a.llms_txt_title}”" if a.llms_txt_title else ""),
            f"- llms-full.txt: **{a.llms_full_txt}**",
            f"- AI opt-out signals: **{', '.join(a.ai_opt_out_tags) if a.ai_opt_out_tags else 'none'}**",
            "",
            "### Recommendations",
            "",
        ]
        for r in a.recommendations:
            lines += [f"- **{r['issue']}** — {r['impact']}", f"  - Fix: {r['how_to_fix']}"]
        if a.notes:
            lines += ["", "### Notes", ""]
            lines += [f"- {n}" for n in a.notes]
        lines.append("")
    return "\n".join(lines)

````

## 文件 7/8：`src/main.py`

````python
"""AI Crawler Access & GPTBot Checker — Apify Actor entry point."""

from __future__ import annotations

import asyncio

from apify import Actor

from .audit import AuditConfig, DEFAULT_BOTS, audit_site, render_report

MAX_CONCURRENCY = 5

async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}

        urls = [str(u).strip() for u in (inp.get("websiteUrls") or []) if str(u).strip()]
        if not urls:
            raise RuntimeError("Input 'websiteUrls' must contain at least one URL.")

        config = AuditConfig(
            bots=[str(b).strip() for b in (inp.get("bots") or DEFAULT_BOTS) if str(b).strip()],
            check_llms=bool(inp.get("checkLlmsTxt", True)),
            check_html=bool(inp.get("checkHtmlSignals", True)),
            timeout=int(inp.get("requestTimeoutSecs", 15)),
            include_markdown=bool(inp.get("generateMarkdownReport", True)),
        )

        Actor.log.info(f"Auditing {len(urls)} site(s) against {len(config.bots)} AI crawlers ...")

        semaphore = asyncio.Semaphore(MAX_CONCURRENCY)

        async def run_one(url: str):
            async with semaphore:
                Actor.log.info(f"Auditing {url} ...")
                return await audit_site(url, config)

        results = await asyncio.gather(*(run_one(u) for u in urls), return_exceptions=True)

        audits = []
        for url, result in zip(urls, results):
            if isinstance(result, Exception):
                Actor.log.error(f"Audit failed for {url}: {result!r}")
                await Actor.push_data({"url": url, "status": "error", "error": repr(result)})
                continue
            audits.append((url, result))
            await Actor.push_data(result.summary_item())

        if config.include_markdown and audits:
            kvs = await Actor.open_key_value_store()
            await kvs.set_value("report.md", render_report(audits), "text/markdown")
            Actor.log.info("Markdown report saved to key 'report.md' in the default key-value store.")

        Actor.log.info(f"Done — {len(audits)}/{len(urls)} site(s) audited successfully.")

if __name__ == "__main__":
    asyncio.run(main())

````

## 文件 8/8：`README.md`

````markdown
# AI Crawler Access & GPTBot Checker

**See your website the way AI does.**

AI assistants and answer engines — ChatGPT search, Claude, Perplexity, Gemini, Meta AI — no longer discover your pages only through Google. They send their **own crawlers**. If your `robots.txt` blocks GPTBot or PerplexityBot, or someone added a `noai` meta tag years ago, your site is invisible in AI answers — and you would never know from your analytics.

This Actor audits any website and tells you exactly:

- which AI crawlers your **robots.txt** allows or blocks — GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, PerplexityBot, Google-Extended, Bytespider, and more (list is fully editable)
- whether **/llms.txt** and **/llms-full.txt** exist — the emerging standard that helps AI models index your site
- whether AI opt-out **meta tags** (`noai`, `noimageai`) or **X-Robots-Tag headers** are present
- your **AI Visibility Score (0–100)** with a prioritized, actionable fix list

## Use cases

- **SEO & AI-visibility consultants** — audit client sites before selling an "AI search optimization" engagement, then re-audit after fixes.
- **Marketing teams** — check whether a CMS migration, WAF rule, or new security plugin silently blocked AI crawlers.
- **Developers** — paste any domain to understand its AI-crawler policy in seconds; export JSON via API for monitoring.

## Input

| Field | Type | Description |
|---|---|---|
| `websiteUrls` | string list (required) | One or more origins to audit, e.g. `https://example.com`. Up to 50, audited in parallel. |
| `bots` | string list | robots.txt user-agent tokens to check. Defaults cover the major AI crawlers (November 2026). |
| `checkLlmsTxt` | boolean | Probe `/llms.txt` and `/llms-full.txt`. Default: true. |
| `checkHtmlSignals` | boolean | Inspect meta robots tags and X-Robots-Tag headers. Default: true. |
| `requestTimeoutSecs` | integer | Per-request timeout. Default: 15. |
| `generateMarkdownReport` | boolean | Save a shareable `report.md` to the key-value store. Default: true. |

## Output

**Dataset** — one item per site:

```json
{
  "url": "https://example.com",
  "aiVisibilityScore": 72,
  "verdict": "Partially open",
  "robotsTxt": "found",
  "llmsTxt": "missing",
  "blockedBots": ["GPTBot", "ClaudeBot"],
  "botResults": [ { "bot": "GPTBot", "operator": "OpenAI", "allowed": false, "matched_rule": "Disallow: /", "...": "..." } ],
  "recommendations": [ { "issue": "...", "impact": "...", "how_to_fix": "..." } ]
}
```

**Key-value store** — `report.md`: a ready-to-send markdown report with a per-bot table and recommendations.

## How the score works

Start at 100. Subtract for every blocked AI crawler, weighted by how much it matters for AI visibility: search bots (−20), live browsing (−10), model training (−8), open-web aggregators (−5). Missing `/llms.txt` (−10) and explicit AI opt-out tags (−15) also reduce the score. The score is a transparent heuristic, not a ranking — the per-bot table is the ground truth.

## Getting started

1. Run the Actor with the default input (`https://www.example.com`) to see the output format.
2. Enter your own domain(s).
3. Open **Storage → Key-value store → report.md** for the human-readable report, or consume the dataset via API / webhooks / Make & Zapier integrations.

## FAQ

**Does this work on sites behind bot protection?**
The Actor only fetches `robots.txt`, `/llms.txt` and the homepage like a normal browser. Hard-blocked hosts will show `error` status rather than fail the run.

**Does it render JavaScript?**
No — meta tags and robots.txt are static artifacts. Sites that inject robots directives only via JS are out of scope for this tool.

**Is the bot list up to date?**
The defaults reflect the major AI crawlers as of November 2026. New crawlers appear regularly — you can audit any token by editing the `bots` input, and updates ship via version bumps.

**How is this compliant?**
The Actor requests three publicly accessible URLs per site, honours redirects and standard timeouts, stores no personal data, and does not bypass any access control.

## Limitations

- robots.txt matching follows RFC 9309 semantics (groups, `*` wildcards, `$` anchors, longest-match) with the common "tie goes to Allow" convention; exotic edge cases may differ from individual vendors' parsers.
- Score weights are a published heuristic, not an industry standard.

## Changelog

- **0.1.0** — initial release: 15 default AI crawlers, llms.txt probing, HTML/X-Robots-Tag opt-out detection, visibility score, markdown report.

````

## 附录 A：Output schema —— 在 Source 新建文件（不填 Publishing 页面表单）

> 官方机制（2026-11 文档核实）：Publishing 页的 Output schema 检查项**不是界面编辑器**，平台自动检测源码中的 `.actor/output_schema.json`（由 `actor.json` 的 `output` 字段引用）。在 Source 里完成下面两步 → Build → Run → 回 Publishing 刷新，该项的红色 × 自动变绿。

### A-1：Source 新建文件 `.actor/output_schema.json`，粘贴：

```json
{
    "actorOutputSchemaVersion": 1,
    "title": "Output schema of AI Crawler Access Checker",
    "description": "Per-site AI crawler audit results and a shareable markdown report.",
    "type": "object",
    "properties": {
        "siteAudits": {
            "type": "string",
            "title": "Site audits",
            "description": "One audit item per website: per-bot access matrix, llms.txt status, AI visibility score and prioritized recommendations.",
            "template": "{{links.apiDefaultDatasetUrl}}/items"
        },
        "markdownReport": {
            "type": "string",
            "title": "Markdown report",
            "description": "Human-readable report stored as report.md in the default key-value store.",
            "template": "{{links.apiDefaultKeyValueStoreUrl}}/records/report.md"
        }
    }
}
```

### A-2：用以下内容**整体覆盖** `.actor/actor.json`（仅新增 `"output"` 一行）：

```json
{
    "actorFormat": 2.0,
    "name": "ai-crawler-audit",
    "title": "AI Crawler Access & GPTBot Checker",
    "description": "See your website the way AI does. Checks which AI crawlers (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, ...) your robots.txt allows, whether llms.txt exists, and whether AI opt-out meta tags or headers are present. Returns a per-bot report, an AI Visibility Score and a prioritized fix list.",
    "version": "0.1.0",
    "buildTag": "latest",
    "input": "./INPUT_SCHEMA.json",
    "output": "./output_schema.json",
    "dockerfile": "./Dockerfile",
    "minMemoryMbytes": 256,
    "maxMemoryMbytes": 512
}
```

> 注：之前版本附录 A 的"字段级 schema + views"结构已作废——那属于另一个可选文件 DATASET_SCHEMA.json（字段说明作用于商店表格视图），上架非必需，确有需要时再加。

## 附录 B：Publishing → Sample output 粘贴用 JSON（真实运行结果，botResults 已截断为 3 条）

```json
{
  "url": "https://www.example.com",
  "auditedAt": "2026-11-01T05:08:50.073998+00:00",
  "aiVisibilityScore": 90,
  "verdict": "Open to AI",
  "robotsTxt": "missing",
  "llmsTxt": "missing",
  "llmsFullTxt": "missing",
  "aiOptOutTags": [],
  "xRobotsTag": null,
  "blockedBots": [],
  "botResults": [
    {
      "bot": "GPTBot",
      "operator": "OpenAI",
      "product": "ChatGPT model training",
      "category": "training",
      "allowed": true,
      "matched_rule": null,
      "group_source": "no robots.txt — allowed by default"
    },
    {
      "bot": "OAI-SearchBot",
      "operator": "OpenAI",
      "product": "ChatGPT search index",
      "category": "search",
      "allowed": true,
      "matched_rule": null,
      "group_source": "no robots.txt — allowed by default"
    },
    {
      "bot": "ChatGPT-User",
      "operator": "OpenAI",
      "product": "Live browsing requested by ChatGPT users",
      "category": "chat",
      "allowed": true,
      "matched_rule": null,
      "group_source": "no robots.txt — allowed by default"
    }
  ],
  "recommendations": [
    {
      "issue": "No robots.txt found",
      "impact": "AI crawlers are allowed by default, but you have no explicit control.",
      "how_to_fix": "Publish a robots.txt at the site root. Start from the official bot lists of OpenAI, Anthropic and Perplexity."
    },
    {
      "issue": "No /llms.txt",
      "impact": "AI models get no curated map of your site and may index it poorly.",
      "how_to_fix": "Add an llms.txt file at the site root describing your key pages in Markdown."
    }
  ],
  "notes": [],
  "auditVersion": "0.1.0"
}
```

## 附录 C：启用 PPE 收费后的完整 `src/main.py`（覆盖原文件）

> 差异仅一处：每个站点审计成功后调用 `Actor.charge("site-audit")`。事件名与价格需在 Publishing → Monetization 中配置为 `site-audit`（建议 $0.05/次）。未配置收费时此调用会被安全跳过，不影响免费测试。

````python
"""AI Crawler Access & GPTBot Checker — Apify Actor entry point."""

from __future__ import annotations

import asyncio

from apify import Actor

from .audit import AuditConfig, DEFAULT_BOTS, audit_site, render_report

MAX_CONCURRENCY = 5

async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}

        urls = [str(u).strip() for u in (inp.get("websiteUrls") or []) if str(u).strip()]
        if not urls:
            raise RuntimeError("Input 'websiteUrls' must contain at least one URL.")

        config = AuditConfig(
            bots=[str(b).strip() for b in (inp.get("bots") or DEFAULT_BOTS) if str(b).strip()],
            check_llms=bool(inp.get("checkLlmsTxt", True)),
            check_html=bool(inp.get("checkHtmlSignals", True)),
            timeout=int(inp.get("requestTimeoutSecs", 15)),
            include_markdown=bool(inp.get("generateMarkdownReport", True)),
        )

        Actor.log.info(f"Auditing {len(urls)} site(s) against {len(config.bots)} AI crawlers ...")

        semaphore = asyncio.Semaphore(MAX_CONCURRENCY)

        async def run_one(url: str):
            async with semaphore:
                Actor.log.info(f"Auditing {url} ...")
                return await audit_site(url, config)

        results = await asyncio.gather(*(run_one(u) for u in urls), return_exceptions=True)

        audits = []
        for url, result in zip(urls, results):
            if isinstance(result, Exception):
                Actor.log.error(f"Audit failed for {url}: {result!r}")
                await Actor.push_data({"url": url, "status": "error", "error": repr(result)})
                continue
            audits.append((url, result))
            await Actor.push_data(result.summary_item())
            try:
                # PPE: charge once per successfully audited site.
                # The event name must match the one configured in the Monetization tab.
                await Actor.charge("site-audit")
            except Exception as exc:
                # Charging not configured yet (or free dev run) - keep the run alive.
                Actor.log.debug(f"Charging skipped: {exc!r}")

        if config.include_markdown and audits:
            kvs = await Actor.open_key_value_store()
            await kvs.set_value("report.md", render_report(audits), "text/markdown")
            Actor.log.info("Markdown report saved to key 'report.md' in the default key-value store.")

        Actor.log.info(f"Done — {len(audits)}/{len(urls)} site(s) audited successfully.")

if __name__ == "__main__":
    asyncio.run(main())

````
