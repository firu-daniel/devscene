# Review — 03-github-and-ci.md
verdict: FAIL
Checks run 2026-12-21: 26 repository citations checked; 16 web fetches (2 more were redirects, 1 a 404); 2 web searches; 19 read-only `gh api` GET / GraphQL calls on `firu-daniel/devscene` and the tools' repositories (no token printed).

## Must Fix

**MF1. "There is no labelled ground truth, so precision and recall are unknown" (§3) is out of date.**
Evidence: https://arxiv.org/html/2601.14455v3 (v3, 19 Oct 2026, the current version). The authors hand-labelled 54 workflows (448 weaknesses, 330 of them unpinned dependencies). On the classes the two tools share, poutine scored precision 0.57 and recall 0.11, and zizmor scored precision 0.23 and recall 0.59. The recommendation is also tiered. The base is actionlint plus poutine. Then add one unpinned-dependency scanner: frizbee, pinny or scharf. Semgrep is an "advanced" addition, not part of the base.
Change: read v3 and cite it instead of v2. Replace the ground-truth sentence and the recommendation sentence. Use zizmor's 0.23 precision in G1 to weigh how many false positives users will get, which the brief asks for under "Does it work".

**MF2. The claim that agent-in-CI configuration "has no dedicated linter" and that "no tool checked in this pass owns it" (§3, §4, G3, verdict) is false.**
Evidence: `gh-intel/sisakulint`, Apache-2.0, pushed 2026-12-21, 54 stars. It is a deterministic Go linter with `actions/rules/aiactionunrestrictedtrigger.go`, `aiactionexcessivetools.go`, `aiactionpromptinjection.go`, `aiactionunsafesandbox.go` and `aiactionexecutionorder.go` (`gh api 'repos/gh-intel/sisakulint/git/trees/HEAD?recursive=1'`). There is also Trail of Bits' `agentic-actions-auditor` (https://trailofbits.com/skills/agentic-actions-auditor/), in `trailofbits/skills`, CC-BY-SA-4.0. It is an agent skill rather than a linter, and it covers claude-code-action, run-gemini-cli, codex-action and ai-inference. zizmor does have no AI audit (https://docs.zizmor.sh/audits/).
Change: add both tools to the §3 table with their licences. Rewrite the §3 third bullet, the §4 inference and the verdict sentence on "lack a maintained owner". Change G3 to "own, or wrap sisakulint", and weigh the case to own against sisakulint's small adoption and young age rather than against nothing.

**MF3. Wrong fine-grained permission for webhooks, so G10 cannot run on the proposed profile.**
Evidence: https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens lists `GET /repos/{owner}/{repo}/hooks` under "Webhooks" (read), not "Administration". The §2 row "Deploy keys, webhooks, self-hosted runners → Administration (read)" is wrong for hooks. The "Shared requirements" profile (Metadata, Administration, Actions, Dependabot alerts, Secret scanning alerts) also leaves out Webhooks (read), which G10 needs, and Secrets (read), which G9 and the §2 secrets row need.
Change: split the §2 row. Add Webhooks (read) and Secrets (read) to the profile, or mark G9 and G10 as needing them.

## Should Fix

