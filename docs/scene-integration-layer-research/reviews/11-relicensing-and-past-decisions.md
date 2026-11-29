# Review — 11-relicensing-and-past-decisions.md
verdict: FAIL

Checked on 2026-11-29 against `origin/dev` = `39db386a` and the branch tip `8b53ae97`. Pronouns: no he/she/his/her anywhere in the file; "the maintainer" is used throughout. Nothing to change there.

## Must Fix

1. **§4.1, "No hosted products" row: "The documented large earners earn mostly from hosting: Elastic Cloud about $688M of $1.483B".** $688M of $1.483B is 46%, which is not "mostly". Fork 03, the source cited, says "Nearly half its revenue is its own cloud" (`03-open-core-precedents.md:76`). The row then concludes that excluding hosting "excluded the best-evidenced revenue source". That rests on two venture-scale companies, Elastic and LangChain, and nothing in this file links either to what a solo maintainer can earn. It argues hosting up beyond its evidence (review brief check 4). **Change:** write "nearly half (46%)". Drop "best-evidenced revenue source", or rewrite it as an Inference about large vendors only, with the caveat that fork 07 has to show whether it carries over to a solo maintainer. Keep the row's status at **Open**.
2. **§4.1, F5 row: "Sole authorship holds (300 of 300, §1)".** The fork verdict repeats it: "As sole author with no merged outside code". The 300 is git's author field. §2.2 of this same file says much of the code was written by Claude agents, that "git metadata does not show it", and that "the open question is how much of it is copyrightable at all". PTL's F5 claim is "the copyright is the maintainer's alone" (`docs/paid-team-layer-research.md:168`). Under R3.3 that claim should be narrowed, not marked as holding. The git count shows that no other *person* is an author. It does not show that the maintainer holds copyright in all of the code. **Change:** in the F5 row, set the status to "Narrowed: no other person's code is merged (§1). How much of the code is protected at all is open (§2.2)." In the verdict, replace "As sole author" with "As the only human contributor, with no merged outside code". The conclusion that future versions can be relicensed still stands, because no third party's rights are involved.

## Should Fix

1. **§1 and §4.1: "300 commits on `origin/dev`" against fork 09's "308 of 308".** Both counts are right, for different refs. `git rev-list --count origin/dev` → 300 (= `39db386a`). `git rev-list --count HEAD` → 308: the research branch adds 8 commits, also by the maintainer. **Change:** write "300 on `origin/dev` at `39db386a`", and tell the synthesis that fork 09 counted the branch tip.
2. **§1: "GitHub is the committer of 292 (merges)".** `git log origin/dev --merges` → 0. These are squash commits made through GitHub's web merge, not merge commits. **Change:** write "squash-merged through GitHub's web interface".
3. **§1: "the forks prove it was public by 2026-10-28".** There is earlier evidence. `gh api repos/firu-daniel/devscene/stargazers -H "Accept: application/vnd.github.star+json"` → a star from `gabifasui`, who is not a collaborator (`gh api …/collaborators` → `firu-daniel` only), at 2026-09-10T08:58:32Z. **Change:** write "public by 2026-09-10 (Inference: an outside user starred it). Exact date Unverified". Also note that the second of the 2 stars is the maintainer's own (2026-11-05). That matters for the acquisition and showcase points.
4. **§1 and OQ3: "Whether #211 or #323 reused code from #208 or #256 was not checked".** The check takes minutes, and the task required it:
   - `gh pr diff` on each pair, comparing added lines longer than 25 characters, after trimming:
     - 14 of #208's 123 lines recur in #211;
     - 9 of #256's 260 lines recur in #323.
   - Every shared line is an import or a common idiom: `import test from 'node:test';`, `real_root = os.path.realpath(repo_root)`, `const root = ctx.repoRoot;`, `{ type: 'pull_request', ruleset_id: 1 }`.
   - Neither PR is referenced anywhere under `harness-runs/` or `docs/` (grep for `#208`, `#256`, `XRafik`, `mikemikimike`).
   - Timing: #211 was opened 2026-10-29 08:42 and merged at 13:25, and #208 was closed at 13:29 with the same title. #323 was merged at 19:59, and #256 was closed at 20:00.

   **Change:** report this as Documented: no verbatim reuse beyond idioms. The same features were implemented independently (Inference). Ideas and approach are not protected. Downgrade OQ3 to "Lawyer, only if a buyer's diligence asks".
