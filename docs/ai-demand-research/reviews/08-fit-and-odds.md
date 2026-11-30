# Review — 08-fit-and-odds.md
verdict: FAIL
Checks run 2026-11-29: 0 searches (budget exhausted). 14 curl fetches, all HTTP 200: `code.claude.com/docs/en/{headless,costs,agent-sdk/overview,approvals-setup,approvals,claude-ship,pr-steward,code-review}.md`, `code.claude.com/docs/llms.txt`, support articles 12429409 and 11145838, `claude.com/pricing`, and `raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md`, with 13 web claims checked. 31 fork citations checked against forks 01–07 and 13 against SIL / SIL-12. Every `## Review response` in 01–07 read for caveats that were applied in part, not applied or left Unverified.

## Must Fix

1. **The "96%" is misread.** The claim is "Fork 07 shows consumer money going 96% through general assistants" (`08:52`). Fork 07 says "96% **use** a general assistant" (`07-demand-side.md:93`), which is a usage share. The only spend share in the forks is ChatGPT's "about 70% of 2025 spend" (`03` verdict). Change it to "96% of US AI users use a general assistant (`07 → §1`)", or cite 03's spend share.
2. **Terragon is counted twice.** The file says "four orchestrators … Conductor, Terragon, Filomena and Plandex … Two more are in SIL (SIL → §4.1)" (`08:49`). SIL §4.1 names only Vibe Kanban (`scene-integration-layer-research/README.md:119`). SIL-12's "two orchestration products over Claude Code shut in 2026" are Terragon and Vibe Kanban (`10-market-demand.md:130-132`), and Terragon is already one of fork 04's four. Change to "one more, Vibe Kanban, shut for lack of a business model (SIL → §4.1)", which makes five in all.
3. **PR Steward is described wrongly.** The file says "PR Steward and Claude Approvals are policy checks that 'can block a merge'" (`08:50`). The PR Steward page describes "an agent that … pushes commits to address review feedback, and attempts to fix failing checks and resolve merge conflicts" (`code.claude.com/docs/en/pr-steward.md`). Only Approvals is a policy check that "can block a merge" (`approvals-setup.md`). Describe each one separately, and cite `claude-ship.md` for the three together.

## Should Fix

1. **P3 and P4 reuse SIL-12's cells without saying so.**
   - P3's (a) at 30–50 / 45–65 and (c) at 24 months, 16–30, are exactly SIL-12's C3 (services + training) cells (`12-revenue-odds.md:219-221`). P4 copies R3 in all four cells (`12:80-82`).
   - The P3 reasoning is labelled "slightly above R1", but two of its three points pull down: the price ceiling, and the 10–12% of SMBs skipping outside help. The net upward step is never argued.
   - It also conflicts with the file's own §2 reading that generic agent and automation supply "has caught up" (`08:59`). P3's offer ("a RAG or agent over your documents") and its Malt and Upwork bids sit in that oversupplied segment, and P3 gives up R1's authorship moat.
   - Fix: state that the cells start from C3 and R3, give the adjustment for each factor, or set P3 at or below R1 (40–60 / 14–26).
2. **P14's (a) cells have no stated anchor.** "(a) is fair" (`08:127`) gives no number. Fork 04's base rate has 52% of listed AI products above $0 MRR (`04-small-team-precedents.md:25-26`, 47 of 97 at $0). P14 sits at 15–30% at 24 months, below P15 (20–35). Its stop rule (10 subscribers by month 4) implies that one subscriber is the expected case. Fix: anchor (a) on the 52%, and state the discount for self-selection and reach, or explain why P14 is below P6 and P15.
3. **The P1 claims are internally inconsistent, and they leave out what Anthropic's agents do not cover.**
   - `08:167` says R4 and R9 "should be read at or below their low ends" (6 and 7). P1's own (a) at 24 months is 4–12, which tops out well above both low ends.
   - "Since then" and "new evidence … has partly come true" (`08:50`, `08:132`) date Claude Ship after SIL-12. The pages carry no date, and SIL-12 was written the same day. Label the timing Unverified.
   - The fetched pages state limits that bear directly on the P1 test question. Claude Ship is "for organizations on Team and Enterprise plans". "PR Steward and Claude Approvals are in public beta". None of the three agents is available with ZDR, HIPAA or CMEK. Approvals runs on github.com only. (Sources: `claude-ship.md`, `approvals.md` → `### Availability`, `pr-steward.md` → `### Availability`.)
   - Carry these limits into P1's row and into OQ4. Pro/Max users, non-GitHub hosts and ZDR or regulated organisations are where a self-run layer would differ.
