# Funding research — Readiness and plan

**Who reads this:** the maintainer, deciding whether to look for funding, for which product, and what to do first. **It owns:** the gap per route, customers against adoption, what should wait, which product leads for which funder, the dated shortlist, two plans by available hours, stop rules and costs. **It does not own:** the evidence, which is in forks [01](01-agent-and-devtool-stories.md), [02](02-infrastructure-and-regional-stories.md), [03](03-investor-requirements.md), [04](04-non-dilutive-funding.md) and [06](06-complement-demand.md). Nothing here is legal or tax advice.

## How this was researched

- **Date and route.** 2026-12-18, revised the same day after review, fork 06 and rulings F5–F6. Read: forks 01–04 and 06; the revenue, team-feature, manager-edition, retrieval and demand syntheses; the code of GraphScene, both retrieval backends and Studio. `SIL` is `docs/scene-integration-layer-research/README.md`; `SIL-12` is `12-revenue-odds.md` beside it.
- **Web.** Funder pages only, for decision and payment times: Y Combinator (YC), Spiral, Sentient, Solo Founders Program, Antler, EWOR, NLnet.
- **Statements.** **Documented** has a link or a path. **Inference** is my judgement. **Unverified** is marked. All hours, odds, thresholds and rankings are Inference, even where the label is not repeated.
- **Scenarios.** §5 compares two general cases.
- **Kept elsewhere.** Sales notes, such as prices, target teams, wording and how prospects are judged, are kept separately, outside this repository.
- **Limits.** Issues #205 and #206 are cited as the review read them; I did not reopen them. No record was found that the tests planned in `SIL → ## 9.` have been run.

## 1. The answer in brief

1. **Not fundable yet.** Several funders would accept an application, but nothing public today would win one (`03 → ## 9.`).
2. **Sell paid setup work first:** a written risk policy for agent-made changes, and the controls that enforce it (`06 → ## 5.`). The need is fairly well shown. **The evidence that anyone pays is thin:** fork 06 found sellers, but no price and no named client.
3. **A failed customer test does not lead to a library launch.** A library needs its own reason (§4).
4. **Few replies is not a "no".** It means the test did not happen (§5.2).
5. **Outside money is slow or undated** (§5.3), so it cannot be planned on.
6. **More hours help less than they seem to.** They buy more attempts, not faster buyers or a reference.

## 2. Asked, shown, missing

### 2.1 What exists in the code

| Piece | State on 2026-12-18 | What a stranger can do with it |
|---|---|---|
| **GraphScene** | Tested package, version 0.1.0, 5,306 source lines, own command line (`graphscene/`) | Little: no guide for outsiders, no example folder |
| **RagScene** | Two backends inside DevScene. The Python one needs Postgres (`docs-retrieval-service/README.md`). The planned model-free default "cannot be built today" (`docs/rag-extraction-research/README.md → ### 5.3`) | Use it inside DevScene only |
| **TraceScene** | Research, no code (`docs/tracescene-research/`) | Nothing |
| **Studio** | Board, run detail and log screens for one repository, on sample data. Only the browser development build shows that data; the desktop build's live connection is a stub (`devscenestudio/src/preload/preload.ts`) | See a development demo |
| **Team features** | Research only (`docs/team-features-research/README.md → ## 11.`) | Nothing |

### 2.2 What Studio could become (F5)

| Direction | What must be built | Demand found |
|---|---|---|
| **Live app for DevScene runs** | v1, estimated at 23–42 owner-days in all, part of it done. DevScene must also gain a machine-readable run listing, which that estimate leaves out (`devscenestudio/research/product-startup-research/10-recommendation.md → ### 7`) | Serves DevScene users; none outside are on record |
| **Team view on top** | The above, a record per branch, then the view. 250–400 hours is a floor | No team asked yet |
| **Agent-made changes from any tool** | A GitHub connection, accounts, agent detection | Real pain, but CodeRabbit, Linear and Unblocked ship it (`06 → ### 4.2`) |

