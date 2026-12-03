# Review — 07-linear-business-agents-and-people.md
verdict: FAIL

Checked: 15 repository and Studio claims and 18 web claims, 2026-12-03.

Repository and Studio claims that held:
- SIL 07 → `## 5.`: the three conditions, rule 6 (§A.1, §D.4(a)), and the "PTL F2 is too broad" inference. SIL 07 → `### 4.2 GDPR` exists.
- PTL F2: the three Documented points.
- Studio 09 → `### F3`, and Studio 10 → item 10 ("No Claude sign-in UI; never capture `claude setup-token` output…").
- `02 → §1`: duties attach to the customer's introduction of a system.
- `02 → §4`: BAG 1 ABR 46/15.
- `02 → §7` and `README.md → §3`: rule numbering 1–12.
- `README.md → §8`: steps 3 and 5.
- `05 → §2`: the gates.
- `05 → §4.1`: agents are not billed.
- `05 → §6`: Zalando and Remote.
- `01 → §6` and `01`'s sales-motion inference.
- SIL `_brief.md`: R3.7.

Web claims that held:
- Saarinen, "Sharing growth with the people building Linear", 2026-08-26, linear.app/now. This is a primary Linear source, and every figure is quoted right:
  - "passed $100 million in annual recurring revenue";
  - "More than 40,000 companies now pay for Linear";
  - 177% NRR;
  - "$99 million tender offer" at "a $2.5 billion valuation";
  - "cashflow positive";
  - "more cash in the bank than everything we have raised";
  - the dilution reason;
  - agents in "95% of paid Linear workspaces";
  - agents' share of work "from 3% a year ago to 50% today".
  - The post has no AI-revenue figure, so the 500% claim is rightly Unverified. Enterprise DNA itself gives no link to the founder's post.
- "The profitable startup" (2025-02-21): "almost all of our 100 beta users converted"; "Twelve months after launch, we hit profitability"; "$500k–$1M per employee" as a suggested target.
- Latent Space:
  - "an entirely seat based business" until June;
  - about 170 people;
  - no SDRs;
  - "a very large percentage of the company";
  - "we charge like a little bit on top of that";
  - the free-betas and never-charge-for-free statements.
- AI credits:
  - "provider-published rates, with no markup";
  - sandbox $0.03125–$0.25 per 5 minutes;
  - prepaid balance, card only.
- Cloud coding agent:
  - "secure cloud environment";
  - the default credits route;
  - "Members don't need to enter their own API keys or sign in to the provider";
  - the linked Claude organisation "billed directly by Anthropic, not through AWS, Google Cloud, or Azure";
  - BYOK;
  - Bedrock;
  - a custom endpoint on the Messages API;
  - "Linear still bills for the cloud environment";
  - no subscription login.
- Coding-sessions post (2026-06-11): "frontier models and harnesses like Claude Code or Codex".
- Claude Code legal page:
  - "Unless we've mutually agreed otherwise" exists. It qualifies the whole "preinstalling or running Claude Code in your products" paragraph, both conditions included. The fork's "all 'Unless we've mutually agreed otherwise'" is right.
  - The "pay for, resell, or intermediate" sentence and the key-provisioning sentence are quoted right.
- Commercial Terms (effective 2025-06-17): §A.1 "to power products and services Customer makes available to its own customers and end users"; §D.4(a) "resell the Services except as expressly approved by Anthropic".
- Agent SDK overview: "runs the Claude Code binary"; "Unless previously approved … claude.ai login".
- Claude Marketplace:
  - blog dated 2026-09-23, with "Apply to list it on the marketplace" (Linear is not named in the blog);
  - Linear's listing: "linked billing (beta)", "existing Anthropic commitment or pay as you go", "Providers are responsible for their product descriptions".
- Insights:
  - Business and Enterprise;
  - "Issue count by Assignee";
  - CSV export;
  - links viewable by "anyone else in your workspace";
  - no admin setting to restrict it, so the absence holds.