4. **Pockets are missing, against the brief's "for each demand pocket the forks found".**
   - Fork 07's #9 (IT, HR and data in systems of record) and #10 (sales research, CRM) have no row (`07-demand-side.md:196-197`).
   - Fork 05's "Fractional AI lead" pocket ($7.8k–13k a month, Unverified, `05 → §6`) is absent. It is a one-person income shape.
   - Marketing, SEO and AEO tools are also absent. They are fork 04's largest group of small-team B2B precedents (6 of 11: SEOBot, GojiberryAI, Advanced GSC MCP, AEO Engine; `04 → ## Patterns`, 2).
   - Give each a row with the same scrutiny. A "served by incumbents" or "I" call is fine, but it must be shown, not omitted.
5. **P4 lists precedents that are not small teams earning in the pocket, and one is miscited.**
   - NobleProg is a training company, not a team of 1–20.
   - ClaudeLog publishes "no prices" (`scene-integration-layer-research/08-services-setup.md:34`).
   - Builder Methods publishes no seat count (SIL-12 R3 gap).
   - Builder Methods is in SIL §4.1, not §4.2 (`README.md:119`).
   - Mark the column "priced offers, earnings unpublished" and fix the cite.
6. **The "no precedent started without an audience" claim overreaches.** The file says "No precedent in either research started from 2 stars without an audience (`04`; …)" (`08:168`). Fork 04 says only that the 8 of 18 precedents with a stated channel all had distribution first, and that "the other 10 state no channel" (`04:90`). Scope it to "in the 8 cases that state a channel".
7. **The SDK rule is applied to R9 by mistake.** `08:158` groups SIL-12's R9 with products where "customers pay API rates directly". R9 is a push-only dashboard that "hold[s] no credential, code or prompt" and runs no Claude Code (`README.md:143`), so the Agent SDK login rule does not bind it. Limit the bullet to R10 and to P1 products that run Claude Code for customers.
8. **Length and verdict exceed the brief.** `wc -w` gives 4,828 words against "about 2 000 – 4 000". The verdict runs to about 12 sentences against the brief's 3–8. Trim §4's table prose and the "Against the scene-integration odds" bullets, and cut the verdict to 8 sentences.

## Nice to Have

1. **"Independently" overstates.** "Forks 02, 06 and 07 independently reach 'stated far above paid'" (`08:56`), but 02 and 07 both rest on Menlo's 4%-of-spend / 19%-of-tokens figure (`02:147`, `07:144`). Drop "independently", or name 06's BARC/Veeam data as the independent leg.
2. **The 70% figures are conflated.** `08:63` says "lack of expertise first (about 70% in both Eurostat and Thryv)". Thryv's 70% is "need more training" (`07:84`), not a ranked barrier. Fork 02 keeps Eurostat Unverified, and the method notes this (`08:10`) but `08:63` does not repeat it. Word it as in 07, "lack of expertise or training", and mark the Eurostat figure.
3. **Several fork caveats are dropped.**
   - SIL-12's "CI restores included" for the 596 downloads (`08:29`).
   - Advanced GSC MCP's payment key expired on 18 Nov 2026 (`04:66`), so November is incomplete (`08:94`, `08:127`).
   - ChartMogul's "small AI sample, bucket sizes not stated" (`06 → §5`) is missing where the file calls it "the one measured defence" (`08:69`).
   - Fork 04 says its four closures are "a pattern in timing, not a shown cause", and Conductor was a Meta acqui-hire. "Keeps dying" (`08:51`) reads as cause.
4. **The billing finding can be firmer with what the pages already say.**
   - `claude.com/pricing` says Claude Code "shares the same usage limits as the rest of your plan, so your work in the terminal and your chats draw from one pool".
   - The Claude Code changelog 2.1.323 has "Improved the Fable limit message in `-p`, SDK, IDE and cloud sessions". That entry puts `-p` and SDK sessions under plan limits.
   - `claude-ship.md` says Anthropic's own PR agents bill usage credits "separately from your plan's included usage". That is the one documented separate meter, and it applies to Anthropic's agents, not to `claude -p`.
   - The method says "seven Anthropic pages", but eight are cited (with `llms.txt`).