Fork 06 found no direction with payer evidence a newcomer could reach. F5 stays open: ask each team what it cannot see or decide today.

### 2.3 The gap per route

| Route | What is asked | Gap today |
|---|---|---|
| **Equity funds** | A founder to bet on, users, or customers (`03 → ### 3.1`) | One strong signal. Written customer commitments are the quickest to create |
| **Accelerators** | An application; then full-time work, usually in person, and a company | The same signal. The closest solo cases had thousands of stars or users (`03 → ### 3.2`); Herdr's count when it applied is unknown |
| **Grants** | One open project useful to others, often non-commercial | Its own repository, an outside user, a clear answer on AI-written code |
| **Usage-based funds** | Existing adoption | Adoption; no shortcut |
| **Sponsorship, credits** | People who like the tool; a form | Reach. Credits are not income |
| **No outside money** | A buyer | Conversations, and one reference |

**The common gap is an outside user or buyer.** With no promotion so far, demand is untested, not refuted.

## 3. Customers or adoption

| | **A. Customers** | **B. Adoption of one library** |
|---|---|---|
| **To test** | An offer and conversations. No code | RagScene 95–160 h (§4); GraphScene 40–60 h |
| **To earn** | Deliver setup work. A paid Studio view needs §2.2's build first | A second, paid product, still undefined |
| **Cheapest test** | Quote a real price to teams that have the problem | Publish the smallest useful version and see who returns |
| **Failing if** | 20 qualified conversations, offers made, nothing signed | 60 days after launch, fewer than five strangers still use it |
| **Earns without investors?** | Setup work can. Studio seats: little evidence | Not by itself |

**Against Studio's team features as the customer route**
- A buyer needs Claude Code, DevScene and Studio before paying for the view.
- GitHub keeps roles and merges, and vendors already sell analytics (`docs/studio-manager-edition-research/README.md → ## 1.`).
- Vibe Kanban had thousands of daily users and a paid tier, and closed (`01 → ## 3.`).

**Against paid setup, the route recommended here**
- No price or named client was found for it (`06 → ## 5.`).
- The teams fork 06 read about did this work themselves. Files such as Claude Approvals may shrink the job.
- It starts with no reference and no audience. Every earner in earlier research had an audience first (`SIL → ### 4.2`).
- It sells hours, which investors value little.

**Against adoption**
- It must work twice: users first, then buyers for something else (TensorZero, `01 → ## 3.`).
- GraphScene's outside audience was judged "probably small to none" (`SIL → ## 2.`). Fork 03 found no 2026 round for plain retrieval.
- It earns nothing while it runs.

**Result.** Customers first, through setup work. It is the cheapest test and the only one that can pay within months. Leading with Studio's team features does not survive. This fits F1: DevScene is the proof and an optional extra, not the thing sold. Setup work is income and a way to learn, not the product to fund. Confidence: moderate on the order, low on success.

Broader AI integration work has the same estimated odds and asks no one to adopt DevScene (`docs/ai-demand-research/README.md → ### 8.1`, P3). Use it as the second line.

## 4. What should wait

| Thing | Wait until |
|---|---|
| **Studio's team features** | Two teams use a live Studio and agree in writing to pay for a shared view |
| **Automation nodes** | Three outside users ask for the same integration, or a client pays for one. A GraphScene walk stores its position, not data passed between steps (`graphscene/README.md → ## The function node`), so nodes would make it a different library |
| **Any library launch** | One of the reasons below |
| **Long applications** | A funder has answered a short question, or a paying client exists |

**What would justify a library launch.** One of these, not a failure elsewhere:
1. A paying client needs that library on its own.
2. Two unrelated outsiders ask for it, and agree to try it on their own work.
3. A funder agrees in writing to pay for it.

This keeps SIL's rule that such work "waits until a team asks" (`SIL → ## 9.`).

