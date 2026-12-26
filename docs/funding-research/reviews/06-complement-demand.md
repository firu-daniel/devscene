# Review — 06-complement-demand.md

verdict: FAIL

Checks run 2026-12-18: about 45 outside pages opened (one PDF); 12 web searches and 18 Hacker News queries; code read in this repository (`scripts/`, `plugin/schemas/`, `cli/templates/`) and in Studio's checkout. "Excerpt" below means seen only in a search summary.

## Must Fix

1. **"Companies build this themselves and auditors ask for it" (§1.3, §4.1, verdict) is not what the three sources show.**
   - [Vanta](https://www.vanta.com/resources/using-ai-to-approve-code-changes-at-vanta) and [Fin](https://ideas.fin.ai/p/ai-is-approving-our-pull-requests) built a bot that *approves* pull requests without a human. The log is a by-product, and covers the approved share only: 20–30% at Vanta, over 19% at Fin. Neither describes a record for every agent-written change.
   - [Funnel](https://funnel.io/devblog/the-integration-of-ai-code-reviews-at-funnel) built no evidence tool. It uses Copilot and Cursor Bugbot, and the saved GitHub comments are its audit trail. That is evidence *against* a separate product.
   - *Change:* say two companies built AI approval with logging, and one satisfied its auditor with bought reviewers plus GitHub. Conclude that the need is real, and that the evidence leans towards not buying a separate record. The paid need these posts point to is a policy for which changes may skip a human.

2. **The auditor's answer in the Vanta forum is reported without the parts that hurt the idea.** The [thread](https://community.vanta.com/x/grc/nwnr9uwkwu1y/ai-only-code-reviews-and-soc-2-change-management-e) also says: "Existing artifacts unchanged … only reviewer identity changes", and "SOC 2: AI in review is accepted, provided control activities exist around the AI tool/agent".
   - The four additions are about governing the *reviewing agent* (access, drift, pipeline configuration, thresholds). None is a per-change record of request and plan.
   - The customer request is for Vanta to import Claude Code reviews: a feature of a tool already paid for. Nobody in the thread asks to buy anything.
   - [Amp](https://ampcode.com/notes/thats-not-soc-2-compliant) reports auditors who did not even need pull requests.
   - *Change:* add these points. Move the offer's weight from the record to the risk policy and the controls around the agent. Make clear which customer relayed the auditor: the one who made the feature request, not the "third".

3. **"None found unfunded" (§3) and "nobody was found paying a small seller" miss that small sellers exist.** Found in a few searches:

   | Seller | What was seen |
   |---|---|
   | [CodeAgent Ledger](https://my-codeagentledger.pages.dev/pricing/) | Almost exactly §4.1's product: attribution, checks, approval chain and audit export per pull request. $49, $199 and $599 a month, half that billed yearly. No customer named |
   | [EvidentTrail](https://news.ycombinator.com/item?id=47151920) | GitHub App, agent detection, human-review check, SOC 2 and ISO mapping. February 2026: "no users yet"; 2 points, no comments |
   | Titan Gate, patchwork-audit, notari | Open source, 0–3 stars (GitHub API) |
   | [Gryph](https://github.com/safedep/gryph) | Open source audit trail for coding agents, 186 stars |
   | [Agentic Control Plane](https://agenticcontrolplane.com/) | Run records and approval rules, $100 a month for 25 agents. No revenue published. Also corrects the "None found" in the control row |

   *Change:* add them, and state the consequence. This is no longer "untested". Several people have offered it and no uptake is visible. Their promotion is unknown, so this is weak evidence against, not proof.

4. **The second direction already ships, and its main figure is misread.**
   - §4.2 says CodeRabbit "says it helps teams triage". [CodeRabbit Triage](https://coderabbit.ai/blog/rethinking-pr-triage-from-first-principles) is a product: a P0–P3 queue, a recommended review depth, a reason and a next action, [included in paid plans](https://www.coderabbit.ai/pricing).
   - [Linear](https://linear.app/pricing) includes a review queue on every plan, Free too, and guided reviews from Basic at $10, not only at $16.
   - [Unblocked](https://getunblocked.com/answers/risk-assess-pull-requests-skip-human-review/) scores each change against a risk policy, with a reason.
   - The **68%** is not 68% with no triage. The [report](https://leaddev.com/wp-content/uploads/2026/11/FINALL-AI-Code-Review-Report-2026.pdf) gives 25% who flag every change, **44% who flag high-risk work only** and 24% who flag nothing. The 68% is the last two together.
   - *Change:* correct these and stop calling it a second direction for Studio. Keep it as a question to ask in conversations.

5. **The answer does not give "nobody found paying" its full weight.** §1 calls the change record "the best-supported direction" and §5 gives it a build path; the verdict then puts confidence that it will sell at "low". General compliance revenue is the "Strong" beside it, though §4.1 itself says no budget for agent evidence was found.
   - *Change:* put one sentence first: "No product direction here has payer evidence that a newcomer could reach; the change record is a question to test inside setup work." Rate the area **weak**, with compliance in general as context only.

6. **Comp AI's $997,591 in 30 days is shown without the line beside it.** The same [page](https://trustmrr.com/startup/comp-ai) lists **$24,699 of monthly recurring revenue from 80 active subscriptions**, and a $34M Series A. Most of the 30-day figure is therefore not recurring there; why is not stated (annual or one-off payments are possible).
   - *Change:* give both figures and do not read it as a monthly rate.

## Should Fix

1. **The survey link does not support most of its figures.** The linked page shows 45%, 68%, 38%, 25% and 26%, then asks for a login. The 3%, 56%, 18%, 70%, 67%, 44%, 47%, 84%, 50% and 40% are in the PDF above, and they are correct. Cite the PDF. Add that 325 of 377 finished it, and that a further 25% can trace changes "in most cases", so 81% mostly can.
2. **A change record for teams without DevScene would be thinner than promised.** GitHub gives the pull request, linked issue, reviews and checks. It does not give the plan, or who instructed the agent, unless the team already writes them down. §1.3 promises both. Split the fields into "from GitHub" and "only with agent logs or DevScene".
3. **Detection is weaker than open question 5 says, and DevScene shows why.** Its unattended profile sets commit and pull-request attribution to empty (`cli/templates/claude/settings.autonomous.json`, `attribution`). A GitHub-only tool would miss DevScene's own runs. Say so in §4.1.
4. **The hours need bounds.** 60–100 hours is credible only for a command-line export of GitHub facts for one forge, with no tamper evidence and no reliable detection. 120–200 more for a Studio screen looks low: `devscenestudio/src/main/` has window, log and origin code but no GitHub or harness adapter, and the preload subscriptions do nothing. Fork 05 puts a first paid version at 250–400 hours. Reconcile the two, or label the figure "prototype, not sellable".
5. **The offer promises four agents; the proof covers one.** "Works with Claude Code, Codex, Copilot or Cursor" in two weeks rests on no delivered example, and DevScene is Claude-bound. Limit the first offer to what can be shown, or name the third-party reviewer it would use.
6. **Aikido's €3,500 is a poor price anchor.** It buys a penetration test, a report type auditors already know. No auditor was found accepting this record. Keep the range as an assumption without the comparison.
7. **§6 asserts more than it shows.** No source compares selling a suite with selling one piece. The 30%-four-times sum assumes independent answers, and paid setup removes some of those steps, as §6 says. "No case was found" needs the search behind it. The direction is reasonable; label the whole answer Inference with low-to-moderate confidence.
8. **The two-way test cannot decide it.** With ten a side, 4–0 happens by chance about 9% of the time (two-sided). Fork 05 gives one written pilot of any kind a low chance, so the likely result is 0–0 or 1–0. Use one opening and record objections instead.
9. **The odds are carried over for a different product.** 5–12% was for a paid team view. Either re-estimate for the change record, given Must Fix 1–4, or say it has no estimate of its own.
10. **The Vanta threat is understated.** §5 uses 16,000 customers, the April count. The [December source](https://dealroom.co/news/179991-vanta-hits-400m-arr-adding-100m-in-seven-months/) cited in §2 says more than 20,000.

## Nice to Have

1. **Areas dismissed.** Cost tracking, security, test automation and workflow automation reach fair conclusions. Two gaps: [Tokenome](https://tokenome.ai/) sells agent cost and code provenance (free in beta, $24 a seat a month listed), so cost has a small seller too; and §4.7 should say that n8n-type *service* work, marked as earning in §3, is a route separate from building nodes into GraphScene.
2. **Open question 3 can be narrowed.** A [Cloud Security Alliance note](https://labs.cloudsecurityalliance.org/research/csa-research-note-soc2-ai-controls-gap-20260830-csa-styled/) dated 30 August 2026 says the AICPA had published no AI-specific SOC 2 criteria, and that auditors improvise. The December state was not checked.
3. **Whisper** is a shaky example: its tagline is code review, but its TrustMRR description is of a memory product.
4. **Public repository.** No personal data, secrets or employer detail found; forum posters are not named. One choice for the maintainer: §5 and §6 show future prospects the test script, the price reasoning and the strongest argument against buying. Keep those in private notes if that matters.

## Searches added for the first two directions

| Place | Result |
|---|---|
| Hacker News | Sellers launching, with little response: EvidentTrail 2 points, Titan Gate 1, K9 Audit 5, Gryph 1. No one asking to buy a change record, and no one saying they pay for one |
| Hacker News, rejecting | On AI-only review and SOC 2: "the audits are pretty light" ([thread](https://news.ycombinator.com/item?id=50126552)). One commenter's reviewer did require a second human |
| Hacker News, review pain | Strong: 334 points and 471 comments on review as the bottleneck. Some ask for tools that steer review to the riskiest code. This supports the problem, not a new seller |
| Whiteboard (YC W26), review of very large changes | 59 points. Asked whether it has paying customers; no reply in the copy read |
| Reddit | Searches returned no threads. Not covered |
| G2 | CodeRabbit 4.8 from 26 reviews; complaints about speed and support (excerpt, Unverified). Nothing for change-record tools |
| Indie Hackers | One open-source SOC 2 evidence tool listed, LoxeAI (excerpt). No revenue found |

**Effect on the order.** Keep paid setup first, reworded around a risk policy and controls for agents, with the record as one deliverable. Drop the record as a *product* direction until someone pays for it by hand. Drop the review queue as a build.

Verified as stated: Vanta $400M on 8 December 2026 (secondary source, quoting its chief executive) and $300M with 16,000 customers in April; Vanta's method, dated 10 December, and its evidence-trail tenet; Fin's "labelled, logged, and queryable" and early auditor contact; Funnel taking its plan to its auditor; the Vanta customer's feature request, word for word; CodeRabbit's $100M from $10M "in just over a year", more than 20,000 customers, from $1 a review, and older seats at $30, $60 and $90; the survey's dates, its CodeRabbit sponsorship ([SD Times](https://sdtimes.com/coderabbit-survey-finds-most-engineers-dont-fully-understand-the-ai-generated-code-they-approve/)) and the 3% as the single *biggest* bottleneck; Instify $60 in all; LevelCode $109 and three subscriptions; LLM Gateway $78,764 and 1,386 subscriptions, stale since 7 September; Aikido's round, fivefold revenue and €3,500 test; StepSecurity's growth claim; Kosli's wording and Deutsche Bank; Chainloop's contact-us price; prices for Greptile, Qodo, Bugbot, Kodus, Momentic and QA Wolf; Claude Code Review's $15–25; Claude Approvals' beta limits; the Codex issue (142 thumbs-up, open); ccusage's stars; Studio's `Run` type and sample data; cost in the run record; human reviews written by login (`scripts/remote-run.sh`, for rounds started from a pull request).
