# Scene integration layer research — Hosting reconsidered

**Who reads this:** the maintainer, deciding whether the 2026-11-24 "no hosted products" decision should stand now that R3.3 reopens it, and the synthesis that weighs this fork against forks 06 and 08–11. **It owns:** every hosted offering the fully built suite could have (R3.1), including those the decision named; what customers of comparable tools pay for hosting; what each offering costs and risks a solo maintainer based in Romania; Anthropic's terms for a hosted product that calls Claude or launches Claude Code; which hosted shapes keep that load smallest; whether hosting is plausibly "the one thing that earns". **It does not own:** licence mechanics (forks 04, 11), the free / paid line across packages (fork 06), services (fork 08), acquisition (fork 09) or demand (fork 10). It builds on fork 03 → `### 1.1 Who earns from hosting, and so does not transfer`.

## How this was researched

Supervised session, 2026-11-29; every web source was retrieved on **2026-11-29**. Route: the brief, issue #497, the synthesis, forks 03, 04 and 06, `docs/paid-team-layer-research.md` (PTL), `docs/remote-execution.md`, `docs/team-accounts-research.md`, and the Studio repository's `research/product-startup-research/10-recommendation.md` on `dev` (read with `gh api`, cited as Studio 10). Then vendor pricing pages, SEC filings, Anthropic's legal and docs pages, the GDPR text (gdpr-info.eu) and law-firm summaries of the PLD, CRA and NIS2. Failed: Hetzner's price-adjustment page (404), OpenHands' Pro-subscription doc (404), EUR-Lex (not fetched). Searched with no usable result: Langfuse's cloud / self-host revenue split; an EU insurance quote for a small SaaS; Hetzner's per-plan list.