- Audit log: Enterprise, "Only workspace owners", 90 days, IP and country.
- Changelog 2026-10-08: spend "by team, feature, user, or loop"; limits at workspace, user or loop level.
- developers/agents: "`delegate`, not the `assignee`"; "humans maintain ownership".
- Compound Law (2026-01-29, Berlin): the §87 BetrVG and "Engage your works council early" quotes. The note is generic, as labelled.
- Works-council search: my own German search ("Linear app Betriebsrat Betriebsvereinbarung Insights Mitbestimmung") also found no Linear-specific material. The absence holds.

## Must Fix

1. **The Studio conclusion omits the terms' explicit subscription carve-out, and misses what actually bars Claude in Studio.**

   **The carve-out.** The legal page's credential section ends: "Nor does it prevent an end user from signing in to the unmodified Claude Code binary with their own Claude subscription, including where a platform hosts Claude Code as described under *Can customers offer Claude Code in their products?*" (fetched 2026-12-03). The fork's two sources already record this sentence:
   - SIL 07 → `## 5.`, rule 3;
   - Studio 09's TL;DR, which builds DevScene's whole credential model on it.

   The fork leaves it out, and three statements fall with it:
   - §2.3, L5: "Linear does not offer it, consistent with 'Anthropic does not permit third-party developers to offer Claude.ai login'". The terms permit an end user's own sign-in to the unmodified binary on a hosting platform. Linear's omission is a product choice, not something the terms compel. What is barred is the *vendor* offering Claude.ai login or handling the tokens.
   - §2.4: "Linear confirms it, since even Linear offers no subscription login". That does not follow.
   - §2.4 and the verdict: "an in-app agent on the user's own API key is open in principle". The published route is wider than API keys. The user's own unmodified `claude` may also run on the user's own subscription, signed in through Anthropic's own flow. That is how DevScene itself runs (Studio 09 TL;DR). It is subject to Studio 09's open question (a): does "Developers … should use API key authentication" reach a tool that spawns the stock CLI?

   **What actually bars it.** The fork treats Studio's position as purely a terms decision, but it is not:
   - "never spawn `claude`" is Studio's security invariant. It comes from `research/product-startup-research/10-recommendation.md` item 3 ("Child-environment allowlist; never spawn `claude`", from 08 §3.2). It is enforced by `research/architecture-research/05-security-architecture.md`, rows 3 and 10 (`KnownExe` excludes `claude`, plus a CI grep).
   - "No embedded Claude chat" is an Issue #1 product decision (Studio 09 F3, item 7).

   So "what an in-app agent on the user's own key would need" is incomplete. It would also need those two Studio decisions reversed, with the security case 08 made for keeping `claude` out of the app's spawn surface answered.

   **Change:** quote the carve-out, and correct L5 and the "Linear confirms it" line. Restate the narrowing as two parts:
   - (a) The terms permit the user's own unmodified `claude` on the user's own API key, cloud credential or subscription. The app never offers sign-in or touches tokens. Studio 09's question (a) stays open.
   - (b) Studio's ban also rests on its security architecture and on Issue #1, which this fork does not reopen.

   Then check whether "narrow" still describes the verdict. Studio's own decision text is already narrower than "the app can never run a Claude session" on the terms side. Its breadth comes from security.