5. **§2.2 US: "Thaler v. Perlmutter … Documented via search summary; full text not read".** By the file's own rules, that makes it Unverified, not Documented. The Justia URL returns 403 to fetches. The point is also out of date. The Supreme Court denied certiorari on 2026-03-02 (No. 25-449, https://www.supremecourt.gov/docket/docketfiles/html/public/25-449.html; Holland & Knight and Mayer Brown, March 2026). The D.C. Circuit's human-authorship holding is therefore final, and the question of AI-assisted works stays open. **Change:**
   - cite the docket;
   - add the denial;
   - mark the quote Unverified, or quote it from a copy actually read (for example the CADC opinion PDF).
6. **§2.2 EU: relies on a 2025 Jones Day summary of a study the file did not read.** Since then the European Parliament adopted the Voss resolution on copyright and generative AI on 2026-03-10 (2025/2058(INI), text TA-10-2026-0066, 460–71–88; https://howtheyvote.eu/votes/186169, https://communia-association.org/2026/03/10/parliament-adopts-ini-report-on-ai-and-copyright-no-clear-path-forward/). Secondary summaries say it addresses fully AI-generated content against the existing protection criteria. **Change:**
   - add the resolution, marked Unverified until its text is read;
   - say it is non-binding;
   - note that the maintainer's own national law is not covered (a Lawyer point, OQ2).
7. **The fork verdict: "the 2,218 recent unique cloners".** The verdict counts them among the holders of Apache copies. It drops §1's own Inference that most of the clones are automated. For comparison: 29 npm downloads a week and 2 stars, one of them the maintainer's own. **Change:** write "unknown clones, most of them automated (§1)". The argument does not need the number: copies already exist that no one can list.
8. **§4.1 and §5: "The examples are wrong for the purpose … PolyForm Small Business frees companies under 100 people"; "Falls: the … FSL / PolyForm Small Business examples for charging team use".** For FSL this is right. For PolyForm Small Business it is overstated: that licence does charge team use above 100 people or $1M (`04-licensing-delivery-constraints.md:51`, `:60`). Fork 04 says it "fits poorly", not that it fails. **Change:** FSL falls. PolyForm Small Business is "narrowed: it charges only large companies".
9. **§5 "Falls: Port `## 5.` as the case against a graph runtime, which the maintainer has already acted against".** Acting against an observation does not show the observation was wrong. Port §5 says the orchestrator never misrouted a step and that its judgment helped. Moving planning onto a script-driven graph (#495) shows a different preference. It is not evidence about orchestrator reliability. **Change:** move Port §5 to "Superseded by a later choice", and keep it out of "Falls".
10. **§4.1: rows marked "Holds" with no reversal condition ("—"), even though R3.3 says to treat them as possibly wrong.** These are One-way dependency (**P**), Module inside the DevScene repository (**P**), F1, F4, A clone can patch the key, Rejected: FSL, and Port §1 and §3. A preference that "holds" with nothing that could reverse it has been defended, not re-examined. **Change:** give each one a condition. Examples:
    - One-way dependency: a paid feature that needs a hook in the core.
    - In-repository module: measured leakage, or a buyer or licensee asking for separation.
    - Port §3: GraphScene's own `FileStateStore` walk state, which now sits beside the ledger (`devscene-flow-host/src/devscene_flow_host/host/store.py`) and is a second store in a limited sense.
11. **§4.1: "EE licence for the module … F … Holds … None found".** PTL records this as a decision: "decided, a Langfuse/GitLab-style EE licence (maintainer, 2026-11-24)", `docs/paid-team-layer-research.md:265`. It is a **P**, resting on an **F** that only EE or commercial forms charge internal use. Option B's commercial licence is a live alternative in this file's own §3. **Change:** classify it as "P on F grounds", and set the reversal to "option B adopted, or §2.2's protectability problem making a key-gated public folder weaker than private delivery".
12. **§4.1, "Delivery: C first, then A, then B on leakage — P — Holds, open".** "Holds" and "open" contradict each other. **Change:** pick one, and give its reason.
13. **Citations `README.md → ## 3.` and `README.md → ## 4.3` (§4.2, §4.3).** The repository root `README.md` has no such headings. They are in `docs/scene-integration-layer-research/README.md`, the round 2 synthesis, which round 3 rewrites. **Change:** use the full path, or cite the primary sources (#495 in `git log`, `devscene-flow-host/src/devscene_flow_host/commands/planning_driver.py`, #425) so the citations survive the rewrite.
14. **Length: 4,790 words** (`wc -w`), against the brief's 2,000–4,000. **Change:** cut the §2.4 precedent table to rows not already in fork 03 (keep Sentry and CockroachDB), and trim §4.3's engineering rows.

## Nice to Have

1. **§4.1, the offline-key row: "CockroachDB's free tier reportedly requires it; Unverified, secondary".** The primary docs state it. Enterprise Free clusters "will be throttled after 7 days without sending telemetry", and diagnostics reporting is required on Enterprise Free and Trial licences (https://www.cockroachlabs.com/docs/stable/licensing-faqs, https://www.cockroachlabs.com/docs/stable/diagnostics-reporting). **Change:** mark it Documented.
2. **§2.3 Archives: the Software Heritage takedown page** returns an access-denied page to fetches. Leave it Unverified, but state that fact. Software Heritage API → 404 for the origin, and Wayback `available` → `{}`, both confirm §1.
3. **§2.1 Contributions:** add GitHub's Terms of Service §D.6, under which contributions to a repository are licensed "inbound = outbound". It is a second ground, besides Apache §5, for outside pull requests being under Apache.
4. **§3:** the agent-builder route (R3.2, fork 06) has no row of its own. Add one, or say it follows the open-core row.
5. **§2.2 Anthropic:** say which terms bind the maintainer's own use. The Consumer Terms apply if the code was written on a Pro or Max login, the Commercial Terms if through API keys. Both assign only "(if any)" rights (verified: consumer §4 effective 2025-10-08; commercial §B effective 2025-06-17).

Verified as stated:
- Apache-2.0 §2, the last paragraph of §4, and §5 (apache.org).
- GitHub's fork-visibility page ("stay public in a separate network"; "becomes the new upstream repository") and its sensitive-data page (all four quotes).
- GitHub's archive-program page (on by default, opt-out).
- npm's unpublish thresholds and the reuse sentence. `devscene` meets all three: 29 downloads a week, one maintainer, no dependents.
- The Copyright Office NewsNet 1060 quotes and date.
- Google's AGPL sentence.
- HashiCorp, 2023-08-10.
- Sentry's FSL, 2023-11-17.
- CockroachDB, 2024-08-15, the $10M threshold, and patches to 23.1 and later.
- `npm view devscene`: three versions, all on 2026-11-13, Apache-2.0.
- `npm pack devscene@0.7.1`: 245 files (`dist` 130, `templates` 108, `scripts` 3, plus `LICENSE`, `NOTICE`, `README.md`, `package.json`). No `.ts` sources, no `sourcesContent`, no `plugin/`, no Python.
- npmmirror serves all three versions.
- Forks: XRafik created 2026-10-28, mikemikimike created 2026-11-04. mikemikimike's own commit is on branch `fix/237-github-protected-branch-doctor`, not on `main`.
- Clone traffic: 12,794 clones, 2,218 unique cloners.
- Co-Authored-By trailers: 0.
- `CONTRIBUTING.md:5` and `:9`.
- `cli/package.json:14`.
- First commits: `graphscene/` on 2026-11-19 (#429), the flow host on 2026-11-23 (#454).
- The PTL Decision items, `:225`, `:231`, `:270–271`.
- Port `## 2.` (Microsoft Agent Framework "tied to their vendors").
- Walker `## Decided` bullets 1–4.