Three kinds of statement, as in PTL → `## How this was researched`: **Documented** (a source states it), **Inference** (this fork's conclusion), **Unverified** (only secondary sources, or sources disagree).

---

## 1. What R3.3 changes

PTL → `## Decision` item 1 excluded "hosted runs, … hosted RagScene tier, … hosted tracing, … cloud QA, … hosted agent builder" for cost, legal exposure and accountability. Under R3.3 those reasons are risks, weighed in §4. PTL F2 says "no product may pay for, resell or intermediate Claude usage". The current pages are narrower than that, and §5 takes the rules one by one.

---

## 2. Every hosted offering the built suite could have

"Holds" is what the maintainer's servers would store or see.

| # | Offering | What it does | Holds | Claude in the path? |
|---|---|---|---|---|
| H1 | **Hosted runs** | DevScene's flows on maintainer compute | Customer code, artifacts, a Claude credential, a git token | Launches Claude Code |
| H2 | **Hosted control plane** | Replaces the local watcher: triggers, dispatches `devscene-run.yml` on the customer's Actions, tracks runs | Run metadata, logins; a credential that can dispatch workflows | No |
| H3 | **Team sync for Studio** | Shared board and approvals between installed Studios | Metadata, plus any synced plans and reviews | No |
| H4 | **Hosted TraceScene** | Stores and shows traces of runs and passages | Prompts, tool calls and output, possibly secrets | No |
| H5 | **Hosted run analytics** | Cross-repository and per-member rollups of `run_analytics` and #494's summary | Numbers and logins | No |
| H6 | **Hosted RagScene** | Indexes the customer's docs and code; serves `search_docs` | Docs and source text | Only for embeddings or rerank |
| H7 | **Bridge as a service** | Hosted links between the packages | Union of H4–H6 | As H6 |
| H8 | **Hosted GraphScene store** | A checkpoint store for walks | Walk state, node results, park answers | No |
| H9 | **Licence and entitlement service** | Issues and checks team keys | Account data, seats | No |
| H10 | **Hosted agent builder** (R3.2) | Users compose and run flows on GraphScene in a hosted UI | Flow definitions, plus H1's data when it runs them | Launches Claude Code, or calls the API |
| H11 | **Hosted Cloud QA** | Maintainer-run browsers test the customer's preview deployment | Preview URLs, test-user credentials, screenshots | Launches Claude Code |
| H12 | **Hosted remote-only Studio** | Studio as a web app for teammates with no local setup | A GitHub App credential, the artifacts it renders, budgets | No (dispatches runs) |

Two of these need a note:
- **Cloud QA as the roadmap defines it is not hosted.** The roadmap reads: "QA runs against a preview-deployment URL with a headless browser inside the job, credentials come from CI secrets" (`ROADMAP.md:123`, Documented). H11 is the hosted variant the decision named.
- **H12 is Studio's D7.** Studio 10 describes it as "Hosted remote-only, later: … adds a GitHub App, a BFF, server-side budgets, a privacy policy and incident response (≈ 8.5 O-d + operations …)". It recommends "Desktop shell only in v1. Revisit hosted once no-local-setup users are real" (Studio 10, line 250, Documented).

---

## 3. What customers of comparable tools pay for hosting

### 3.1 Prices

Documented from each vendor's pricing page unless marked.

| Product | Free | Paid entry | Higher | Shape |
|---|---|---|---|---|
| LangSmith (https://www.langchain.com/pricing) | $0 / seat, 5k traces | Plus $39 / seat / month | Enterprise: "Cloud, Hybrid, or Self-Hosted" | Hosted tracing, evals, deployment |
| Langfuse Cloud (https://langfuse.com/pricing) | 50k units | Core $29 / month | Pro $199; Teams add-on $300; Enterprise $2,499 / month | Hosted tracing on AWS, in US, EU or Japan regions (https://langfuse.com/security/data-regions); self-host free |
| Temporal Cloud (https://temporal.io/pricing) | $0 minimum | Business: greater of $500 / month or 10% of usage | Annual commit | Hosted state service; customer runs the workers |
| Prefect Cloud (https://www.prefect.io/pricing) | 2 users | Starter $100 / month, 3 users, "Bring your own compute" | Team $100 / user (4–8 users) | Hosted orchestration |
| Dagster+ (https://dagster.io/pricing) | — | Solo $10; Starter $100 / month, 3 users | Pro: sales | Hybrid has "no compute charge" |
| Buildkite (https://buildkite.com/pricing) | 5 users | Pro $30 / active user; 10 self-hosted agents, then $3.50 / agent | Enterprise, 30-user minimum | Hosted CI control plane; self-hosted agents, or hosted agents per vCPU minute |
| Context7 (https://context7.com/plans) | $0, public repos | Pro $10 / seat / month: private repositories, team collaboration | Enterprise from $30 / user | Hosted docs retrieval for agents |
| Devin (https://devin.ai/pricing) | Light quota | Pro $20 / month | Teams "$80/month" as stated, up to 100 users | Hosted coding agent; extra usage at API pricing |
| Cursor (https://cursor.com/pricing) | Free | Premium $30 (cloud agents from here) | Teams "$30+/user/month" | Third-party models at API list price |
| GitHub Copilot (https://github.com/features/copilot/plans) | No cloud agent | Pro $10 / user / month, cloud agent included | Pro+ $39, Max $100; Business and Enterprise not listed on that page | The agent's environment can be "a GitHub Actions runner", drawing on the account's Actions allowance (https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-coding-agent) |
| OpenHands Cloud (https://www.openhands.dev/blog/bring-your-own-llm-is-now-available-to-all-openhands-cloud-users) | BYOK tier free, "limited to 1 user", since 2025-11-04 | — | Teams $500 / month, 10 users, BYOK (https://openhands.dev/pricing) | Hosted agent on the user's own LLM key. A $20 Pro plan is reported, but its doc returned 404 (**Unverified**) |
| Claude Managed Agents (https://claude.com/blog/claude-managed-agents) | — | Token rates plus $0.08 per session-hour | Custom (secondary) | Anthropic hosts the agent loop and sandbox |
| Agent builders | — | n8n Cloud €20–€50; Dify Cloud $590–$1,590 / workspace / year; LangSmith Fleet "Model costs are included" | — | Fork 06 → `### 5.3` (Documented there) |

**Inference:**
- Hosted orchestration, observability and retrieval sell at $10–$100 a month for a small team, or $10–$39 a seat.
- Hosted coding agents sell seats at $10–$80 and pass model usage through. OpenHands shows that the bring-your-own-key shape exists as a hosted product.
- The agent band competes with Anthropic (Managed Agents) and with GitHub (Copilot's agent on Actions).

### 3.2 Revenue from hosting

Filings give a split only for large vendors:

| Vendor | Hosted share | Source |
|---|---|---|
| MongoDB | Atlas-related revenue $1,807.9M of $2,463.8M in fiscal 2026, about 73% | SEC 8-K, https://www.sec.gov/Archives/edgar/data/1441816/000162828026013199/mdb-13126xex991xrelease.htm (Documented; the share is this fork's arithmetic) |
| Confluent | Confluent Cloud 56% of 2025 subscription revenue | 10-K, https://www.sec.gov/Archives/edgar/data/1699838/000169983826000006/cflt-20251231.htm (Documented) |
| Elastic | Elastic Cloud about 46% | Fork 03 → `### 2.1` (Documented there) |
| GitLab (the counter-case) | About 70% from self-managed customers | Earnings transcript, https://www.fool.com/earnings/call-transcripts/2026/03/03/gitlab-gtlb-q4-2026-earnings-call-transcript/ (**Unverified**) |

No split is published for Temporal, Prefect, Dagster, LangSmith, Langfuse or Sentry (searched).

### 3.3 Small hosted open-source businesses

- **Healthchecks.io.** "Still a one-man business", with 652 paying customers and $14,043 MRR in July 2024. It has been the maintainer's only income since 2022, worked "part-time", and runs on Hetzner (https://blog.healthchecks.io/2024/07/running-one-man-saas-9-years-in/, Documented, self-reported). It is operated by SIA Monkey See Monkey Do (https://healthchecks.io/about); SIA is a Latvian company form (Inference).
- **Plausible.** A "bootstrapped team of four", at $1M ARR on 2022-06-02 with "7,000+ paying subscribers". It is AGPL, free to self-host, and "exclusively uses EU-owned cloud infrastructure" (https://plausible.io/blog/open-source-saas, Documented, self-reported).

**Inference:**
- Two self-selected cases show that a solo or tiny EU team *can* live on hosting open-source software. They do not show how often it works.
- Fork 03 → `### 4.1` documents one self-run licence business of the same scale, Sidekiq. Two hosted cases against one licence case are too few to rank the routes.
- Both hosted cases hold **narrow, low-sensitivity data** (cron pings, privacy-light page counts), and neither executes customer code.

---

## 4. What it costs and risks a solo maintainer in Romania

### 4.1 Infrastructure

- **Metadata services (H2, H5, H9, and H3 when it syncs metadata only).** Hetzner lists shared-vCPU servers from €5.49 a month and dedicated vCPU from €36.99, excluding VAT, in Germany and Finland (https://www.hetzner.com/cloud/, Documented). Prices rose on 2026-06-15 (**Unverified**, secondary trackers). **Inference:** tens of euros a month, with backups and failover.
- **Hosted execution (H1, H10, H11).** One heavy user's 360 runner-hours cost about $112–130 a month on a GitHub 2-core runner, or €8.49 flat on a self-hosted Hetzner CX33 (`docs/remote-execution.md` → `## 10. What it costs`, carried from 2026-09-24). **Inference:** compute per customer is cheap, but it is capacity bought ahead of demand and isolated per run. Managed Agents' $0.08 per session-hour comes to $28.80 for those 360 hours. That bounds the markup a host can put on runtime. It does not bound what a customer would pay for DevScene's flow on top (Inference).
- **Stores (H4, H6, H7, H8).** These grow with every run. LangSmith and Langfuse meter traces or units, which marks storage as their cost driver (Inference from §3.1).

### 4.2 GDPR

- **Role.** In B2B hosting the customer is the controller and the maintainer the processor. Anthropic's own DPA uses the same split: "Customer is the controller and Anthropic is Customer's processor" (https://www.anthropic.com/legal/data-processing-addendum §B.1, Documented). Every offering holds some personal data, logins at least (Inference).
- **Duties.** These are an Art. 28(3) contract, prior authorisation of sub-processors (Art. 28(2)), and notice to the controller "without undue delay" of a breach (Art. 33(2)) (https://gdpr-info.eu/art-28-gdpr/, https://gdpr-info.eu/art-33-gdpr/, Documented).
- **Liability: narrower for a processor, but not small** (https://gdpr-info.eu/art-82-gdpr/, Documented):
  - a processor is liable "only where it has not complied with obligations … specifically directed to processors or where it has acted outside or contrary to lawful instructions" (Art. 82(2));
  - it is exempt only "if it proves that it is not in any way responsible" (Art. 82(3));
  - where several parties are responsible for the same damage, "each controller or processor shall be held liable for the entire damage" (Art. 82(4)).

  **Inference:** the burden of proof sits on the maintainer, and joint liability can put a whole claim on one person.
- **Encryption helps.** Data subjects need not be told of a breach when the data was made unintelligible; encryption is the example given (Art. 34(3)(a), https://gdpr-info.eu/art-34-gdpr/, Documented). The authority must still be notified unless the breach is unlikely to be a risk (Art. 33(1)).
- **Residency.**
  - EU infrastructure means the maintainer makes no transfer of their own.
  - If the service itself calls Claude (H6, or H10 on the API), Anthropic becomes a sub-processor under the DPA's 2021 SCCs, Modules 2 and 3 (Documented, same DPA). Its Data Privacy Framework status is disputed (**Unverified**).
  - With the customer's own key, Anthropic is the customer's processor instead (Inference).

### 4.3 Security, support and assurance

- **Breach.**
  - Code-holding offerings expose every customer at once.
  - A control plane (H2, H12) needs a GitHub App or token able to dispatch workflows in every customer repository (`docs/remote-execution.md` → `## 5. The seam, and what stays open`).
  - `docs/team-accounts-research.md` → G7 shows that a workflow writer can read the run's secrets.
  - **Inference:** stealing that one credential starts agent runs, on the customers' own Claude keys, across all customers.
- **Support.** Temporal prices its tiers by P0 response: 1 business day, 2 business hours, 30 minutes, 15 minutes (https://temporal.io/pricing, Documented). **Inference:** one person can promise best-effort, business-hours email and a status page. That excludes enterprise buyers, and any absence of the maintainer becomes an outage of support. Healthchecks.io shows this works for a narrow service (§3.3).
- **SOC 2.** Both sources below are vendor sources, and neither is independently verified (**Unverified**):
  - Drata gives Type II auditor fees of $12,000–$20,000, "roughly $25,000 to $50,000" all-in for most startups' first year, and 6–12 months for Type II (https://drata.com/blog/soc-2-audit-cost).
  - Probo gives a lower figure of $15,000 in year one for a team under 15 (https://www.probo.com/blog/2025-03-04-what-is-soc2-cost).
- **Insurance.** No EU quote was found. US and UK broker figures are in the low thousands of dollars a year (**Unverified**, https://www.insureon.com/technology-business-insurance/saas-companies/cost). See open question 5.

### 4.4 CRA, PLD and NIS2

- **PLD.** Software is a product "irrespective of the mode of its supply or usage", which law firms read as covering SaaS (Recital 13). A paid service loses the open-source exemption (**Unverified**, https://www.reedsmith.com/en/perspectives/2025/07/eu-product-liability-directive-software-digital-products-cybersecurity; fork 04 → `### 5.1`). Hosting does not escape the PLD.
- **CRA.** "Standalone SaaS offerings generally do not fall within the scope", unless the service is a remote data processing solution that a shipped product needs in order to function (**Unverified**, https://www.heuking.de/en/news-events/newsletter-articles/detail/cyber-resilience-act-aktuelle-entwicklungen-und-neue-orientierungshilfen-fuer-unternehmen.html, https://www.dlapiper.com/en/insights/publications/2026/02/cyber-resilience-act-the-fine-line-between-saas-and-digital-products). **Inference:** a standalone dashboard is likely outside. A service the CLI or Studio depends on (H2, H12, or an online H9) could pull both into scope.
- **NIS2.** Cloud providers are in Annex I, but micro and small enterprises are generally outside it (**Unverified**, https://www.arthurcox.com/knowledge/nis2-sme-guidelines-how-do-they-apply-and-thresholds/). It is not a burden for one person.

### 4.5 The offerings against the risks, plaintext and encrypted

"Encrypted" here means the content is encrypted in the customer's workflow, with a key the maintainer never holds. Temporal works this way (https://docs.temporal.io/evaluate/features/data-encryption, Documented):
- a codec "encrypts those Payloads before they leave your process";
- "The Service stores ciphertext";
- Temporal "doesn't hold or generate your keys";
- a customer-run codec server decrypts for the UI.

The same page says failure messages and stack traces are not encoded by default, and search attributes are "persisted unencoded". All gradings in the table below are Inference.

| # | Variant | Breach harm | GDPR load | Support load | What hosting still sells |
|---|---|---|---|---|---|
| H1 | Plaintext only (the agent must read code) | Highest | Processor of source and credentials | Highest | Zero-setup runs |
| H2 | Metadata | High: dispatch credential | Light | High: runs stall | Watcher-free runs; GitHub already gives most of this (§6) |
| H3 | Metadata, or encrypted artifacts | Low | Light | Moderate | Shared board |
| H4 | Plaintext | High: secrets in output | Heavy | Moderate | Search, evals, dashboards |
| H4 | Encrypted | Low, except unencoded errors and attributes | Lighter (Art. 34(3)(a)) | Moderate, plus key-loss tickets | Retention only: search and evals need plaintext, so the customer's codec server does the work LangSmith and Langfuse sell |
| H5 | Metadata | Low | Light | Low | Cross-repository rollups |
| H6 | Plaintext only: a server-side BM25 or vector index must read the text | High | Heavy | Moderate | Context7's private-repository tier |
| H8 | Plaintext | Moderate; corruption stops runs | Moderate | High | A store the customer need not run |
| H8 | Encrypted | Low | Lighter | High: a store that is down stops every walk; lost keys lose runs | An encrypted blob store, against the customer's own Postgres (fork 04 → `## 5.`) |
| H9 | Metadata | Low | Controller of account data | Low if keys work offline | Key issue |
| H10 | As H1 | Highest | Heavy | Highest | Hosted execution of user flows |
| H11 | Plaintext: browsers need live credentials | High: test credentials, preview access | Moderate | High | Browsers the customer need not run, which the roadmap's in-job shape already avoids |
| H12 | Plaintext unless the browser decrypts | High: a GitHub App across customers | Moderate | High | Zero-install Studio; Studio 10 defers it |

**Inference:** customer-side encryption lowers breach harm for H4 and H8 to near the metadata level, but it removes what the hosted version is paid for.
- Temporal can charge for ciphertext because it runs the orchestration service around the payloads: task queues, timers, retries.
- GraphScene's walker runs in the customer's process, so an encrypted H8 is storage alone. It competes with a database the customer already has, and comes with an uptime duty.
- An encrypted H4 keeps traces but cannot search or evaluate them server-side.
- H6 cannot be encrypted at all.

---

## 5. Anthropic's terms, offering by offering

All Documented: the Claude Code legal page (https://code.claude.com/docs/en/legal-and-compliance), the Agent SDK overview (https://code.claude.com/docs/en/agent-sdk/overview), the Commercial Terms (https://www.anthropic.com/legal/commercial-terms, effective 2025-06-17) and the Consumer Terms (https://www.anthropic.com/legal/consumer-terms, effective 2025-10-08).

1. **Running Claude Code in a product** "(e.g. in hosted sandboxes or other agent infrastructure)" requires three things: the Commercial Terms; an unmodified binary with its authentication methods intact; and that "Customers may not pay for, resell, or intermediate Claude usage on their end users' behalf. Each end user must authenticate with their own Anthropic API key, Claude subscription plan credentials, or 3P inference provider credential."
2. **Developers** "should use API key authentication". Anthropic does not permit them "to route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users", and "developers may not collect, store, or intermediate Claude.ai credentials or session tokens."
3. The page does not prevent "an end user from signing in to the unmodified Claude Code binary with their own Claude subscription, including where a platform hosts Claude Code."
4. **The Agent SDK** falls under the Commercial Terms when it powers products for customers, with no claude.ai login "unless previously approved".
5. **Plan limits** "assume ordinary, individual usage". The Consumer Terms' "You agree that you will not use our Services for any commercial or business purposes" sits in Section 11, "Disclaimer of warranties, limitations of liability, and indemnity", under the subheading "Non-commercial use only". It shares a sentence with the exclusion of liability for lost profit and business.
6. **Direct API use.** The Commercial Terms permit use "to power products and services Customer makes available to its own customers and end users" (§A.1) and forbid reselling "the Services except as expressly approved" (§D.4(a)).

**Applied (Inference):**

| # | Allowed | Ruled out or open |
|---|---|---|
| H1, H10 (Claude Code), H11 | The customer's own API key or cloud credential, configured by the customer and billed to them (rules 1, 2) | The maintainer's key with a markup (rule 1). Storing a customer's `CLAUDE_CODE_OAUTH_TOKEN` for unattended runs sits between rule 3 and rule 2: **lawyer or Anthropic**. Team-scale unattended runs on plans strain rule 5 |
| H10 on the Messages API, H6 with a model call | The maintainer's own key powering the service (rule 6) | — |
| H2, H3, H5, H8, H9, H12 | Everything, as long as the service never handles a Claude credential. Today's GitHub route works this way (`docs/remote-execution.md` → `## 9.`, "The harness is never in the money path.") | — |
| H4 | Everything; the outputs are the customer's (Commercial Terms §B) | — |

**Inference:**
- PTL F2 is too broad. The terms do not forbid hosting, and a hosted product built on the Messages API may bundle tokens.
- What they forbid is the bundled-usage seat model for **anything that runs Claude Code**. That covers every DevScene flow: every unattended run is a `claude -p` session (`docs/remote-execution.md` → `## 9.`).
- So for H1, H10 and H11 the maintainer can charge only for their own layer, never for the usage.

---

## 6. The shapes that keep the load smallest

Three levers keep the load small:
- **Customer-held compute.** Dagster+ Hybrid is the model: "your code never leaves your environment", and the control plane "only manages metadata such as pipeline names, execution status, and run duration" (https://dagster.io/docs/deployment/dagster-plus/hybrid/architecture, Documented). Prefect and Buildkite's self-hosted agents work the same way.
- **Customer-held keys.** This is already true of DevScene's GitHub route.
- **Customer-held content.** Temporal's codec (§4.5).

The hybrid vendors charge for a hosted control plane while the customer pays for compute (prices Documented in §3.1; revenue splits unpublished). For DevScene the case is weaker (Inference):

- **GitHub is already DevScene's control plane.** A run is started, answered, paused and stopped from GitHub alone, by comments and the Run workflow form (`docs/remote-execution.md` → `### Working a run from GitHub alone`). A hosted H2 adds only a watcher-free start, cross-repository views and a shared board, and it takes on the dispatch-credential risk of §4.3.
- **A push-only shape removes that risk.** The customer's own workflow posts metadata to the service, which holds no write access to anyone's repository. That turns H2 into H5, and H3 into a read-only view.
- **H5 is then a hosted form of the paid team rollup, not a convenience over a free feature.**
  - `scripts/run-analytics.sh:1-4` records one run's sessions into `<state_dir>/run_analytics/<branch>/` (Documented). That is per branch, not across repositories or members.
  - Cross-repository and per-member analytics are PTL's paid line (`### The free / paid line`).
  - So a hosted H5 competes with, or delivers, fork 06's self-run paid line. It does not add a second paid line.

---

## 7. Is hosting "the one thing that earns"?

- **For large vendors, often** (§3.2), but not always (GitLab).
- **For tiny teams, it has paid a living in two published cases** (§3.3). That shows it is possible, not that it is more likely than licence revenue; the sample is too small and self-selected to rank the routes (Inference).
- **The hosting buyers pay most for is the hosting one person can least carry.** H1, H10 and H11 are hosted agents, and they have willing payers: Devin, Cursor, Copilot, and OpenHands with bring-your-own-key (§3.1). So their rejection here does not rest on absent demand. It rests on three things:
  - solo-operator risk (§4.3, §4.5): the highest breach harm, credential custody, runs around the clock;
  - Anthropic's rule against earning on usage (§5);
  - competing with Anthropic's and GitHub's own hosted agents.
- **H4 and H6 have priced precedents:** LangSmith and Langfuse for tracing, Context7 at $10 a seat for private repositories. In plaintext they carry the heavy rows of §4.5. Encrypted, H4 loses its paid features and H6 cannot exist (§4.5).
- **A solo entrant would meet a well-funded incumbent in tracing.** Langfuse, the nearest EU tracing vendor, runs on AWS rather than EU-owned infrastructure (§3.1), is free to self-host, and has joined ClickHouse (https://langfuse.com/blog/announcing-acquisition, "Langfuse joins ClickHouse", Documented).
- **H8 is storage alone, even encrypted** (§4.5). **H12** is a hosted control plane with a UI, and Studio's own research defers it until users without a local setup exist (Studio 10, D7).
- **Only H5, and a read-only H3, match the profile of the solo precedents:** a narrow job, derived numbers, no credential. Whether teams would pay for it is unevidenced; fork 10 owns demand.

**Conclusion (Inference, moderate confidence):**
- Hosting is not plausibly "the one thing that earns" for one person, in any shape that holds code or credentials.
- The 2026-11-24 reasons hold, now as weighed risks, for H1, H4, H6, H7, H8, H10, H11 and H12.
- Customer-side encryption does not rescue H4 or H8, because it removes what they would be paid for.
- The reasons do not hold as vetoes for a push-only H5. That is the one hosted shape worth a bounded test.

---

## 8. The smallest viable hosted offer

All Inference.

- **What.** A hosted dashboard of run analytics across repositories and members: tokens, cost, duration, findings by severity, user-review cost, parks and stalls. It is the hosted delivery of PTL's paid combined analytics, so it must be priced and placed within fork 06's line, not beside it.
- **Data path.** The customer's `devscene-run.yml` `deliver` job (`docs/remote-execution.md` → `## 1.`, item 8) posts the run summary (#494) and the analytics records, with a per-organisation ingest token. The service holds no GitHub write credential, Claude credential, code, prompt, trace or free text from plans, and logins are hashed by the workflow.
- **Where, and the paperwork.** EU infrastructure. A template DPA, a sub-processor list, a privacy policy, a breach procedure, a merchant of record for VAT, and a status page. No SOC 2 at first, which limits buyers to small teams.
- **Price point, for comparison only.** About $100 a month flat, like Dagster and Prefect Starter, or near Buildkite's $30 per active user (§3.1). This is not a forecast.
- **Effort.**
  - Ingest API, storage, auth, dashboard and the cross-repository rollup: about 10–15 working days, on top of the record formats the free tool already writes.
  - Legal and billing setup: about 3–5 days.
  - Running it: about 2–4 hours a week.
  - For scale, Studio 10 estimates its hosted mode, a larger surface, at ≈ 8.5 O-d plus operations.
- **Stop rule.** Six months of public availability. Stop when that ends with no paying team, or earlier if total time spent on it passes about 30 working days with none. Turning it off costs little, because it holds only derived numbers, and the rollup can move into the self-run team module.

What it does not sell: hosted runs, traces, retrieval, stores, QA, an agent builder or Studio.

---

## Open questions

1. **Lawyer:** whether an optional hosted service that the CLI or Studio can use pulls them into CRA scope (§4.4).
2. **Lawyer or Anthropic:** for H1, H10 and H11, whether storing a customer's `CLAUDE_CODE_OAUTH_TOKEN` is forbidden token storage or allowed hosted sign-in; and whether the maintainer must accept the Commercial Terms (§5).
3. **Lawyer:** how the Consumer Terms' "Non-commercial use only" sentence reads against Anthropic's documented Claude Code CI use on subscription tokens (§5, rule 5).
4. **Lawyer:** whether the PLD treats a hosted dashboard as SaaS (Recital 13) or as a service (Recital 17); and Romania's transposition (§4.4).
5. **Broker:** a Romanian quote for cyber and professional-indemnity cover for a solo B2B SaaS (§4.3).
6. **Market test:** whether any team pays for cross-repository run analytics, hosted or self-run (fork 10).
7. **Engineering:** whether the records can be posted with no free text or secrets, and stay useful with hashed logins.
8. **Check:** Anthropic's DPF status; Hetzner's current prices; OpenHands' Pro price.

## Fork verdict

Two published cases show that hosting open-source software can pay a living: one solo EU maintainer (Healthchecks.io) and a four-person EU team (Plausible). Set against one self-run licence case (Sidekiq), that is too few to call hosting the better-documented route (Inference). The 2026-11-24 decision was right, now as weighed risk rather than veto, about every hosted shape that holds code or credentials: runs, traces, retrieval, the bridge, the GraphScene store, Cloud QA, an agent builder and a remote-only Studio. Those have paying customers elsewhere, but for one person they mean processor duties with the burden of proof, a breach of every customer at once, round-the-clock support, PLD exposure, and, for anything that runs Claude Code, no margin on usage. Customer-side encryption lowers the risk for traces and the store, but it strips the features they would be paid for. The decision was too broad about a push-only, EU-hosted run-analytics dashboard: it holds no credential, code or prompt, fits Anthropic's terms, and is the hosted form of the paid combined analytics rather than a new line. The recommendation is to reopen "no hosting" for that shape only, as a six-month test with a fixed time budget, and to keep the decision for everything else; confidence is high on prices and Anthropic's terms, moderate on the risk grading, and low on whether the minimal offer earns.

## Review response

| Finding | Outcome |
|---|---|
| MF1 Copilot prices | Applied. The plans page was fetched: Pro $10, Pro+ $39, Max $100, cloud agent from Pro; Business and Enterprise are not on that page. "A GitHub Actions runner" as the environment is sourced from the coding-agent docs. |
| MF2 rejected offerings missing | Applied. Added H10 agent builder, H11 hosted Cloud QA and H12 remote-only Studio (Studio 10 D7, read via `gh api`), each graded in §4.5, §5 and §7. `ROADMAP.md:123` shows that Cloud QA as defined is customer-run; this is noted. |
| MF3 encryption lever | Applied. §4.5 grades encrypted variants for H4 and H8 and says why H6 cannot have one. The Temporal page was fetched: ciphertext only, customer-held keys, failures and search attributes unencoded. The verdict's reasons are restated; the verdict on H4 and H8 stands, for the reason given. |
| SF1 OpenHands BYOK | Applied in part. The free BYOK tier (1 user) and the $500 Teams plan are Documented. The $20 Pro doc returned 404, so that price is Unverified. §7 now rests H1's rejection on operator risk, not on demand. |
| SF2 Managed Agents floor | Applied: labelled Inference; it bounds runtime markup only. |
| SF3 Context7 | Applied: added to §3.1 and §7. |
| SF4 `run-analytics.sh` | Applied. Verified as per branch (`scripts/run-analytics.sh:1-4`); §6 and §8 now place H5 as the hosted form of the paid rollup. |
| SF5 SOC 2 | Applied. Drata's own figures are quoted ($12k–$20k audit, $25k–$50k first year, 6–12 months); the $15k floor is attributed to Probo. |
| SF6 Art. 82(3), (4) | Applied, with Art. 34(3)(a) added for the encryption lever. |
| SF7 Consumer Terms context | Applied. Section 11 and the "Non-commercial use only" subheading are stated. The subheading reads as more than a liability clause, so open question 3 stays. |
| SF8 Langfuse "announced" | Not applied as worded. Langfuse's own post ("Langfuse joins ClickHouse") and ClickHouse's release both state the acquisition as done. It is now cited to the primary source. |
| SF9 verdict overstates | Applied: the sample sizes are named and the claim is labelled Inference. |
| SF10 price band | Applied: "about $100 a month flat". |
| SF11 stop and effort | Applied: six months, a 30-day time cap, and effort estimates labelled Inference. |
| NtH1 Langfuse on AWS | Applied; the data-regions page was fetched. |
| NtH2 Buildkite hosted agents | Applied. |
| NtH3 Dagster, Temporal fetched | Applied: both pages fetched and quoted. |
| NtH4 verdict length | Applied: 7 sentences. |
| NtH5 cuts | Applied. §3.2 is cut to a short table, the §1 repeat is dropped, §4.4 and the insurance text are condensed, Sentry and Grafana are removed, and the H2 argument now appears in §6 only. The added offerings and encrypted rows take back part of the saving. The result is about 4,800 words of body without URLs (5,318 by `wc -w` with URLs and this table), still above the 4,000 target. The remaining length is the three offerings and encrypted variants that MF2 and MF3 asked for. |