**SF1. The "more than 23 000 repositories" figure for tj-actions is attributed to CISA, and CISA does not state it.**
Evidence: the CISA alert at the cited URL gives the dates (12 Mar 00:00 to 15 Mar 12:00 UTC 2025) and both CVEs, but no repository count.
Change: cite the source of the count (StepSecurity's report, labelled vendor), or drop it.

**SF2. The meaning of `RepositoryRole` id 5 can be settled now. It is marked Unverified, and it is open question 5.**
Evidence: `gh api graphql` on `repository.rulesets.bypassActors` returns `{"bypassMode":"PULL_REQUEST","repositoryRoleName":"admin","repositoryRoleDatabaseId":5}` for `dev-protection`.
Change: mark it Documented (API, 2026-12-21) in §5's gap table and drop open question 5. Note for G4 that GraphQL `repositoryRoleName` gives the role name without a hard-coded id map.

**SF3. The default-branch row says the mismatch matters "none for security". That is wrong, and the row does not say which value is right.**
Both values are right, for different things:
- GitHub's default branch is `main` (API `default_branch: main`). It is the copy GitHub runs for `schedule`, `issues`, `issue_comment` and `pull_request_target`. The repository says so itself: "schedule fires only from the default branch's copy, the default branch is main" (`.github/workflows/supply-chain.yml:21-22`).
- `"defaultBranch": "dev"` (`devscene.config.json:4`) is DevScene's integration branch: "The branch work starts from and merges back into" (`docs/config.md:120`).

Security consequence (Inference): a workflow fix merged to `dev` is not live for those events until it is published to `main`. That is the class of the Nx row in §1, where the bug survived on a branch other than the fixed one. For GuardScene, the consequence is that a check must read GitHub's `default_branch`, never a project's own config.
Change: rewrite the row along these lines.

**SF4. Coverage gap in this repository's settings: `publish` is a protected branch with no remote rule.**
Evidence: `devscene.config.json:5-8` lists `"publish"` in `protectedBranches`. The `publish` branch exists, and `gh api repos/firu-daniel/devscene/rules/branches/publish` returns `[]`. `publish-main.yml` pushes to it with `contents: write`.
Change: add a row to §5's gaps table. Note that any writer or `repo`-scope token can force-push the staged publication that a human then merges onto `main`.

**SF5. The length is 4 975 words (`wc -w`), against a brief of about 2 000 – 4 000.**
Change: trim. §5's rendered-workflow bullets and the §2 commentary repeat fork 01's inventory.

**SF6. Allstar's mode is misstated.**
Evidence: the README (https://github.com/ossf/allstar) says that after the hosted app's retirement you run Allstar yourself "as a GitHub Action" or "as a service daemon".
Change: replace "GitHub App" and "the adopter self-hosts it" with those two modes. A GitHub Action route is relevant to open question 7.

**SF7. PromptPwnd and the Clinejection download count rest on secondary or vendor sources that are not labelled as such.**
Evidence: the PromptPwnd source is Aikido's vendor blog, published 4 Dec 2025 (no date is given in the file). Its only demonstrated exploit is a Gemini CLI proof of concept that Google fixed. It calls Codex vulnerable only with `allow-users: "*"` plus a misconfigured `safety-strategy`, and the default is safe. For Clinejection, Khan's primary post (https://adnanthekhan.com/posts/clinejection) gives no download count for 2.3.0, so "about 4 000" comes from CSA only.
Change: give the date, label PromptPwnd as vendor research, narrow "the same class across …" to what was shown, and mark the download count as secondary.

**SF8. G5 finds publishing jobs by `id-token: write`, which will produce false positives.**
That permission is also used for cloud OIDC (fork 07) and for artifact attestations (Inference from GitHub's OIDC and attestation docs).
Change: key G5 on publish steps (`npm publish`, `pypa/gh-action-pypi-publish`, `twine upload`, `gh release`) or on a tag trigger combined with `id-token: write`, not on the permission alone.

**SF9. G12 relies on `X-Oauth-Scopes`, which only classic and OAuth tokens return.**
Fine-grained PATs and App tokens return none (Inference from GitHub's token docs; the fork measured only a classic token).
Change: add a "not applicable: not a classic token" outcome, so that the absence of the header is not read as "no scopes".

## Nice to Have

**NtH1. The Legitify quote is misquoted.**
The README says "Fine-grained personal access tokens are currently not supported." (`gh api repos/Legit-Labs/legitify/readme`). Change: quote it exactly.

**NtH2. One line range is off by one.**
`devscene-control.yml:382-383` should be `:383-384`: line 382 is the step name, and the `IN_OAUTH` and `IN_API` env lines are 383-384. Change: fix the range.

**NtH3. The `publish-main.yml:12-13` comment is confirmed different from the live setting, but "stale" assumes which side is wrong.**
The comment says "whose only bypass actor is the admin role". The API shows `main-protection` with `bypass_actors: []` and `current_user_can_bypass: never`. The bypass may have been removed deliberately and only for now.
Change: say "differs from the live ruleset" and add it to Open questions for the maintainer to say which is intended.

**NtH4. The `restrict_untrusted_prs` row understates what the input does.**
It restores `.claude/`, `.mcp.json`, `.claude.json`, `.gitmodules`, `.ripgreprc`, `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md` and `.husky/` on pull requests. For authors without write access, the base it restores from is the default branch ([docs/security.md](https://github.com/anthropics/claude-code-action/blob/main/docs/security.md)).
Change: list the paths, or say "Claude configuration paths".

**NtH5. The "Agents Rule of Two" comes from Meta, and Microsoft's post links to it.**
Change: attribute it as "Meta's Agents Rule of Two, applied by Microsoft".

**NtH6. zizmor's latest release is v1.33.1, while DevScene pins 1.30.1.**
Evidence: `gh api repos/zizmorcore/zizmor/releases/latest`. The pin is three minor versions behind, so `dangerous-checkout` (v1.33.0) is not run on the render.
Change: state this as a DevScene gap in §5.

Verified as stated:
- **Repository citations:**
  - `branchProtection.ts:6-8` (the "unreadable" rule), `:14-16` ("Not graded: ruleset bypass actors…"), `:35-41` and `:143-177` (the admin-exemption note)
  - `checks.ts:3530` `branch-protection`, `:3115` `remote-github`, `:2824` `remote-execution`, `:3403` `forge`, `:6801` `job-surfaces`, `:430` and `:444` (the endpoint constants), `:3341-3360` (the `can_approve_pull_request_reviews` read, graded for function only; `default_workflow_permissions` is read nowhere in `cli/src/doctor/`)
  - `release-npm.yml:1-6`, `:8-9`, `:12-14` (`tags: ['devscene--v*']`), `:18-20`, with no `environment:` in the file
  - `publish-main.yml:12-13` (text as quoted)
  - `devscene-run.yml:23-27`, `:186`, `:238`/`:481`, `:517`, `:650`, `:745`, `:874-875`
  - `devscene-control.yml:82-85` and `:96-97`
  - `remote-run.sh:7675` (`--tools Read,Grep,Glob --restricted`, `--strict-mcp-config`)
  - `github-run-control.md:411-418` and `:434`
  - `check-rendered-workflows.mjs:12-15`, `:51` (`'1.30.1'`), `:50-67` (8 `RESIDUAL` entries: 6 `artipacked`, 2 `adhoc-packages`)
  - `supply-chain.yml:80-101`
  - `remote-execution.md` → `## 11. Security` (the quoted bold heads, `DEVSCENE_GIT_TOKEN` never referenced in `run`, `push-branch.sh` refusing workflow-file and credential commits, the self-hosted runner warning)
  - `github-integration-research.md:140` (S4, 403)
  - `task_18_plan.md:8`
  - no `SECURITY.md` at the root
- **Fork findings re-checked on `firu-daniel/devscene` (API):**
  - two branch rulesets only, `dev-protection` and `main-protection`, with GraphQL showing no TAG target, so there is no tag ruleset
  - 0 environments, while tags `devscene--v0.7.0`–`v0.7.2` exist
  - `sha_pinning_required: false` with `allowed_actions: all`
  - private vulnerability reporting `{"enabled":false}`, and `isSecurityPolicyEnabled: false`
  - `default_workflow_permissions: read`, `can_approve_pull_request_reviews: false`
  - fork-PR approval `first_time_contributors`
  - immutable releases disabled
  - code scanning `not-configured`, with `actions` offered
  - `security_and_analysis` exactly as tabled
  - 39 open Dependabot alerts: 2 high, 11 medium, 26 low
  - default branch `main`
- **Web claims:**
  - the 15 Aug 2025 changelog (`!` blocking, SHA pinning), and `sha_pinning_required` as a response field of `GET /repos/{o}/{r}/actions/permissions` (https://docs.github.com/en/rest/actions/permissions)
  - execution protections GA on 17 Sep 2026: actor and event rules at enterprise, organisation and repository level, evaluate mode, REST API; the endpoint path is not on the changelog page, so the fork is right to leave it Unverified
  - `pull_request_target` blocked by default in public repositories from 2 Dec 2026, with private and internal repositories unaffected
  - arXiv 2601.14455 (Fares, Gamage, Baudry; v1 20 Jan 2026; 9 scanners, 2 722 workflows, 10 classes), and the zizmor/poutine counts 3 620/125 and 1 778/107, poutine alone at 121 KVCW findings, zizmor's CFW/KVCW audits at zero, actionlint alone on runner compatibility, ggshield alone on entropy
  - the Fine-grained permission column: Administration (read) for the `actions/permissions*`, `code-scanning/default-setup`, `immutable-releases`, `vulnerability-alerts`, `automated-security-fixes`, `keys`, `runners` and classic-protection endpoints; Metadata for `rules/branches` and `private-vulnerability-reporting`; Actions for `environments`
  - the rules API: `bypass_actors` returned only to users with write access to the ruleset, `includes_parents` true by default, and `rules/branches` excluding evaluate and disabled rulesets
  - licences: zizmor MIT, poutine Apache-2.0, Legitify Apache-2.0 (last push 2026-08-31, no fine-grained PATs), Allstar Apache-2.0 with the hosted app retired, Scorecard Apache-2.0, actionlint MIT, harden-runner Apache-2.0, octoscan GPL-3.0, claude-code-action MIT
  - Clinejection: `claude-issue-triage.yml` (21 Dec 2025), disclosed 9 Feb 2026, `cline@2.3.0` on 17 Feb 2026 with an unrevoked npm token, `allowed_non_write_users: "*"`, Bash/Write/Edit granted, the issue title in the prompt, Cacheract and the 20 Nov 2025 LRU eviction
  - Microsoft, 5 Jun 2026: the Read tool reading `/proc/self/environ`, reported 29 Apr 2026, fixed 5 May 2026 in Claude Code 2.1.128
  - GhostAction: from 2 Sep 2025, `github_actions_security.yml`, 3 325 secrets, 817 repositories
  - the claude-code-action `docs/security.md` quotes on `allowed_non_write_users`, `allowed_bots`, `show_full_output`, `include_comments_by_actor` and "Auto mode is a review, not a boundary"
- **Framing:** no reopened decision. The DevScene mappings (`doctor`, `init`, a refusal before an unattended run) stay on DevScene's side, and no check names a DevScene concept.

## Re-review
verdict: PASS
Checks run 2026-12-21: the revised file read against all 18 findings; 2 fetches (arXiv v3, both halves); 4 read-only `gh api` calls (sisakulint's first commits of its rules, its latest release, zizmor's stars).

All 18 findings are resolved as the `## Review response` claims.
- **MF1 resolved.** These v3 figures match the paper (https://arxiv.org/html/2601.14455v3):
  - zizmor: P 0.23 / R 0.59 on the shared classes, R 0.71 on permissions, injection and triggers, and P 1.00 / R 0.14 on unpinned dependencies
  - poutine: P 0.57 / R 0.11
  - actionlint: P 0.44 / R 0.25
  - frizbee 1.00 / 0.73, pinny 0.99 / 0.87, scharf 0.99 / 0.90
  - Scorecard: P 0.61 / R 0.60
  - Semgrep: about 28 s per workflow
  - the tiered recommendation
- **MF2 resolved.** Both rule files were first committed `2026-11-23T11:39:39Z`, and the latest release is `v0.4.5` of `2026-12-04T18:33:35Z` (`gh api repos/gh-intel/sisakulint/...`). The five rule names match the repository tree. The licence is Apache-2.0, with 54 stars. G3 and the verdict are now framed as wrap, contribute or own, and the evidence supports that.
- **MF3 resolved.** Webhooks (read) and Secrets (read) are in the §2 table, in G9 and G10, and in the least-privilege profile.
- **SF1–SF9 and NtH1–NtH6 resolved.** zizmor has 7 366 stars, so "7.4k★" holds. The `publish-main.yml` row matches the maintainer's ruling: the comment differs from the live ruleset while the bypass is removed for now.

### Should Fix

**SF10. Two sentences attributed to the paper are stronger than its text.**
§3 says "The authors stress that no combination is complete, and that scanners analyse only first-level reused actions." The paper's Conclusion says "current scanners primarily focus on weaknesses in the first level of reused actions". Its nearest statement on completeness is "no single scanner performs uniformly well across all common weakness types", which is about single scanners, not combinations.
Change: quote both sentences as written ("primarily", "no single scanner"), or mark "no combination is complete" as Inference.

### Nice to Have

**NtH7. The body is about 4 270 words, still slightly over the brief's 4 000.**
The overrun is acceptable, since MF2, SF3 and SF4 asked for new evidence. Change: nothing required.
