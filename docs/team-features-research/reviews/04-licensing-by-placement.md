# Review — 04-licensing-by-placement.md
verdict: FAIL

Checked: 17 repository claims and 17 web claims, on 2026-12-04. What held:
- **Harness authorship.** All 319 commits are by "Firu Daniel": 311 have GitHub as committer and 8 the maintainer, with no merges and no `Signed-off-by` trailer. The maintainer is the only collaborator. The first 100 PRs are 99 by `firu-daniel` and 1 by Dependabot (#367, open). The forks are `XRafik` (2026-10-28) and `mikemikimike` (2026-11-04).
- **npm.** `devscene@0.7.2` was published 2026-11-30T12:04Z under Apache-2.0. It has 358 files, 87 of them under `dist/python/` (`graphscene`, `devscene-flow-host`). SIL-11 was committed on 2026-11-29 and says the Python packages are "in no npm release yet". So the claim that SIL-11's window has closed is correct, and the fork deserves credit for catching it.
- **Studio.** `package.json:2-9` (Apache-2.0, private, 0.0.1) is correct. `NOTICE` and the empty release list hold. `admin-devscene` was created 2026-11-27, has write access, and authored the merged PRs #21, #23, #26 and #27. There are three `github-actions[bot]` co-author lines. D2 is at `10-recommendation.md:228`, and 09 F8 supports the SignPath line.
- **Repository citations.** `LICENSE:66-71`, `:106-128` and `:130-136` are correct, as are `NOTICE:2`, `CONTRIBUTING.md:9` and R4.2 at `docs/scene-integration-layer-research/README.md:40`. PTL's "accepted weak point" and "free core that already does everything" quotes hold. So do SIL-04 → `### 4.2` ("first and better") and SIL-11 → `### 2.3` / `### 2.4` / OQ6.
- **Web.** These texts and facts are correct: the GitLab EE text, the n8n `LICENSE.md` (Sustainable Use and `.ee.`), the ELv2 key clause and the BSL 1.1 four-year and all-versions termination clauses. FSL's "anything … except undermine its producer" and two-year conversion hold, as do PolyForm Shield ("compete even when provided free of charge") and Google's AGPL policy. The Elastic blog (2024-08-29, "another license option next to ELv2 and SSPL") checks out. So do the Redis AGPL addition (Register 2025-05-01; the InfoQ quote doubting users return), IBM/HashiCorp at $6.4B, the Grafana relicence (2021-04-21, "Plugins, agents, and certain libraries") and Sentry FSL (2023-11-17). Cal.com is also correct: 2026-04-15, Cal.diy under MIT, with "Organizations and Teams" including PBAC, "Insights" and "Booking Audit" removed.
- **Brief compliance.** The fixed opening and closing are present.

## Must Fix

1. **The licence menu leaves out licences this repository already sorted, and its "only EE, BSL, ELv2, closed" conclusion is wrong.**
   - **What §2 says.** The bullet "Strip the key and use internally" says that "only EE, BSL, ELv2 (key code only) and a closed binary make it unlawful", and claims this "sharpens SIL-04's verdict". Decision 3 then names the candidates on that basis.
   - **What SIL-04 already covers.** SIL-04 → `### 2.1` (`04-licensing-delivery-constraints.md:49`, `:61`, `:208`) covers several licences that do charge internal use, or charge for key-gated features:
     - the **Fair Core License**;
     - **PolyForm Noncommercial**;
     - **PolyForm Small Business** above its threshold;
     - a **commercial licence with source** (the Sidekiq shape, SIL-04 → `### 2.2`).
   - **What fcl.dev and fair.io show (both checked today).**
     - fcl.dev: FCL is a Fair Source licence, "a mostly-permissive non-compete … license that eventually transitions to Open Source after 2 years". It protects key-gated features: "provisions that protect those features from unauthorized access". It was drafted by Heather Meeker and is used by Keygen.
     - fair.io/licenses: FCL is listed as the Fair Source variant "that includes license key support".
   - **Why it matters here.** FCL is the one form that makes key-stripping a breach and still converts to Apache or MIT. The brief asks for "FSL / Fair Source" explicitly, and FCL is the Fair Source answer to R4.2. Decision 3's statement that "FSL … [is] not a candidate" may be true of FSL, but it leaves FCL unnamed.
   - **Change:**
     - Add FCL rows to the §2 table and the §3 S table: key-gated code is a breach to strip, and it converts after two years, which is PTL's stated objection.
     - Add PolyForm Noncommercial / Small Business and commercial-with-source rows.
     - Correct the "only …" sentence, and drop "sharpens SIL-04". SIL-04 reached this sort already; this fork applies it to team code.
     - Restate decision 3's menu.

2. **The fork ranks H down and drives decision 1 on "free for ever", which breaches R4.1.**
   - **The text.** §3 H says "H is also where an Apache mistake is permanent". §4.1 says "becomes Apache for good". §6 says "each such merge is free for ever". Decision 1 keeps team logic out of the harness *because* of the irrevocable grant. The verdict calls H "the placement that costs the most options".
   - **The ruling.** R4.1 (`docs/scene-integration-layer-research/README.md:39`) keeps the fact (received copies keep Apache) but says: "They are not treated as a transition cost. New versions soon make past code worth little", and "Where a fork … ranks a route down because 'anyone may take the last Apache commit', read it as a cost of the current licence, not a block on the route."
   - **Why this is a framing breach.** The fork's main reason for ranking H last is the cost R4.1 tells it not to count as decisive.
   - **Change:**
     - Restate the H cost as R4.1 frames it. Team logic merged under Apache stays free in the versions that shipped. A later version can move it to EE, FCL or a closed licence. What remains against H is the real licensing problem: the check runs in templates the adopter edits (§1, PTL).
     - Recast decision 1 as a sequencing preference ("cheaper to decide the licence first"), not a rule that team logic stays out of the harness.
     - Re-check §6's "No, for what shipped" cell against R4.1.

3. **The verdict says R4.2's test "is met legally under S, P". The fork's own §3 shows that under P and S the paid gate can be bypassed lawfully.**
   - **The fork's own reasoning.**
     - Under P, enforcement runs in Apache primitives on the adopter's Actions (§3 P).
     - The role-to-permission result must reach that path as something the primitive reads: a config value, an actor list or a GitHub signal.
     - Any team can set that by hand or with a script, without Studio. §3 P says so itself: "A rival can write a role mapping or a script that sets the approval signal". §3 S calls a free rival view "a substitute, not an infringement".
   - **What that means for R4.2.** The licence protects Studio's code, not the gate. That is not "a governance or enterprise variant [that] can still hold" against clone-strip-resell. It is a different claim: the paid value is in the UI and analytics, and the enforcement is free.
   - **Change:**
     - In the verdict and in §6 ("Charge internal team use later — P: Yes"), say what is chargeable under P: Studio's views, mapping UX, analytics and audit. The approval or permission gate itself is not chargeable, because it is Apache and reachable without Studio.
     - Then re-check whether "licensing slightly favours P" still holds over H-with-EE or FCL, where the gate itself is the licensed code.
     - The option-keeping argument for P (§6) can stand. The "R4.2 is met" claim cannot, in its current form.

## Should Fix

1. **The ELv2 row is wrong in the "Resell, or give away a stripped copy" column.** ELv2 allows redistribution except as a hosted service. But a *stripped* copy breaches "You may not move, change, disable, or circumvent the license key functionality … or remove or obscure any functionality … protected by the license key" (elastic.co/licensing/elastic-license, checked today). Write: unmodified resale allowed; stripped copy a breach; hosting a breach.

2. **#28 is misquoted, and the proposed narrowing must say "approvals" explicitly.**
   - Decision 5 puts "the harness knows nothing" in quotation marks as #28's wording. #28 actually says (`gh issue view 28`, line 5): "It reports run statuses and has no knowledge of columns, roles or approvals". Line 12 says: "The harness cannot know about roles, permissions or approvals."
   - An approval-wait primitive conflicts with that text directly. "Must not be read as" is not enough.
   - Quote #28 exactly, and propose wording that replaces "approvals" with "approval policy". For example: "the harness may wait for an approval signal; it does not know who may give it".

3. **Hosted enforcement is missing as a licence-free option.** The brief weighs hosting, it does not veto it (`07-hosting-reconsidered.md`). SIL-11 → `## 3.`, hosted row, notes that "a service needs no source licence".
   - A DevScene-operated GitHub App posting a required status check, or recording approvals, would put the paid gate on a path no adopter holds the code for. That is the one shape where "strip the key" does not arise.
   - It also sits on the Actions and label path that fork 01 identifies as the real enforcement point.
   - The fork mentions only "a hosted view (SIL R9)". Add a row to §3 and §6 (hosted gate: licence n/a; cost: operator risk, Anthropic-terms check), labelled Inference, even if it is ranked down.

4. **Three web claims say more than their sources, or quote them wrong.**
   - **Elastic, "binaries unchanged".** This is marked Documented, but the 2024-08-29 post does not say it. Remove it or mark it Unverified.
   - **OpenTofu, "Linux Foundation project in September 2023".** The cited OpenTofu fork post (2023-08-25) gives no date for joining the Linux Foundation. Cite the Linux Foundation's announcement, or mark it Unverified.
   - **n8n.** The real wording (blog.n8n.io, 2022-03-17, checked today) is "created some ambiguity and confusion", not "confusion and uncertainty". Correct the quote and mark it Documented.

5. **"Merged means published within minutes" rests on the wrong fact.**
   - `CONTRIBUTING.md:3` describes `main` mirroring `dev`. The point is stronger and simpler: `dev` is itself a public branch, so a merge is already distribution under Apache.
   - The npm release, which reaches registries and mirrors, is a separate step. 0.7.2 on 2026-11-30 is still the latest, despite many merges since.
   - Separate "public on GitHub at merge" from "on npm at release". The second is what SIL-11's window argument was about.

6. **Studio's authorship facts are incomplete.**
   - `git log --all` shows 22 commits, not 20. One extra is `b8f74bf`, an off-`dev` commit for #27 that has `admin-devscene` as both author and committer.
   - One commit carries `Co-authored-by: Firu Daniel`. That line bears on who wrote the `admin-devscene` PRs, and it should sit beside the three bot co-author lines.
   - Neither fact changes OQ1, but §4.2 presents its table as complete.

## Nice to Have

1. **Length.** About 4,800 words including tables, above the brief's roughly 2,000–4,000. §5 restates HashiCorp, Elastic, Redis and Sentry, which SIL-11 → `### 2.4` and its fork 03 already cover. A one-line pointer plus the new rows (Cal.com 2026, Grafana, n8n) would save about 400 words.
2. **The PR sample.** "First 100" PRs are the *most recent* 100 of more than 500. Say so, and rely on SIL-11 → `## 1.` for the full outside-PR history (#208, #256).
3. **The §2 column header.** It says "Strip the key …", but BSL, FSL, Shield and AGPL have no key concept. Something like "Use inside one company without paying" fits every row.
4. **The AGPL network-use point.** "Nobody interacts … remotely" could note one possible exception: Studio later gaining a hosted view, where §13 would start to matter. It is relevant to the hosted option in Should Fix 3.