Verified as stated:
- **Anthropic pages:**
  - headless "bare mode doesn't use your subscription login" and `ANTHROPIC_API_KEY` for `--bare`;
  - costs "Claude Pro, Max, and Ultra subscribers have usage included in their subscription", "draws from each member's seat allowance", and the usage-credit, automation, subagent and scheduled-task warnings;
  - support 12429409 "Usage credits apply to both Claude conversations and Claude Code terminal usage", with no headless, SDK or June mention;
  - support 11145838 and pricing contain no "claude -p", "Agent SDK" or separate pool (counted: 0 hits);
  - the Agent SDK "Unless previously approved, … does not allow third party developers to offer claude.ai login or rate limits" quote is exact;
  - approvals-setup "can block a merge", "Claude can approve where the policy allows it", "usage credits", "observe mode is billed";
  - llms.txt Code Review "For Team and Enterprise plans";
  - the changelog carries no entry moving `-p` or the SDK to a separate pool (grep for subscription, credit and `-p` billing).
- **Forks 01–07:**
  - 07 §2 Gartner +38%/+2%/4% (Unverified, carried);
  - 07 OQ2;
  - 07 #16 85% vendor surveys;
  - 07 §1 Adobe 25%;
  - 07 §5 34% household and Clio 71–75% (Unverified);
  - 07 §3 Malt +380%, n8n 14x, RAG 30%, Upwork +329% and Fiverr +278% (Unverified);
  - 07 §4 $34.0B / 70%;
  - 07 §2 4% / 19% and Azure +500%;
  - 07 §1 Romanian notices mostly equipment;
  - 04 patterns 3, 6 and 7;
  - 04 four closures and dates;
  - 04 Comp AI $34M;
  - 04 Chatbase $10M / 26 staff;
  - 04 SiteGPT (Unverified);
  - 04 Submagic $8M / 13–14 (Unverified);
  - 04 AEO Engine $192k / 62 (payment-synced);
  - 04 GSC MCP $4.9k in about 4 months;
  - 04 base rate 18% (Inference);
  - 04 "fast start dates the opportunity";
  - 04 Filomena quote, exact;
  - 03 RevenueCat 17% / 4.6%;
  - 03 OQ1 and the VAT OQ;
  - 05 §1.1 and §2 Accenture, DeployCo, Ode "mid-sized companies";
  - 05 §3.1 Upwork scrape (Unverified);
  - 05 §3.2 $15–35;
  - 05 §4.1 Romania 5.2%;
  - 05 §4.2 10–12%;
  - 05 §4.3 $49–800;
  - 05 §6 $10k–50k;
  - 05 verdict "audience first";
  - 06 §2 Aleph Alpha;
  - 06 §4 labs hold chat;
  - 06 §5 and §7 ChartMogul GRR 70% above $250 and under-$50 loss;
  - 02 §7 Mistral (Unverified) and AI-content marking 2 Dec 2026;
  - 02 OQ that no source sizes self-hosted video;
  - 02 §9 sovereignty "does not create" a deal;
  - 01 §4 Sierra $400M+.
- **SIL and SIL-12:**
  - SIL-12 S1 at 60 h / 35 h reach;
  - S0 at about a third (verdict);
  - R1 at 40–60 / 14–26;
  - R4 at 6–15 and R9 at 7–15;
  - the OQ5 quote, exact;
  - C3 as one route with two offers;
  - §5.1 "only route with about even odds";
  - the R4 and R9 tests (96 run records, LOI);
  - R3's workshop;
  - OQ2–OQ4;
  - SIL §3 candidates #1 audit and #2 approvals;
  - SIL §4.3 "ordinary, individual usage";
  - SIL §4.4 "only for its own layer";
  - SIL §2 GraphScene "probably small to none".
- **Review-response caveats carried:** 02 NtH5 Eurostat, 05 MF3 Fractional AI date, 03 SF5 and SF11 Photo AI and Verge, 07's 403 sources, 07 NtH3 Malt base year, and 04 SF4 billing (answered in §4).
- **Odds and framing:** every odds cell is labelled Inference (`08:99`, `08:188`), and no job-search framing appears.
