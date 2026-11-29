# Scene integration layer research — services: setting the suite up for companies

**Who reads this:** the maintainer, deciding whether to earn by setting up, adapting and maintaining a fully open and free Scene suite for companies, and the author of the round 3 synthesis.
**It owns:** the outside evidence on R3.5's services scenario (`_brief.md` → `## Round 3 rulings`): precedents of solo and tiny-team maintainers selling setup, integration, training and retainers on their own open-source tools; how they found clients and how long it took; sourced rates and packaging, including market rates for AI-agent and LLM consulting; what the suite would need in order to sell this way; and the limits, combinations and stop signal of the route.
**It does not own:** sponsorship yields and open-core precedents (fork 03, cited, not redone), licence mechanics and the CRA/PLD reading (fork 04), hosted offerings (fork 07), acquisition (fork 09), or whether companies want an agentic delivery harness at all (fork 10).

## How this was researched

This was a supervised session on 2026-11-29, the retrieval date for every URL below. The route:
- web searches, then fetches of primary pages: maintainers' own posts, vendors' pricing and service pages, a project mailing-list archive, Anthropic's partner announcement and a research lab's study;
- star, fork and contributor counts read from the GitHub API with `gh api`, and Langroid's long description read from the PyPI JSON API.

Some pages refused automated fetches: Upwork's rate guide, MentorCruise, Speedshop's workshop page (so its add-on prices are left out), EUR-Lex's CRA text and a Clifford Chance PDF. Claims resting only on them are marked Unverified or dropped. Searches that found **no** published figure: a services share of income for any solo maintainer; agency revenue from their own open source (Spatie, thoughtbot); Toptal's rate card; a Malt AI-engineer rate; Husain's and Liu's retainer prices; professional-indemnity insurance prices; and a documented **failure of a services offer** on one's own tool (searched: maintainer post-mortems on paid consulting or support, "available for consulting" outcomes, Mongoose, Feross Aboukhadijeh's recap, Toodles; §1.3).

Three kinds of statement, as in `docs/paid-team-layer-research.md` → `## How this was researched`:
- **Documented:** a source states it, and the source is linked.
- **Inference:** this fork's own conclusion.
- **Unverified:** only secondary sources say it, no source checked states it, or sources disagree.

A commercial number with no source is not written. Arithmetic on sourced numbers is marked Inference.

---

## 1. Precedents

### 1.1 Solo and tiny-team maintainers selling services on their own tool

