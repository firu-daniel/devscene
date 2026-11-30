# AI demand research — Small-team precedents

**Who reads this:** the maintainer deciding what, if anything, to build or sell, and the author of fork 08, who maps these precedents onto a one-person EU developer. **It owns:** named bootstrapped, solo and tiny-team (1–20 people) AI products with published revenue; what they build, who buys, how the first customers came, how long it took, what moat they claim, and which of them died, declined or were absorbed; a rough base rate from a verified-revenue listing. **It does not own:** category revenue rankings of funded start-ups (fork 01), enterprise budget surveys (fork 02), consumer app-store data (fork 03), agencies and freelance rates as a market (fork 05), the general record of wrapper failures (fork 06), buyer-side demand (fork 07), or the fit to the maintainer (fork 08).

## How this was researched

All web sources were retrieved on 2026-11-29. Route: WebSearch for named founders and products, then WebFetch on the primary page where one could be read; cases added in revision were checked by fetch only. Sources, in order of weight:

1. **TrustMRR** (`trustmrr.com`), a listing whose figures come from a read-only key to the founder's payment provider (Stripe, Lemon Squeezy, Polar, Paddle, RevenueCat and others, per `https://trustmrr.com/llms.txt`). It is the only source here where a third party reads payment data, but not an audit: the founder chooses to list and can disconnect the key, and revenue can include one-off and pass-through payments. TrustMRR calls itself "the marketplace and public database for verified startup revenue", with "over 15,000 startups listed" and "over 3,000 startups for sale" (`https://trustmrr.com/llms.txt`). The startups index showed 13,528 listings on the day, and the AI category 4,888 (`https://trustmrr.com/category/ai`). Each startup page shows only the last 12 months of revenue (December 2025 to November 2026), so a "high" below means the highest month in that window.
2. **Company and acquirer statements**: Stripe customer stories, "about" pages, acquisition posts, a founder's site, a YC page.
3. **Founder interviews and posts** on podcasts, Indie Hackers, Latka, DEV Community and case-study sites: self-reported and secondary.

The three kinds of statement follow `docs/paid-team-layer-research.md` → `## How this was researched`. **Documented** means a source states it, with its URL. A TrustMRR figure is written as Documented (payment-synced) because a third party reads it. A founder's own figure with no check is **Unverified (self-reported)**, even when the founder publishes it. **Inference** is my conclusion.

Indie Hackers post bodies returned HTTP 403; where one is cited, only its title or snippet was read, and the claim is Unverified. Searches that found nothing usable: a current, primary revenue figure for HeadshotPro, SiteGPT or Formula Bot after 2024; a stated reason for Terragon's shut-down; a headcount for Supermaven at acquisition; any AI-only aggregate statistic published by TrustMRR itself; a Romanian or Central and Eastern European solo AI product with published, verified revenue; any revenue figure for a Claude Code orchestration product.

**Survivorship applies to every named row below.** Founders publish when numbers are good. The base-rate section exists to show what the unpublished middle looks like.

## The base rate: what a verified-revenue listing looks like

TrustMRR's index pages list startups alphabetically, 100 to a page. I read three pages (2, 30 and 61) and split each into AI and non-AI listings by the card text. Page 2 was classified by hand; pages 30 and 61 by the fetch tool's summariser, checked against the named $1k+ listings. Per-page AI counts: 28, 32 and 37. The split is a judgement: on page 2 a different reading of ambiguous cards (act101, aesty, adlibrary-com-1) gives anywhere from about 28 to 35 AI listings. Each page is also a narrow alphabetical slice; page 2 ("Ac–Af") is mostly ad-tech.

| MRR bucket | AI (n = 97) | Non-AI (n = 203) |
|---|---|---|
| $0 | 47 (48%) | 137 (67%) |
| $1 – $999 | 33 (34%) | 53 (26%) |
| $1,000 – $9,999 | 12 (12%) | 7 (3%) |
| $10,000 and above | 5 (5%) | 6 (3%) |

