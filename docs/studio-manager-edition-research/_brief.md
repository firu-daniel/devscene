# Studio manager edition research — shared brief

Research only. **No code changes anywhere**, and no agent commits. Each research agent writes exactly one file in `docs/studio-manager-edition-research/`, named by its fork below. A synthesis, `docs/studio-manager-edition-research/README.md`, is written after the forks are reviewed and revised.

The working copy is the sibling checkout `../devscene-chore_studio_manager_edition_research`, on branch `chore_studio_manager_edition_research`, cut from `dev`. Read and write only there. The Studio repository is checked out read-only at `../devscenestudio`, a sibling directory of the DevScene checkout (also `firu-daniel/devscenestudio` on GitHub, readable with `gh api`); never write to it.

## The idea under research (maintainer, 2026-12-03)

**Sell DevScene Studio, or a manager edition of it, as a management tool for leads, managers and upper layers**: an overview of what teams do with DevScene and how that work goes. That includes the team analytics and every team feature already researched (`docs/paid-team-layer-research.md` → `### The free / paid line`; `docs/scene-integration-layer-research/06-suite-as-built.md`). **DevScene itself stays open source and free.** Studio's licence and form (open source, source-available, closed; one app or a separate edition) are open.

The data such a view would read already lives in the team's GitHub: per-branch `run_analytics/` and `branch_statistics/`, the `devscene:` state labels, progress comments, user-review files and run summaries (#494). Studio is a desktop app that reads `gh` and `git` and holds no backend.

**The maintainer's framing of what is watched:** AI / DevScene work results and costs, not individuals. A run's branch, its starter and its reviewer can still lead to a person, and fork 02 must say what that means legally and for the design.

## Settled framing

- **Revenue first** (2026-11-29). Any outcome is acceptable, including "this does not sell". Do not stretch a claim to favour the idea.
- **The licence never blocks a route, and every earlier decision yields to a proven revenue path** (`docs/scene-integration-layer-research/README.md` → `## Maintainer rulings (2026-12-03)`, R4.1–R4.3). So the 2026-11-30 "suite stays free" decision and the earlier "Studio stays fully open source" framing are costs to weigh, not vetoes. Treat relicensing Studio as an available lever.
- **No per-run pricing** (R4.3, a thought): runs vary in length and the roadmap splits one task into several runs.
- **Hosting is a weighed risk, not a veto** (`docs/scene-integration-layer-research/07-hosting-reconsidered.md`). A desktop app that reads GitHub with the manager's own login needs no hosting; say where that breaks down (managers who want a web dashboard, sharing reports).
- **Anthropic's terms** bound anything that touches how Claude is called (`docs/paid-team-layer-research.md` → `### F2`; `07-hosting-reconsidered.md` → `## 5.`). A view that only reads records does not touch them; confirm.
- **Today's adoption is unpromoted** (SIL R3.7): read low numbers as no promotion, not rejected demand.

## The forks (one round, in parallel)

| File | Fork | Main sources |
|---|---|---|
| `01-engineering-intelligence-market.md` | The "engineering intelligence" / developer-productivity analytics market as the nearest paid precedent: DX (and its Atlassian acquisition), Jellyfish, LinearB, Swarmia, Faros AI, Waydev, Pluralsight Flow, Haystack, Span and others found. For each: prices and tiers, what is free and what is gated, who buys (role, company size), data sources (GitHub-only or more), deployment (SaaS, self-hosted, desktop), and their AI-impact / AI-coding-agent measurement features. Small or solo sellers in this space and what they earn, if anything is published. What DevScene's records could show that none of them can. | The web, plus this repository's record formats |
| `02-monitoring-law-and-design.md` | The law on measuring work that can be traced to a person, for a vendor whose product runs on the customer's machines: GDPR (personal data via branch, starter, reviewer; Art. 6, Art. 88, DPIA, transparency), Germany's works-council co-determination (BetrVG §87(1) no. 6 and the Federal Labour Court's "objectively suitable" reading), Romania (Law 190/2018 Art. 5, Labour Code), and two or three other large EU markets if quick. Is the vendor of a local desktop app a controller or processor at all? How engineering-intelligence vendors position and design for this (team-level defaults, anonymisation, works-council packs). Concrete design rules for a manager view that keep it sellable in the EU. | The web (legal texts, court summaries, law-firm notes, vendor docs) |
| `03-existing-manager-views.md` | What managers already get without DevScene, so the manager edition sells only what is missing: Claude Code's team/enterprise analytics and admin dashboards, the Claude Code analytics API, Anthropic Console usage and cost, GitHub Copilot metrics (dashboard and API), Cursor team analytics, OpenAI Codex enterprise analytics, GitHub's own Insights. Then, from this repository: every record DevScene writes that a manager view could read (`run_analytics`, `branch_statistics`, labels, comments, user-review files, #494's run summary, the plan's story points), and which metrics only DevScene can produce (delivery quality of agent work: success rate, user-review cost, parks, stalls, findings). | The web plus this repository (`scripts/`, `plugin/`, `cli/`, `docs/`) |
| `04-studio-form-and-licence.md` | How to sell it: the options (A: open developer Studio plus a separate paid manager edition or module; B: whole Studio source-available with a key; C: whole Studio closed and paid; others found). For each: SignPath Foundation's free-signing rules and what losing them costs (paid Windows signing: Azure Artifact/Trusted Signing availability for EU individuals and its price, OV/EV certificates; Apple Developer Program), licence-key delivery and billing for a desktop app (Keygen, Lemon Squeezy, Paddle and similar merchants of record handling EU VAT), and precedents of desktop developer tools that went paid or split editions (Docker Desktop's company-size licence, Lens, GitKraken, Tower, Insomnia, Obsidian's commercial licence, others found) with what happened to adoption and revenue where published. Pricing models that fit a manager view (per team, per org, per tracked developer, by company size), with no per-run pricing. Studio's current architecture and plans, read from its repository. | The web plus the Studio repository |

## Rules for every fork file

- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented** (a source states it — give the URL, or `path:line` / `path → ## heading` for a repository), **Inference** (your own conclusion), **Unverified** (only secondary sources, no source checked states it, or sources disagree). Mark every Unverified claim.
- **No claim without a source or an Inference label.** A commercial claim (revenue, conversion, willingness to pay) with no source is not written. "No evidence found" is a valid finding; say what you searched.
- State the retrieval date (2026-12-03) once in the method section. Name pages that failed.
- **Fixed opening:** `# Studio manager edition research — <topic>`, then a bold **Who reads this / It owns / It does not own** paragraph, then `## How this was researched`.
- **Fixed closing:** `## Open questions` (numbered, each naming who could answer: lawyer, vendor, a test with companies…), then `## Fork verdict` (one paragraph, at most 8 sentences, stating confidence).
- Plain, short sentences; tables where they compare. Roughly 2,000–4,000 words.
- This is not legal advice; mark points that need a lawyer as **Lawyer**.