| Who, tool | What is sold | Figures | Source |
|---|---|---|---|
| Filippo Valsorda, Go cryptography; later the firm Geomys | Yearly maintenance retainers, "without hourly billing or specific features as deliverables", in three tiers | Six clients in 2023; "All tiers are in the five-figures range (USD, yearly)"; earnings "equivalent to my Google total compensation package". By July 2024: "I have signed four more major clients, and lost only one"; Geomys has two associate maintainers and an administrative director. | [full-time-maintainer](https://words.filippo.io/full-time-maintainer/); [Geomys](https://words.filippo.io/dispatches/geomys/) |
| Nate Berkopec, Speedshop; second-largest contributor to Puma (564 commits, 7,933 stars, `gh api repos/puma/puma`) | Rails performance expertise, not Puma setup: monitoring, PR review, chat, office hours, fixes of up to a day | "$3,000 USD, monthly", "six-month term"; "41 businesses have joined the program since 2024"; the listed months show as "Full" | [retainer](https://speedshop.co/retainer.html) |
| Prasad Chalasani, Langroid (multi-agent LLM framework, 4,156 stars) | "available for consulting (advisory/development)", and companies may "prioritize Langroid features" | No price or income published | [PyPI long description](https://pypi.org/project/langroid/) |
| Jason Liu, Instructor (structured LLM outputs) | Indie AI consulting, later courses | "40k working with 4-5 clients", no period given. His advice post illustrates the ceiling on hourly pricing ("Sure, you can go from $90/hour to $100/hour to $200/hour") and gives a three-tier proposal "For example": $20,000 / $30,000 / $50,000 on success. The consulting post is archived; he no longer takes engagements. | [indie-consulting](https://jxnl.co/writing/2024/01/22/indie-consulting/); [everything I know](https://jxnl.co/writing/2024/08/26/everything-i-know-about-consulting/) |
| Wilfred Kasekende, ClaudeLog; "Claude Ambassador, maintainer of OpenCues, and moderator of r/ClaudeAI" | Rollout of Anthropic's Claude Code (not of OpenCues) for teams: readiness, repository standards, permissions, training, measurement | No prices: "fixed scope with a written proposal" | [ai-enablement](https://claudelog.com/ai-enablement) |
| Daniel Stenberg, curl | Employed by wolfSSL, which sells curl support, backports and "CRA compliance assistance" | No prices published | [curl support](https://curl.se/support.html) |

**Inference, counting the table:**
- **One** solo maintainer is documented earning from services on his own tool: Valsorda. He sells retainers for maintenance and access, not setup, so he fits the "ongoing retainer" part of R3.5, not the one-off installation.
- **One** offers services on his own tool with no outcome published: Chalasani.
- **Three** sell expertise *around* a tool, or someone else's product: Berkopec (Rails performance), Liu (no client credited to Instructor, §2) and ClaudeLog (Claude Code).
- Stenberg is an employee; the support is sold by a company.
- ClaudeLog is closest in kind (packaged team rollout of an agentic coding tool), but the tool is Anthropic's.

### 1.2 Companies that began with services, then added a product

None of these is solo. Varnish was spun out of a services company; Evil Martians and Spatie are agencies.

- **Varnish Software.** Formed in 2010 by Redpill Linpro to offer "competent commercial services", taking some of its "service agreement customers" ([announcement](https://vinyl-cache.org/lists/pipermail/vinyl-misc/2010-February/003815.html)). "Initially Varnish Software focused on support and training, which funded further development of the open source project"; Varnish Plus followed in 2014 ([docs](https://docs.varnish-software.com/book/what-is-varnish/varnish-cache-and-varnish-enterprise/)). Documented; no revenue split.
- **HashiCorp.** Its 2012 launch post names "support, training, services, and paid add-ons" together ([announcement](https://hashicorp.com/blog/announcing-hashicorp)). Documented. Services did not come first.
- **Evil Martians.** "AnyCable brought the parent company, Evil Martians, leads that generated almost $1M of consulting revenue." The authors call consulting a model with "lower margins and is harder to scale" ([post, 2023-05-31](https://evilmartians.com/chronicles/how-to-turn-an-open-source-project-into-a-profitable-business)). Documented, self-reported, no period stated.
- **Spatie.** "The vast majority of our clients decided to work with us because they've seen or heard about of our previous client work"; a few came through open source ([interview, 2016](https://laraveldaily.com/post/80-laravel-packages-wow-interview-freek-van-den-herten-spatie)). Documented.
- **OpenSSL** (not solo) publishes support at $25,000, $65,000 and $175,000 a year ([OpenSSL Corporation](https://openssl-corporation.org/solutions-support.html)). Documented.

### 1.3 Failures and near-failures

**Services offers.** No documented failure of a services offer on one's own tool was found, so the precedents above are survivors only. What turned up:
- Feross Aboukhadijeh listed "paid consulting" among methods tried from 2018. He reports only the combined outcome ("With all these put together, I can make it work") and calls it "a precarious solution" ([recap, 2019-08-28](https://feross.org/funding-experiment-recap/)). Documented; consulting's share is not given.
- Mongoose's maintainer reported paid support requests as "a tiny drop in the bucket" next to free issues. Unverified: search summary only, the Tidelift page now returns 404. The remark is about load, not income.
- Toodles: a licence and payment system "yielded no fruit, as there were zero paid users" ([Hackaday, 2019-07-05](https://hackaday.com/2019/07/05/how-not-to-get-paid-for-open-source-work)). Documented, secondary. That was a paid licence, not services.

**Inference:** failed consulting offers rarely get post-mortems, so their absence is not evidence of success.

**Other routes.**
- **core-js.** Recurring income fell from "about $2500 per month" to an expected "about $400 total", for about 250 hours a month and "250 million NPM downloads for a month". "Companies that save and earn many millions of dollars on core-js usage just ignore core-js funding requests" ([post, 2023-02-14](https://sources.debian.org/src/node-core-js/3.33.2-1/docs/2023-02-14-so-whats-next.md)). Documented. No services were offered.
- **Babel and PySimpleGUI** (`03 → §3.1`, `§4.2`) sold no services either.

**Inference from §1:**
- No source gives a services share of a solo maintainer's income; Valsorda does not break his down.
- The earners sold to companies through contracts, not donations, matching fork 03 (`03 → §3.2`).
- Usage alone did not pay (core-js). Services earned on tools a company must operate, tune or depend on for risk; a harness adapted to each repository is of that kind. Whether anyone buys it is fork 10's question.
- The strongest documented **solo** outcome in this research is a product, not services: Sidekiq Pro sold about 140 copies, about $70,000, in its first year, "by word of mouth and the docs" (`03 → §4.1`).

---

## 2. How clients were found, and how long it took

| Who | Channel | Time to income | Source |
|---|---|---|---|
| Valsorda | Companies that "already understand open source" and he "could reach through my network". Sales "shaped like enterprise sales": a prospectus, weeks of contact, an agreement. | Left Google in May 2022; independent full time by February 2023; "the past four months recruiting clients" | [post](https://words.filippo.io/full-time-maintainer/) |
| Liu | "The majority of individuals who approached me initially were founders from my network." One blog post "has attracted interest from over a dozen companies". Instructor is not credited with any client. | First clients 2016; an LLC in November 2023 | [post](https://jxnl.co/writing/2024/01/22/indie-consulting/) |
| Spatie | Previous client work; open source only for a few | Not stated | [interview](https://laraveldaily.com/post/80-laravel-packages-wow-interview-freek-van-den-herten-spatie) |
| Speedshop | The page describes no sales process: a booking link and a sales address | Not stated: the programme has run since 2024, and his book and workshop came first | [retainer](https://speedshop.co/retainer.html) |
| Evil Martians | Leads from the open-source project | Not stated | [post](https://evilmartians.com/chronicles/how-to-turn-an-open-source-project-into-a-profitable-business) |
| ClaudeLog | A Claude Ambassador role and moderation of r/ClaudeAI, per its page | Not stated | [ai-enablement](https://claudelog.com/ai-enablement) |

**Partner programmes (Documented):**
- **Claude Partner Network.** Launched 2026-03-12 with "$100 million to this network for 2026". "Any organization that is bringing Claude to market is eligible", and "Membership is free of charge". Partners get training, Applied AI engineers on live deals, a certification ("Claude Certified Architect, Foundations"), "co-marketing for joint campaigns and events", and a Services Partner Directory so that "enterprise buyers can find firms with Claude implementation experience". An Accenture quote mentions "co-selling support". Leads are not promised, and individuals are not addressed ([Anthropic](https://www.anthropic.com/news/claude-partner-network)).
- **n8n Expert Partners:** a "closed pilot with system integrators" with a waitlist ([n8n partners](https://n8n.io/partners)).
- Thoughtworks announces that it joined the Claude network ([Thoughtworks](https://www.thoughtworks.com/about-us/news/2026/thoughtworks-joins-anthropic-claude-network)). Big-four membership and a 40,000-applicant figure appear only in secondary summaries (Unverified).

**Marketplaces (a vendor's self-reported analysis):** UpHunt, which sells an Upwork job-feed and auto-apply product and promotes it in the post, analysed 303,185 Upwork job posts from August to October 2026. It found median posted budgets of $15–35 an hour for its "AI agent builder" category and $20–40 for AI-consultant jobs; 36.2% and 46.2% of ranged posts top out at $50 or more ([UpHunt](https://uphunt.io/blog/upwork-ai-consultant-hourly-rate-2026-data)). These are posted budgets, not what was paid.

**Inference:**
- Every earner above had an audience or a network among buyers before the money came: Valsorda in Go security, Liu among founders, Berkopec through a book and a workshop (his GitHub bio, `gh api users/nateberkopec`: "author of www.railsspeed.com"), ClaudeLog through its ambassador and moderator roles, Spatie through client work. Fork 03 found the same for sponsorship (`03 → §3.2`).
- DevScene has 2 stars and 2 forks (`gh api repos/firu-daniel/devscene`). No precedent started from so small an audience. Fork 03 draws this discount against sponsorship (`03 → §3.2`), and fork 05 already notes it for services (`05 → §3`, `### C. Services`). It applies to both with equal force: each needs an audience the suite does not yet have.
- Marketplace budgets sit far below the European average in §3: a poor channel for a premium offer. The Claude Partner Network targets exactly these buyers, alongside large integrators (§4.4).
- Valsorda's nine months to full time, four spent recruiting, is the only sourced solo timeline, and it came with a strong network.

---

## 3. Rates and packaging

### 3.1 Sourced figures

| Offer | Price | Packaging | Source |
|---|---|---|---|
| Speedshop retainer | $3,000 a month | Six-month term; unlimited PR review and chat; fixes of a day or less | [retainer](https://speedshop.co/retainer.html) |
| Valsorda retainers | Five figures a year (USD) per client | Three tiers, monthly invoice by wire | [post](https://words.filippo.io/full-time-maintainer/) |
| OpenSSL support | $25,000 / $65,000 / $175,000 a year | Tiered by ticket priority, FIPS rebrands, LTS coverage | [OpenSSL Corporation](https://openssl-corporation.org/solutions-support.html) |
| Liu, example proposal | $20,000 / $30,000 / $50,000 on success | Build; build plus training; outcome-based | [post](https://jxnl.co/writing/2024/08/26/everything-i-know-about-consulting/) |
| NobleProg, "Claude for Coding" | From £4,800 + VAT | 21 hours, private group, online | [NobleProg](https://www.nobleprog.co.uk/cc/claudecode) |
| ClaudeLog rollout | Not published | 2-week readiness sprint; 6–8-week pilot on one squad; quarterly programme | [ClaudeLog](https://claudelog.com/ai-enablement) |

### 3.2 Market rates

- **German-speaking freelancers:** "103€ durchschnittlicher Stundensatz 2026", about 5,400 respondents ([freelancermap Freelancer-Kompass](https://www.freelancermap.de/freelancer-kompass)). Documented. It is a self-selected survey run by a freelance platform, and most respondents are in software, consulting and IT infrastructure. No AI-specific rate is on the page.
- **France, AI specialists:** €750–1,500 a day, per a blog citing Hays, Malt and Free-Work ([Studeria](https://www.studeria.fr/articles-de-blog/tjm-consultant-ia-2026-tarifs-grille)). Unverified.
- **Upwork posted budgets:** see §2 (median $15–35 for AI-agent work).
- **Toptal:** no rate card is published; third-party estimates disagree. Not written.

### 3.3 Packaging for the Scene suite

Each line is **Inference**, from the precedents above and from what an adoption involves (`README.md` → `### Adopting it in your own repository`; `CLAUDE.md` → `## Context files (read on demand)`).

| Package | What it covers | Precedent shape |
|---|---|---|
| Readiness and setup, fixed price | `npx devscene init`; `devscene.config.json` layers; conventions documents filled with `/devscene:analyze` and reviewed by hand; gates (`commands.typecheck`, `commands.test`); GitHub Actions and run control; first supervised run | ClaudeLog's readiness sprint; Liu's fixed proposals |
| Pilot on one repository, fixed price | One team, several branches run end to end, with branch statistics before and after a human review round | ClaudeLog's 6–8-week pilot |
| Training, per group | Writing task prompts, reading review files, user-review rounds, pausing and resuming runs | NobleProg's per-group course |
| Custom flows and agents, per project | New graphs on GraphScene, new layer reviewers, company-specific gates | Liu's build proposals |
| Retainer, monthly | Upgrades across releases, conventions upkeep, triage of the improvement ledger, office hours | Speedshop's $3,000 a month; Valsorda's yearly tiers |

**Anthropic's terms bound the packaging:** "Customers may not pay for, resell, or intermediate Claude usage" (`04 → §4.6`). **Inference:** Claude accounts, keys and billing stay with the customer; the consultant configures the customer's unmodified `claude` binary and never bills tokens.

---

## 4. What the suite would need to be sellable this way

Under R3.1 the suite is judged as built. The gaps below concern **proof and paperwork**, which building the packages does not supply.

### 4.1 A reference adopter outside the maintainer

**Documented:**
- The only adopters are this repository itself (`CLAUDE.md`, opening section: "This repository has adopted its own harness") and the worked example `examples/notes-app/`, which carries one real run (`examples/notes-app/README.md`, opening).
- "Nothing has been measured with the eval corpus yet" (`README.md` → `### What the shipped evidence covers, and what it does not`).

**Inference:** a company buying setup asks for one adopter like itself. Spatie's clients came from previous client work. The first engagement may need to be at a low price or free, in exchange for a public case study.

### 4.2 Proof of time saved

**Documented:**
- In METR's randomised study, 16 experienced developers took "19% longer" with AI tools. They worked on 246 issues in their own mature repositories ("averaging 22k+ stars and 1M+ lines of code"), with data from February to June 2025, "primarily Cursor Pro with Claude 3.5/3.7 Sonnet". They had forecast a 24% speed-up and afterwards still believed in about 20% ([METR, 2025-07-10](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/)). The page now says "These results are out of date".
- METR's late-2025 follow-up estimates an 18% speed-up for returning developers (CI −38% to +9%) and 4% for new ones (CI −15% to +9%). METR calls this "an unreliable signal" and says "it is likely that developers are more sped up from AI tools now" ([METR, 2026-02-24](https://metr.org/blog/2026-02-24-uplift-update/)).

**Documented:** DevScene's branch statistics are "not a scoreboard, and it is not precise", with no cross-branch roll-up (`README.md` → `## How it is measured`).

**Inference:** the public evidence on time saved is contested, and no study covers an agentic delivery harness. A sellable offer needs a before/after measure on the client's own repository (cycle time or review escapes per branch), made in the pilot package, with run analytics as the instrument.

### 4.3 Entity, contracts, liability, CRA

- **Documented:** Valsorda names the lack of "legal, administrative, and marketing tools" as a barrier and hired a part-time administrative assistant ([post](https://words.filippo.io/full-time-maintainer/)).
- **Inference:** a company buys from a registered entity, against a master agreement and statement of work with a liability cap: procurement's "an invoice, a contract, support, someone accountable" (PTL → `### What a team pays for`). The contract should state that every agent session runs on the customer's machines, Actions and Claude accounts, which keeps clear of PTL's hosting exposure (PTL → `## Decision`, item 1). Indemnity cover is advisable; no price was found.
- **Documented (fork 04):** a mirror of CRA Recital 15 says "charging a price for technical support services" can make supply commercial; a vendor summary disagrees, so the point is Unverified. The PLD uses the same words (`04 → §5.1`).
- **Inference:** paid setup of one's own free software is the case most likely to make the maintainer the suite's CRA manufacturer. That is a fixed cost of this route and of every route that charges. Lawyer question: does consultancy billed separately monetise the software? wolfSSL sells "Cyber Resiliency Act (CRA) compliance assistance" for curl ([curl support](https://curl.se/support.html)), so CRA readiness can also be part of the offer.

### 4.4 Competition for the same work

**Documented:** ClaudeLog and NobleProg sell Claude Code rollout and courses (§3.1); Thoughtworks joined the Claude Partner Network (§2).

**Inference:** generic agentic-coding rollout is crowded. The distinct offer is setting up *this* harness, by its author. Apache-2.0 lets anyone sell DevScene setup, only not under the name (`05 → §2`, row C). Authorship is the moat, as for Valsorda; Berkopec's moat is his book and workshop.

---

## 5. Limits, combinations and the stop signal

### 5.1 Services cap at one person's hours

- **Documented:** Evil Martians call consulting a model with "lower margins and is harder to scale" ([post](https://evilmartians.com/chronicles/how-to-turn-an-open-source-project-into-a-profitable-business)). Speedshop shows December to February as "Full" ([retainer](https://speedshop.co/retainer.html)). That shows a slot limit, not how many slots there are; it may also be a scarcity device.
- **Inference, arithmetic on sourced figures:** at €103 an hour, 1,000 billed hours gross about €103,000 a year; the billable share of a solo year is not sourced. Retainers lift the ceiling only by pricing access, not hours.
- **Documented:** Valsorda scaled by turning his practice into a firm with two associate maintainers and an administrative director ([Geomys](https://words.filippo.io/dispatches/geomys/)). Varnish went from services to a paid edition after four years ([Varnish docs](https://docs.varnish-software.com/book/what-is-varnish/varnish-cache-and-varnish-enterprise/)).
- **Inference:** client hours are hours not spent on the suite, unless the work is the same subject, as custom flows and agents would be.

### 5.2 How services combine with the other routes

| Route | Combination | Kind |
|---|---|---|
| Sponsorship and donations (fork 03) | Alongside, not instead. Valsorda's engagements look "like a vendor relation, not like a GitHub Sponsors donation" ([post](https://words.filippo.io/full-time-maintainer/)). Porzio sold a product through the Sponsors button (`03 → §3.2`). | Documented precedents; Inference on fit |
| Paid team layer (PTL option A) | PTL already orders it: "Start with C. Customer requests show which team features matter, and early clients become references" (`docs/paid-team-layer-research.md` → `## Delivery options`). Varnish followed that order; HashiCorp offered both from launch. | Documented quote; Inference on the comparison |
| Courses and cohort training | How two AI consultants moved past the hours cap. Liu left consulting for courses, then closed them on 2026-02-02 ([Latent Space](https://latent.space/wiki/jason-liu-ce1540df/), secondary). Husain and Shankar sell an evals cohort at $4,500 and claim "over 4,500 students over 15 months" ([Maven](https://maven.com/parlance-labs/evals)); no revenue is published. Both rest on an audience built first. | Documented price and claim; income Unverified; Inference on fit |
| Hosting (fork 07) | Services need none; a retainer could carry a hosted product if fork 07 finds one worth having. | Inference |
| Acquisition (fork 09) | Paying clients and case studies are the evidence a buyer would read. | Inference |

### 5.3 The stop signal

The sources give no threshold. All of this is **Inference**: anchored on Valsorda's timeline, adjusted for starting from 2 stars, and a proposal for the maintainer to set, not a finding.

- **Hours budget:** fix selling time in advance, for example 20–25 hours a month (offer page, outreach, writing, calls), about 200 hours over nine months. Paid delivery is outside it; unpaid pilots count inside.
- **Before starting:** an offer page with §3.3's packages, a Claude Partner Network application, a fixed list of teams already on Claude Code, and one case study, even from a free pilot.
- **Separate channel from demand:** with no audience, an empty pipeline may only mean nobody heard. Measure reach first (qualified conversations with teams running Claude Code), then proposals sent and signed.
- **Month 3:** fewer than about ten qualified conversations means the channel failed, not demand. Change the channel once (writing, a talk, the partner directory) or stop.
- **Month 9:** with the conversations reached and no signed proposal, demand at these prices is not shown. Stop or re-scope.
- **Month 12–15:** stop if there is no second paying client, or no repeat retainer.
- **At any point:** stop if client work takes more time from the suite than it returns as features, case studies or references.
- **The cost of trying** (offer page, outreach, entity, contract templates, a CRA opinion) is modest next to a paid tier (`05 → §3`, `### C. Services`; `03` open question 1).

---

## Open questions

1. **Demand.** Will a team pay for setup and a retainer, at any price? Only a real offer answers it (fork 10 owns the wider market).
2. **CRA/PLD** status of paid setup of one's own free software (Lawyer; `04` open question 3).
3. **Anthropic.** Does installing DevScene for a client need the Commercial Terms, and does team use on Pro or Max logins meet "ordinary, individual usage" (`04 → §4.6`)?
4. **Claude Partner Network for a sole trader.** Eligibility is framed around organisations. Do the directory for "enterprise buyers" and co-selling reach a one-person firm? Applying is the test.
5. **Reference adopter.** Which outside repository would take a discounted pilot for a public case study?
6. **Time-saved measure.** Which before/after metric will a buyer accept, given METR's contested results?
7. **Insurance and entity costs** in the maintainer's country: no sourced figure.

## Fork verdict

Services on an open, free suite have thin precedents for a solo maintainer. Only one is documented earning from services on his own tool: Valsorda, with five-figure yearly retainers for maintenance and access, not setup. Berkopec, Liu and ClaudeLog sell expertise around a tool or someone else's product. Varnish, Evil Martians, Spatie and OpenSSL are companies. No services failure was documented either, so the record is survivors only. The strongest solo outcome in this research is a product, Sidekiq Pro (`03 → §4.1`). Every earner had an audience or buyer network first, and no precedent started from 2 stars. That audience gap weighs against services as heavily as it weighs against sponsorship (`03 → §3.2`). DevScene also has no outside adopter or measured time saving, and generic Claude Code rollout is already sold by specialists and integrators. In favour: no paid code, a fully open suite, and a low cost to try. They are a cheap probe of demand (Inference), consistent with PTL's order. They are not shown to be a better income route than the others. They cap at one person's hours unless the practice becomes a firm or moves to courses or a product. Confidence is moderate on the shape of the offer, low on whether anyone will buy. Only a time-boxed trial against §5.3 can settle that.

## Review response

Each finding was checked against its source before being applied.
- **Must 1, Liu:** applied. The $90→$200 line is his illustration to the reader, and the proposal is introduced "For example:". "40k" has no period.
- **Must 2, Geomys:** applied: two associate maintainers, an administrative director, and "four more major clients, and lost only one".
- **Must 3, METR:** applied, with one correction. "Likely a bad proxy" in the 2026 update refers to the *late-2025* estimate, not the early-2025 one, so it is not used. The population, dates, tools, the "out of date" note, the new estimates and "more sped up … now" are added.
- **Must 4, verdict:** applied. §1.1 counts the precedents (one solo case on his own tool). §1.3 reports the failure search (none documented). Sidekiq is contrasted, and the audience gap is weighed in §2 and in the verdict. The moat is now Valsorda's only. **The verdict changed:** from "most direct precedents" to "thin precedents; a cheap probe, not a shown income route".
- **Should 1–7:** all applied. ClaudeLog is now Inference, with its audience. Valsorda's own words are used. UpHunt is labelled a vendor post with its category. The PTL row is split, and HashiCorp is described as offering both from launch. Courses are added, noting that Liu closed his. Speedshop's time is "not stated". The stop signal gets an hours budget and a reach check.
- **Nice 1–3:** applied.
- **For length:** Malt's UK rate, the Toptal estimates, HashiCorp's secondary figure, the demand-side Malt line and the playbook subsection are dropped.