**RagScene, corrected**
- Its runtime is **ruled to be Python** (2026-12-16, issue #206). The retrieval research still shows the older, open question.
- Python means Postgres, so a stranger needs Docker or an embedded copy. Issue #205, which tests the embedded one, is open. **That test comes before any launch work.**
- A rival, mcp-local-rag, needs no "API key, Docker, Python, or external database" (`docs/rag-extraction-research/02-distribution-shapes.md`). "Try it in one sitting" is therefore unproven for RagScene.
- My estimate is **95–160 hours:** the probe 8; removing DevScene's configuration and imports 15–25; a model-free index 25–40; command line and server for any folder 10–15; packaging Postgres 20–40; guide, benchmark and listings 12–20; the private-then-public move 5–10.
- Its model-free mode is also the natural NLnet scope (`04 → ### 3.1`). Building it first with coding agents uses that up.

## 5. Two plans by available hours

### 5.1 The scenarios

| | **25 hours a month** | **60 hours a month** |
|---|---|---|
| **What it buys** | Offers to people already known | 25 h of offers and calls, 35 h of reach |
| **Basis** | SIL-12's S0: no promotion and **no cold outreach** | SIL-12's S1: an article every two weeks, a monthly public report, talks, cold contact |
| **First checks** | Month 3: about 10 qualified conversations. Month 9: a signed proposal | Month 3: about 20. Month 6: a signed proposal |
| **Main risk** | Nobody hears of it | The reach hours get spent on building |

**What hours cannot change**
- **Buyers' calendars.** The one solo maintainer documented selling around his own tool described weeks of contact per client and about four months of recruiting them. He had a strong network (`docs/scene-integration-layer-research/08-services-setup.md → ## 2.`).
- **The missing first reference,** or the number of people already known.
- **Whether anyone pays.** More hours only find out sooner.
- **Funders' cycles** (§5.3), and what large vendors bundle for free.

### 5.2 Few replies, or a "no"

Count contacts, replies, qualified conversations, offers and signatures separately.

| What happened | What it means | Next step |
|---|---|---|
| Under 20 qualified conversations (10 at 25 hours) | **Not tested.** The channel failed, not the offer | Change the channel once and go on to the next check. If that fails too, stop for lack of reach, and record no verdict on demand |
| 20 or more, but few offers made | **Wrong people, or a need nobody feels** | Change who is asked or what is offered, once |
| 20 or more, offers made, none signed | **A "no" to this offer at this price** | Write down the objections. Re-scope once. Stop at the month 6 check (month 9 at 25 hours) |
| Interest in Studio or a library, unpaid | **A lead, not a sale** | Record it. Build nothing |
| One signed and paid | **One buyer exists** | Deliver, ask for a reference, offer follow-on work |

Twenty is fork 12's planning number, not a proven sample size. Even 20 refusals would not show that no market exists (`06 → ## 5.`). I found no sourced reply rate. If 5–10% of cold contacts led to a conversation, 20 would take 200–400 contacts. So cold contact alone is a poor plan.

### 5.3 When funders decide and pay

| Source | When it decides | When it pays |
|---|---|---|
| **NLnet** | Three to five months: about April to June for the January round ([FAQ](https://nlnet.nl/restack/faq/); `04 → ### 3.1`) | After each finished milestone |
| **Catalyst Fund** | Mid-March (`04 → ### 3.3`) | After paperwork, for new work from April. No candidate fits |
| **Spiral, Sentient** | [Not](https://spiral.xyz/grants/) [published](https://sentient.foundation/grants) | Not published |
| **YC** | [By 5 March](https://www.ycombinator.com/apply) for applications by 15 February | It invests "as soon as they are accepted", but an approved company form must exist first (`03 → ### 2.2`) |
| **Antler** | After [six to ten weeks](https://eu.antler.co/) working together | On investment |
| **EWOR** | First reply [within three weeks](https://www.ewor.com/faq) | Not found |

NLnet and Catalyst are slow, and Spiral and Sentient give no dates to plan on. An accelerator can pay sooner, but then sets how the time is spent. Apply when the evidence is good, not because money is short.

## 6. Shortlist

**AI-written code is an open question at every funder here except NLnet, which has answered it.** Silence is not permission. Disclose it before accepting money.

| Funder | Decision | Date | Reason | AI-written code |
|---|---|---|---|---|
| **Spiral** (grant, $100,000) | **Ask, about GraphScene** | January 2027; no deadline | See below | No rule found |
| **Sentient** (grant track) | **Ask, about GraphScene,** low priority | Rolling | Wants AI for underserved people; weak match. No recipients or grant size found | No rule found |
| **NLnet** Restack | **Skip 3 January.** 3 March only for RagScene, written by hand | Probably 3 March 2027 | The budget may be gone by mid-2027. Selling leaves little time for hand-written milestones | **Barred** in funded work and proposals |
| **Catalyst Fund** | **Skip** | 31 December 2026 | No candidate serves research software; companies excluded | No rule seen |
| **YC**, Spring 2027 | **Skip, unless a client has paid by then** | 15 February 2027, 20:00 Pacific | 8–15 h to apply, in the busiest selling month. Later batches already take applications | Its form has invited coding-agent session reports |
| **Solo Founders Program** | **Skip now,** same trigger | "Apply by Feb. 2027", no day given | Solo founders only; $100,000 for 2.5%, the smallest share found. Three months in San Francisco, no visa sponsorship | Open |
| **Credo Ventures** | **After two paying teams** | Rolling | Closest by region and stage. Its SuperPlane bet was on a record | No policy found |
| **GapMinder** | **After Credo** | Rolling | Romanian. Wants traction and a team with complementary skills | No policy found |
| **EWOR, Antler, Seedcamp** | **Later,** as Credo | Rolling | The same missing signal | Open |
| **GitHub Fund with M12** (equity) | **Later,** as Credo | No date | An investor, not a grant | Open |
| **GitHub Secure Open Source Fund** | **Skip** until there are outside users | Rolling | "demonstrated community traction" | Open |
| **Emergent Ventures** | **Skip** | Rolling | Wants a large social claim; poor match | Refuses AI-written applications |
| **O'Shaughnessy** | **Skip** if raising is possible | Reopens 1 January 2027 (Unverified) | Sends people who plan to raise to its venture arm | Open |
| **Claude for Open Source; Codex for Open Source** | **Apply,** two hours | Rolling | Credits only; usage thresholds unmet | Open |

Sources: `03 → ## 6.`–`## 8.`; `04 → ## 3.`–`## 4.`

**Spiral and Sentient, in detail**
- **Why GraphScene.** It is the only library with working code. Fork 04 ranks it first for both today, calls RagScene weak at Spiral, and puts TraceScene later, once a prototype exists.
- **Paid Studio.** Spiral funds "non-commercial projects" and does not define the term. GraphScene is free and complete alone, but it would sit under a paid product. Say so, and ask whether that rules it out. A refusal costs an email.
- **Another handicap.** Spiral backs open AI. DevScene is built for Claude Code, a closed model's tool. Only 4 of its 96 tagged grantees are AI projects.
- **Time.** Spiral's form asks how the applicant will "spend 12 months" on the project. That is hard to promise beside a sales effort, so send a question, not an application. **If the answer is yes, choose:** the grant would replace the sales plan, not run beside it. Until money is agreed, paid work wins.
- **Sentient** runs a grant and an investment track from one form. State which is wanted.

## 7. What to lead with (F4), costs and stop rules

**Different leads for different funders.** Studio for equity, with the libraries as its parts; one library for grants, since Studio as the lead fails at Spiral, NLnet and Catalyst (`04 → ## 8.`). The two can coexist if each application discloses the other, except at O'Shaughnessy. No solo open-source founder was found who raised by leading with a paid team product (`01 → ### 4.5`).

| Route | Time | Equity | Control | Decision it reverses |
|---|---|---|---|---|
| **Accelerator** | 8–15 h to apply, then full time | 2.5–10% at once, more later (`03 → ### 2.3`) | Company, reporting, pressure to grow | Suite free (2026-11-30); maybe Studio fully open |
| **Fund, angels** | 60–120 h over months | About 20% at seed (Unverified) | The same, plus investor rights | The same |
| **Grant** | 8–40 h, then up to 12 months of promised work | None | Scope fixed | NLnet: agent-written code in that part |
| **Setup work** | §5 | None | Clients set the calendar | None (`docs/ai-demand-research/README.md → ### 8.4`) |
| **Paid Studio view** | 250–400 h at least | None | Support; legal duties over staff data | Suite free |

**Stop rules, beyond §5's checks**

| Stop | When |
|---|---|
| Setup work | Month 12: no second paying client (`SIL-12 → ### One effort budget`) |
| A launched library | 60 days: fewer than five strangers still use it. Stars alone do not count |
| Grants | 40 hours in a year, no award |
| Equity | 10 investor conversations, no second meeting: pause for a year |

**Never** form a foreign company before a written offer, move before signed terms, or add a product to rescue another.

## 8. Odds

This fork's own estimates are kept outside this repository. The earlier, published ones are in `SIL-12`; fork 06 found nothing that raises them.

---

## Where the forks disagree

| Point | Conflict | Reading used here |
|---|---|---|
| **RagScene** | 01: weakest fit. 03: second, low confidence. 04: the natural NLnet scope | Different tests. None is a reason to launch |
| **GraphScene** | 03: poor alone. 04: first for a grant now | Compatible: something to ask a grant funder about, not a company |
| **TraceScene** | 01: clearest buyer need. 03: not investable as designed. 04: best topic for Spiral | The need is for analysis, which the design leaves out |
| **What comes first** | 01: adoption. 03: customer evidence. 04: extraction | Customers. Extraction waits for §4's reasons |
| **Studio's distance** | 03: medium | Further: no live data, no team view |
| **Solo founders** | 01: none without adoption. 03: slicer.dev, user count unknown; Modiqo, one named founder | Small exceptions at most |
| **Paradev's licence** | 01: MIT. 03: Elastic | Settled in 03: Elastic at the seed, MIT since 2026-11-04 |

## Open questions

1. Does anyone pay for a risk policy for coding agents, and how much?
2. What share of contacts leads to a conversation?
3. Does Spiral accept a library that sits under a planned paid product, written largely by agents?
4. Can RagScene run without Docker (#205)?
5. May this research inform an NLnet proposal? Referring to AI-assisted planning is allowed if disclosed; generating the proposal's ideas with AI is not (`04 → ## 8.`, `### 3.1`).

## Fork verdict

The suite is not fundable today, and funding may not be worth pursuing. Sell paid setup work first: a risk policy for agent-made changes and the controls behind it. The need is fairly well shown; that anyone pays for it is not. If that fails, the answer is a better channel, a changed offer or a stop, not a library launch. Studio's team features, automation nodes, libraries and long applications all wait for someone outside to ask or pay. Confidence is moderate on the order and low on success.

## Review response

**Must Fix**
1. Applied (§4, §5.2).
2. Applied (§5.2). The day-40 gate is gone.
3. Applied; the figures were later moved out with the rest.
4. Applied (§4). I relied on the review for the two issues.
5. Applied by dropping the claim; the test no longer measures Studio's team view.
6. Applied. The assumptions, pitches, odds and thresholds were moved out of the repository.

**Should Fix**
1. Applied; the hold rule is kept.
2. Applied (§3).
3. Applied: one free pilot, in the notes kept separately.
4. Applied (§6).
5. Applied; two rows added.
6. Applied, except Supermemory in the disagreement table: it had wide adoption, so the forks do not conflict on it. It is covered in §2.3.
7. Applied.
8. Applied; the top is lowered.
9. Applied. Branch A is removed, and 250–400 hours is called a floor.
10. Applied.

**Nice to Have**
1–3, 5–6. Applied. 4. No longer applies.