Sources: `https://trustmrr.com/startups/page/2`, `https://trustmrr.com/startups/page/30`, `https://trustmrr.com/startups/page/61`.

The $10k+ listings, for checking. AI: ADELANTE LTD ($17k), Adspirer ($55k), AE-intelligence ($31k), AEO Engine ($193k), Leverage ($12k). Non-AI: adlibrary-com-1 ($20k), Advise.so ($21k), aesty ($10k), Deeplead.io ($37k, lead outreach; card does not say AI), depuff-ai ($58k, no description), Liinks ($32k). Deeplead.io and depuff-ai decide the comparison: counted as AI, the top bucket becomes 7 AI against 4 non-AI.

- **Inference** (counts from a judgement classification, n as above): about four AI listings in five earn under $1,000 a month, and about one in twenty earns $10,000 or more.
- **Inference:** on the same three pages, AI listings earn more often than non-AI ones. 17 of 97 AI listings (18%) earn $1,000 or more a month, against 13 of 203 non-AI listings (6%). Non-AI listings sit at $0 more often (67% against 48%). The gap holds under either reading of the two deciding cards. It is three alphabetical slices of a self-selected marketplace, so it does not show that AI causes revenue.
- **Inference:** the €1,500 a month target in the brief (about $1,750) sits inside the $1,000–9,999 bucket. The sample is biased upward against all AI side projects (founders with nothing to show rarely connect a key) and downward against the press-visible products the rest of this file names.

## Named precedents

Buyer tag: **I** = individual (consumer, prosumer, freelancer, creator); **B** = business; **I/B** = both. "Team" is the latest stated headcount, which often differs between sources.

### Individual buyers

| Product | Team | Buyer | Figure, its date, statement kind | What it is |
|---|---|---|---|---|
| Photo AI (Pieter Levels) | 1 | I | "$105,000/mo revenue and $80,000/mo profit", post of 6 Mar 2026 on `https://levels.io/` — **Unverified (self-reported)**. | AI photos of yourself from uploaded selfies |
| HeadshotPro (Danny Postma) | small, not stated | I/B | "$10,000,000+ in revenue since launch" (2023 launch), `https://www.headshotpro.com/about` — **Unverified (self-reported)**. The repeated "$300K/month" is secondary only. | AI corporate headshots; the page names HubSpot's sales team as a customer |
| Cal AI | 7 + contractors | I | Over $30M annual revenue and 15M downloads in under two years, stated by the acquirer MyFitnessPal; acquired March 2026, price undisclosed (`https://techcrunch.com/2026/03/02/myfitnesspal-has-acquired-cal-ai-the-viral-calorie-app-built-by-teens`) — **Documented** as the acquirer's claim, unaudited | Calorie counting from a photo of the meal |
| Rezi | not stated | I (plus an enterprise product for 300+ organisations) | MRR $228,670; monthly revenue highest in the window at $275,551 (Apr 2026), $216,394 (Oct 2026); $10.6M all-time; founded 2015 (`https://trustmrr.com/startup/rezi.md`) — **Documented (payment-synced)** | AI resume builder; $29/month or $149 lifetime |
| Submagic | 13–14 | I (creators) | About $8M ARR by June 2025; $1M ARR in August 2023, three months after the first customer in May 2023; affiliates drive $1.6M of the ARR (`https://superframeworks.com/case-study/submagic`, `https://getlatka.com/interviews/submagic-david-zitoun-2025`) — **Unverified (self-reported, secondary)** | AI captions and clips for short-form video |
| Revid.ai (Tibo Louis-Lucas) | "without a real team" vs a "team of 10" in another source | I (creators) | "Revid alone does $600K+/month", portfolio "$1M+ / Month", post of 26 Apr 2026 (`https://creatoreconomy.so/p/how-this-solo-founder-bootstrapped-to-1m-a-month-tibo-louis-lucas`) — **Unverified (self-reported)** | AI short-video generator; same founder runs Outrank (AI SEO articles) |
| Formula Bot (David Bressler) | 1 + two part-time contractors | I (prosumer) | Listed for sale at $800K after "over $125,000 in revenue" in 12 months (the article also says $192,000), newsletter of 20 Sep 2023 (`https://ai-pursuits.beehiiv.com/p/formulabot-from-reddit-moonshot-to-profitable-ai-excel-assistant`); a later post claims "$500k ARR" (`https://www.indiehackers.com/post/getting-serious-about-marketing-after-hitting-500k-arr-8XGnzrxG1neA3jy37x2D`, snippet only) — **Unverified** | Spreadsheet formulas from plain English, built on Bubble |
| Unnamed consumer image app | not stated | I | MRR $450k, listed "For Sale" (`https://trustmrr.com/category/ai`) — **Documented (payment-synced)** | Subscription AI image generation and editing |