2. **The case for deferring the policy lock misreads `02`'s rule 4 and rests on evidence that was not found.**
   - **Rule 4 does not require signing.** §3.3 and the verdict call rule 4 "the signed policy lock" and propose "a visible, repository-held policy file without signing" as the easier first version. Rule 4 already allows "a signed file **or** … a protected file in a repository whose changes the works council can see" (`02 → §7`, rule 4; `README.md → §3`, rule 4). The proposed deferral is rule 4's second option, not a departure from it. The hard part `02` names is "a policy the manager cannot edit" on a desktop app (`02 → §6`, Inference 2), and a repository file only meets that if it is protected.
   - **"Buyers accept a tool with no lock" has no evidence.** The fork found **no** account of any German or Austrian customer agreeing Linear with a works council (§3.2). Open question 7's "given that it accepted Linear with none" asserts a fact the research did not find.
   - **The argument runs against itself.** The fork argues that Linear is the wrong comparator for an analytics product, then uses Linear's lack of a lock to defer the edition's lock. The comparator the fork itself names, DX, ships a support-only re-enable, which is a lock (`02 → §6`).
   - **"Features no buyer has yet asked for" proves nothing.** No buyer has been asked anything yet (`README.md → §8`, step 3).

   **Change:** drop "Linear shows buyers accept a tool with no lock" and OQ7's premise. State that rule 4 already permits a protected repository file. Say whether the fork recommends anything beyond rule 4's existing second option. If it does not, the verdict's "the signed policy lock can wait" becomes "ship rule 4 with the protected-repository option first". Mark that as Inference, with **Lawyer** and a works-council test (`02` OQ5).

## Should Fix

1. **The markup conflict is resolved the wrong way.** §1.1 explains the COO's "a little bit on top" as "the interview probably predating or loosely describing the August change". The Latent Space episode is dated Nov 19, with 2026 changelog links on the page. That is three months **after** the 2026-08-20 "no markup" change, and two weeks before the docs were read.
   - The predating explanation is wrong.
   - The two sources genuinely conflict at the same time.
   - The verdict's "margin, per its own docs, sits in sandbox time rather than tokens" should carry that conflict, not settle it.

   Keep OQ4. Remove "predating". Add that the COO spoke after the docs change.

2. **The harness is labelled Unverified, but the docs name it, and the verdict drops a qualifier.**
   - The cloud-coding-agent page says the agent "turns issues into draft pull requests using Claude Code or Codex", and bills "Model usage for Claude Code coding sessions" to the linked organisation. That is Documented, not merely "harnesses like Claude Code" from the blog.
   - This strengthens §2.3's L1 reading. If Linear runs Claude Code, the legal page's condition applies whatever Linear's API-customer status. The §A.1 "ordinary API customer" route covers only a non-Claude-Code harness on the Messages API, which the docs give no sign of for Claude models.
   - The verdict also says "its default route … is barred". The default model is GPT-6 Sol, so the point concerns **Claude models on default credits**. Say so.

3. **Swarmia is misdescribed.** §3.3 says the comparators "DX and Swarmia … do ship anonymity thresholds and a works-council mode (`02 → §6`)". `02 → §6` says Swarmia ships a per-person "Developer Overview", which a customer must email the vendor to switch off. Only DX documents a threshold (3) and de-identification for works-council agreements. Fix this to "DX ships …; Swarmia offers a vendor-side off switch".

4. **The price anchor is argued down beyond its evidence.** §1.2 says "a DevScene-only view must sit well below [$10–16] per head (`05 → §7`)". No source shows that buyers anchor an add-on's price on the tracker seat. `01` documents engineering-intelligence tools selling at $9–59 per developer **on top of** trackers, and `06` OQ8 leaves the anchor open. Make this an Inference with both anchors named, or cut "must".

5. **"Linked billing needs partner status" is stated flatly in §2.4.** In §2.3 it is open (**Anthropic**). The Marketplace blog does not mention linked billing. Only Linear's listing does. Keep it as an open question in §2.4 too.

## Nice to Have

1. **Attributions.**
   - "Linear still bills for the cloud environment" is on the cloud-coding-agent page, not the AI credits page. The AI credits page says "Sandbox runtime still uses Linear AI credits".
   - The usage explorer is for "Billing admins and owners", not "Admins" (§3.1 table).
2. **The $500k–1M "target Saarinen set"** is advice to startups in general ("startups target"), not a target Linear set for itself.
3. **Length.** About 3,600 words, against `_linear_brief.md`'s 1,500–3,000. §1.2's table and §3.3's last two bullets can be shortened. The opening, the open questions (numbered, each with who answers) and the verdict (7 sentences, confidence stated) all comply.