### Business buyers

| Product | Team | Buyer | Figure, its date, statement kind | What it is |
|---|---|---|---|---|
| Chatbase (Yasser Elsaid) | 26 | B (SMB first, now enterprise) | $10M ARR in March 2026 (the page's title tag says $9M, the body $10M); founded March 2023; founder the only employee until June 2023; "fully bootstrapped" (`https://stripe.com/customers/chatbase`) — **Documented** by Stripe, figures supplied by the company | Customer-support chat agents trained on a company's content; usage-based plans |
| Postiz (Nevo David) | 1 ("still a one-person company" on 2 Jul 2026, `https://superframeworks.com/case-study/postiz`, secondary) | B | MRR $485,209; 14,270 active subscriptions; monthly revenue $15,785 (Dec 2025) → $46,019 (Feb 2026) → $152,041 (Jun 2026) → $386,321 (Oct 2026); founded July 2024 (`https://trustmrr.com/startup/postiz.md`) — **Documented (payment-synced)** | Open-source (Apache 2.0) social-media scheduler; the paid product is the hosted cloud, from $29/month |
| Base44 (Maor Shlomo) | 1 founder + 8 employees | I/B | Sold to Wix for $80M cash on 18 Jun 2025, six months in, with 250,000 users and "$189,000 in profit in May"; $25M went to employees as retention (`https://techcrunch.com/2025/06/18/6-month-old-solo-owned-vibe-coder-base44-sells-to-wix-for-80m-cash`) — price and retention **Documented**; profit **Unverified (self-reported)**. SaaStr: ~$3.5M ARR at sale, "now at 200 million ARR" inside Wix (`https://www.saastr.com/saastr-ai-app-of-the-week-base44-one-founder-zero-funding-80-million-from-wix-in-6-months-now-at-200-million-arr/`) — **Unverified (secondary)** | Prompt-to-app builder |
| Arcads.ai | 5 (May 2025), 8 (Nov 2025) | B (marketers) | "$6M ARR", about 4,000 customers, "the team is still five people", "bootstrapped", 16 May 2025 (`https://getlatka.com/companies/arcads.ai/interviews/arcads-romain-torres-2025-07`); $10M ARR and 8 people on 14 Nov 2025 (`https://getlatka.com/interviews/arcads-romain-torres-2025`) — **Unverified (self-reported)**. Then a $16M seed led by Eurazeo on 17 Dec 2025 (`https://www.arcads.ai/blog/arcads-raises-16m-seed`) — **Documented** | AI actors for video ads |
| GojiberryAI | 7 | B (small sales teams) | MRR $424k on the AI category page (`https://trustmrr.com/category/ai`) — **Documented (payment-synced)**. YC Spring 2026, founded 2025, Paris; YC page claims "$2.5M ARR" (`https://ycombinator.com/companies/gojiberry-ai`) — batch **Documented**, ARR **Unverified (self-reported)**. Earlier "fully bootstrapped" claims (`https://superframeworks.com/case-study/gojiberry`) ended with YC | Finds high-intent B2B leads and starts LinkedIn conversations |
| AEO Engine | not stated | B | MRR $192,516 from 62 subscriptions on tiers of $1,597–$10,000/month; monthly revenue $62,797 (Dec 2025) → $198,136 (Oct 2026); founded 2018 (`https://trustmrr.com/startup/aeo-engine.md`) — **Documented (payment-synced)** | An agency selling visibility in AI Overviews and chatbots; a service, not software |
| SEOBot | not stated | B (founders) | 452 subscriptions at $49/month; highest month in the window $103,105 (Jan 2026; the true peak may be earlier), $34,680 (Oct 2026); $1.95M all-time (`https://trustmrr.com/startup/seobot.md`) — **Documented (payment-synced)** | AI agent writing SEO content |
| Advanced GSC MCP (Amin Foroutan) | not stated (one named founder) | B (SEOs) | MRR $4,902 from 146 subscriptions at $15–105/month; founded 29 Apr 2026; first $1,041 month in May 2026, $4,913 in Oct 2026; payment key expired 18 Nov 2026, so November is incomplete (`https://trustmrr.com/startup/advanced-gsc-mcp.md`) — **Documented (payment-synced)** | An MCP server connecting AI agents to Search Console, GA4 and SERP data |
| LLM Gateway | 2 co-founders named | B (developers) | $1.0M all-time; monthly revenue $2,037 (Nov 2025) to $249,922 (Aug 2026); payment key expired 7 Sep 2026, so September covers about a week and later figures are stale (`https://trustmrr.com/startup/llm-gateway.md`) — **Documented (payment-synced)** | Open-source gateway routing requests across model providers |
| SiteGPT (Bhanu Teja) | 1 | B (SMB websites) | $10k MRR within a month of launch, then about half churned, to about $5K; $13–15k MRR in a 2023 interview (`https://mixergy.com/interviews/sitegpt-with-bhanu-teja-p/`, `https://www.starterstory.com/stories/sitegpt`) — **Unverified (self-reported, secondary)** | Support chatbot trained on a website |

- **Inference:** LLM Gateway is a gateway that routes and bills model usage, so some or most of its revenue is probably customers' model spend passing through. No source gives its margin. Treat gateway and API-reseller revenue on TrustMRR as gross bookings, not as a measure of the business.
- **Inference:** **Comp AI**, an open-source SOC 2 tool in TrustMRR's AI category ($7.5M all-time, `https://trustmrr.com/category/ai`), left the small-team path. It raised a $2.6M pre-seed in August 2025 (`https://www.cpomagazine.com/press-releases/comp-ai-secures-2-6m-pre-seed-to-disrupt-soc-2-market/`) and a $34M Series A in September 2026 (`https://siliconangle.com/2026/09/17/compliance-automation-startup-comp-ai-raises-34m-to-push-into-security/`). Arcads (seed after $10M ARR) and GojiberryAI (YC after about a year) show the same thing, three cases in all: a "bootstrapped" phase that lasts until revenue makes funding easy.

## How the first customers came

The sources state a channel for 8 of the 18 precedents in the two tables. Where they do:

| Channel | Precedents | Statement kind |
|---|---|---|
| An existing personal audience on X | Photo AI (Levels' audience predates it by a decade) | **Inference** from the public record; no source states his first sale |
| Building in public and a demo post | Chatbase: "Chatbase landed its first paying customer 30 minutes after Elsaid published his first product demo" (Stripe page); Base44: "mostly word of mouth" as Shlomo shared the build on LinkedIn and X (TechCrunch) | **Documented** |
| One viral post | Arcads: a tweet took it "from $5K to $64K MRR in a single month" (`https://founderpath.com/resources/romain-torres-arcads-10m-arr-ai-video-ads-sales`) | **Unverified (secondary)** |
| Open-source launch weeks | Postiz: 3K to 14K GitHub stars in three months from coordinated launches on Hacker News, Reddit, Dev.to and Product Hunt; the founder had grown stars professionally at Novu and through a consultancy (`https://superframeworks.com/case-study/postiz`) | **Unverified (secondary)** |
| Selling to AI agents | Postiz shipped an agent CLI, an MCP server and an OpenClaw skill "in early 2026", with no exact date (same case study); a Mixergy episode is titled "Revenue jumped when he sold to AI agents" (`https://pocketcasts.com/podcast/startup-stories-mixergy/8becb410-0e5f-012e-fbeb-00163e1b201c/2300-revenue-jumped-when-he-sold-to-ai-agents/51d8183d-df51-4a83-ae51-d21eb4fcae1e`) | **Unverified (secondary)**; the rise in monthly revenue from February 2026 is **Documented**; that one caused the other is **Inference** |
| Cold outreach | GojiberryAI, by the case study's account | **Unverified (secondary)** |
| Affiliates | Submagic: 10,000+ affiliates, $1.6M of $8M ARR | **Unverified (self-reported)** |
| App-store virality and press | Cal AI: MyFitnessPal's CEO noticed it climbing the app-store rankings | **Documented** (TechCrunch) |

The case study's Postiz MRR ($21K in Mar 2026, $145K on 2 Jul 2026) differs from TrustMRR's monthly revenue; they are different measures (annual plans, one-off payments).

**Inference:** in all 8 cases where a channel is stated, distribution came before or with the product: an audience, a viral post, a launch routine the founder already knew how to run, affiliates, or outbound. In the cases found, no source says "we built it and buyers found it". The other 10 state no channel, so this is a pattern in the stated cases, not a measured rate. 

## How long it took

| Precedent | Time to the stated figure | Source kind |
|---|---|---|
| Submagic | 3 months from first customer to $1M ARR | Unverified |
| Advanced GSC MCP | about 4 months to about $4.9k MRR | Documented (payment-synced) |
| Base44 | 6 months to an $80M sale | Documented |
| Postiz | about 19 months from founding (Jul 2024) to $46k/month (Feb 2026); 27 months to $386k/month | Documented (payment-synced) |
| Arcads | about 16 months to $6M ARR, 20 months to $10M ARR | Unverified |
| Cal AI | under 2 years to $30M+ annual revenue | Documented (acquirer's claim) |
| Chatbase | 3 years to $10M ARR | Documented (Stripe page) |

**Inference:** the fast rows (weeks to months) are products that rode a new model capability in its first months: chat-with-your-site in 2023, captions in 2023, prompt-to-app in 2025, MCP in 2026. A fast start dates the opportunity. It does not show that it lasts.

## What moats they claim, and what the record shows

Few founders in these sources name a moat. What is claimed or visible:

- **Distribution and audience.** Implicit in the 8 rows with a stated channel. Levels and Tibo Louis-Lucas each run several products off the same audience and the same SEO playbook. **Inference.**
- **Open source as distribution, cloud as the product.** Postiz and LLM Gateway give the code away under permissive licences and charge for hosting. A smaller result in TrustMRR's developer-tools list: Screenshot to Code, a well-known open-source AI repository, shows $3.9k MRR and $266k all-time (`https://trustmrr.com/category/developer-tools`, **Documented (payment-synced)**). Stars turned into a modest, real business there, not into Postiz's scale.
- **Profit against funded rivals.** Chatbase's release calls it "a profitable challenger to Sierra, Decagon, and Fin" (`https://www.wboc.com/online_features/press_releases/chatbase-reaches-10m-arr-as-a-profitable-challenger-to-sierra-decagon-and-fin/article_ea903107-b04c-55a9-a12d-810797b1f35b.html`). **Inference:** a cost position, not a defence.
- **Service depth at high prices.** AEO Engine earns $192k MRR from 62 customers, about $3,100 each a month (**Documented**, arithmetic mine). **Inference:** an agency, fork 05's territory.
- **Data the acquirer had.** Cal AI gains MyFitnessPal's database of about 20 million foods (TechCrunch, **Documented**). **Inference:** the team brought distribution, the incumbent the data.

No precedent found claims a proprietary model, a regulated-vertical certification or an on-premise deployment as its moat. Searched: "bootstrapped AI on-premise MRR", "self-hosted AI SaaS revenue solo". The open-source rows above are the nearest.

## Died, declined or absorbed

| Case | What happened | Date | Statement kind |
|---|---|---|---|
| Conductor (YC S24) | Mac app and cloud running Claude Code, Codex, Cursor and OpenCode agents in parallel, each in an isolated copy, with PRs. Joined Meta; sign-ups stopped 4 Nov 2026, Cloud shut 20 Nov 2026, Mac app winds down early 2027, subscribers refunded. Claims "more than 100,000 builders"; no revenue or reason given (`https://unite.ai/conductor-joins-meta-and-will-shut-down-its-coding-agent-cloud`) | 4–20 Nov 2026 | Unverified (secondary press); user count self-reported |
| Terragon | Cloud orchestrator for Claude Code, Codex, Amp and Gemini agents (sandboxes, branch-and-PR automation, MCP server, Slack/GitHub) shut down; released as "an open-source snapshot of Terragon at the time of shutdown", no reason given (`https://github.com/terragon-labs/terragon-oss`) | snapshot dated 16 Jan 2026 | Documented |
| Filomena | A solo developer's local harness running several Claude Code agents from one terminal, archived June 2026. Causes given: "On June 15 2026 the subscription stopped subsidizing agents. The `claude -p` command, the Agent SDK, and third-party apps built on it moved to a separate metered credit pool", while "Interactive Claude Code stayed on the subscription". and Claude Code shipping Agent View, Subagents, Agent Teams and Workflows natively. No revenue given (`https://dev.to/bfxavier/the-billing-bet-that-killed-my-coding-agent-harness-17a9`) | Jun 2026 | Unverified (self-reported); the billing change is not checked against an Anthropic source |
| Plandex | Terminal coding agent (15.4k stars) wound down its managed cloud "after the founder took an engineering role at Promptfoo"; shut off 7 Nov 2025; MIT self-hosted version in maintenance mode (`https://dev.to/jovan_chan_9500711396d4e6/plandex-v2-review-2026-cloud-shut-down-self-hosted-survives-is-the-terminal-agent-still-worth-11pp`) | Oct–Nov 2025 | Unverified (secondary; the article does not link the announcement) |
| Supermaven | AI code-completion start-up joined Cursor (Anysphere), price undisclosed; Cursor wrote that "the Supermaven plugin will remain maintained, though Cursor will be the core focus" (`https://cursor.com/blog/supermaven`, `https://techcrunch.com/2024/11/12/anysphere-acquires-supermaven-to-beef-up-cursor`) | 12 Nov 2024 | Documented |
| Base44 | Absorbed by Wix | Jun 2025 | Documented |
| Cal AI | Absorbed by MyFitnessPal | Mar 2026 | Documented |
| SEOBot | Monthly revenue down about 66% from the highest month in the window (Jan 2026) to Oct 2026 | 2026 | Documented (payment-synced) |
| Rezi | Monthly revenue down about 21% from the window's high (Apr 2026) to Oct 2026 | 2026 | Documented (payment-synced) |
| Marblism | Founder killed an "AI Engineer" product at about $250k ARR and "pivoted Marblism to AI employees after misjudging their users" (`https://www.wearefounders.uk/from-250k-arr-to-zero-why-marblism-killed-its-hit-ai-product-to-chase-a-bigger-vision/`) | article of 6 Apr 2025 | Unverified (secondary) |
| Formula Bot; Vid.AI; Based Labs AI; an unnamed $450k MRR image app | Listed for sale by their owners (`https://trustmrr.com/category/ai`; Formula Bot on Acquire.com via the 2023 newsletter above) | Formula Bot 2023; the others on the day | Documented (TrustMRR listings); Unverified (Formula Bot) |

- **Inference:** the absorptions are this set's visible "wins", and they are exits, not durable small businesses: Base44's and Cal AI's growth was worth more inside a platform.
- **Inference:** the declines show only because TrustMRR keeps a 12-month history; from one snapshot, SEOBot and Rezi look steady. Most press figures above are single snapshots.
- **Inference:** the four coding-agent orchestration cases matter most to this repository. Conductor, Terragon, Filomena and Plandex each built in or next to DevScene's category: agents run in the background, in parallel or in the cloud, opening pull requests. All four closed or retreated to open source between November 2025 and November 2026. One of them, Conductor, was YC-funded; the funding of the others is not stated. Only Filomena's author gives a cause: metered billing for headless and Agent SDK use, and native vendor features. The others give none, so this is a pattern in timing, not a shown cause.
- **Inference:** a for-sale listing says little on this site. Over 3,000 of TrustMRR's 15,000+ listings are for sale, and 9 of the top 30 AI-category cards were marked "For Sale" on the day.

## Patterns across the precedents

All **Inference**, from the tables above, over the 18 named precedents in the two tables and the 12 rows of the failure table:

1. **Two shapes recur.** (a) A consumer or prosumer tool riding a new model capability (8 rows), self-serve at $15–50 a month. (b) A self-serve B2B tool for founders, marketers, SEOs or SMB support, at $15–$500 a month (11 rows). The high-ticket B2B row (AEO Engine) is a service.
2. **Marketing and growth tools are the largest group in the B2B rows** (6 of 11). This is partly a sampling artefact (page 2 is an ad-tech slice; the AI category page sorts by all-time revenue), so confidence that marketing tools beat developer tools is low.
3. **Distribution is the stated channel in all 8 cases that state one.** No source among those found names code quality or depth as the cause.
4. **Fast rises can fall fast.** Of the fast rows, two fell visibly (SiteGPT, SEOBot), and three are still rising in the 12 months shown (Postiz, Advanced GSC MCP, AEO Engine). A fast start is no evidence of a lasting one.
5. **Past about $1M ARR, "solo" usually means a founder plus 5–30 people** (5 of 7 such rows with a headcount: Chatbase 26, Submagic 13–14, Base44 8, Arcads 8, Cal AI 7). The exception is Postiz, the largest payment-synced row, still described as one person in July 2026 (secondary). Photo AI is the other one-person row at that scale, on self-reported figures.
6. **Selling to AI agents is a new channel, with two cases.** Advanced GSC MCP earns about $4.9k a month as an MCP server alone (Documented). Postiz's link is Inference (ship date unknown). Both sell a service agents call, not an agent framework.
7. **No precedent found sells an autonomous coding harness, a RAG library or a self-hosted video-understanding service with published revenue.** Four coding-agent orchestrators closed or retreated in the year to November 2026. Submagic, the nearest video product, is a hosted creator tool. Searched: "Claude Code harness revenue", "self-hosted RAG MRR", "video understanding API bootstrapped revenue".

## Open questions

- **What does the unpublished middle look like, and is the AI-over-non-AI gap real?** Both rest on three hand-judged pages (30 listings at $1k+). A full count of TrustMRR's 4,888 AI listings and its developer-tool listings, via its API, would settle them.
- **What exactly did Anthropic change on 15 June 2026?** The only source is one developer's post. The pricing and terms pages for headless `claude -p` and the Agent SDK set the running cost of any product built on them, DevScene's included.
- **Is selling to agents durable?** Two precedents under a year old; re-check in 6–12 months.
- **Why did Terragon and Conductor close their clouds?** Price, vendor competition, sandbox costs, an acqui-hire, or the founders' choice. Their founders could settle whether the cause applies to DevScene's niche.
- **Can the maintainer reach any of these buyers?** Every stated channel was one the founder already had; that is a fact about the maintainer, not a web question.

## Fork verdict

Small teams do earn real money from AI products. The strongest evidence is payment-synced: Postiz, Rezi, AEO Engine, SEOBot and Advanced GSC MCP on TrustMRR, Chatbase on Stripe's page, and Cal AI and Base44 through their acquirers. The record is survivor-biased. On three slices of a verified listing, about half of AI products earn nothing and four in five earn under $1,000 a month. About one in six earns $1,000 or more, the range the €1,500 target sits in. That beats the non-AI listings on the same pages (about one in sixteen), on a small, hand-judged sample. The precedents with published revenue are mostly consumer and prosumer tools riding a new model capability, and self-serve tools sold to other small businesses. In the 8 cases that state a channel, it is always distribution, never code depth. Past about $1M ARR, "solo" usually means a founder plus 5–30 staff (Postiz is the exception), and several products were absorbed or took funding. No precedent with published revenue sells what the maintainer has built. The four nearest, coding-agent orchestrators Conductor, Terragon, Filomena and Plandex, all closed or retreated between November 2025 and November 2026. The one that gave a cause named the vendor's metered billing for headless use and its native features. I am fairly sure of the overall shape and of the coding-harness record. I am less sure of the marketing-over-developer-tools split and of any single figure outside TrustMRR, most of which are self-reported.

## Review response

- MF1 — Applied. The base-rate table now compares AI and non-AI on the same three pages (non-AI page 2 counted by hand). It states that AI listings earn $1k+ more often (18% against 6%), labels the result Inference with n, and names the two cards that decide the top bucket.
- MF2 — Applied. The swing claim is dropped. September is noted as about a week of data. The pass-through point now rests on the product's nature, labelled Inference, and says no source gives a margin.
- SF1 — Applied. The shares are labelled Inference, per-page AI counts and the page-2 range (28–35) are printed, and every $10k+ listing is named.
- SF2 — Applied. The method section gives TrustMRR's marketplace purpose and its "over 3,000" for-sale listings. The $450k-for-sale inference is replaced by a note that for-sale is common (9 of the top 30 AI cards).
- SF3 — Applied. Every TrustMRR high is now "highest month in the window", with SEOBot's caveat stated. The "cannot edit" claim is removed, and key expiry is noted.
- SF4 — Applied after fetching all three sources. Conductor, Filomena and Plandex are added to the failure table with their statement kinds. The 15 Jun 2026 billing change is quoted from the developer's post and marked as not checked against an Anthropic source, because searching was unavailable. The inference, pattern 7 and the verdict are revised.
- SF5 — Applied. Fetched the YC page: Spring 2026, team 7, Paris, "$2.5M ARR" self-reported. Added to the funded-phase inference as a confirmed case.
- SF6 — Applied. Found and fetched the 16 May 2025 Latka interview, which states $6M ARR, about 4,000 customers and five people, and cited it.
- SF7 — Applied. Postiz's team is cited ("still a one-person company", 2 Jul 2026, secondary). Postiz is named as the exception in pattern 5 and in the verdict.
- SF8 — Applied. The agent-channel link is labelled Inference, and the ship date is stated as unknown ("early 2026"). The note on case-study MRR against TrustMRR monthly revenue is added.
- SF9 — Applied. Fetched the newsletter (20 Sep 2023). The for-sale listing now comes first, its conflicting revenue figures are noted, and the date in the failure table is fixed.
- SF10 — Applied. Each pattern now gives its counts and "in the cases found". The fast-fall pattern gives 2 of 5. Confidence in marketing over developer tools is lowered, with the sampling cause stated.
- SF11 — Applied. The opening points to fork 08 for fit and lists fork 07 as buyer-side demand.
- NtH1 — Applied. The provider list is taken from llms.txt.
- NtH2 — Applied.
- NtH3 — Applied. The $266k all-time figure is added and the framing softened.
- NtH4 — Applied (fetched: 6 Apr 2025).
- NtH5 — Applied. The $25M retention is Documented (TechCrunch). The $200M ARR inside Wix comes from SaaStr's headline, marked Unverified.
- NtH6 — Applied (fetched: "30 minutes after"; the $9M title against the $10M body is noted).
- NtH7 — Applied (fetched Cursor's wording). The unsourced wind-down is dropped.
- NtH8 — Applied. Removed the two Indie Hackers title-only failure rows, the unchecked Carta paragraph (403 for the reviewer; I had it from a search summary only), the PDF.ai row and two channel rows not tied to a first sale. The body is about 4,200 words with URLs.
