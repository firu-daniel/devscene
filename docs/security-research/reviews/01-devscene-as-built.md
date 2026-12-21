# Review — 01-devscene-as-built.md
verdict: FAIL
Checks run 2026-12-21: 41 repository citations checked (hooks, profile template, sandbox record, guard inventory, push wrapper, harness-run-lib, release and supply-chain workflows, branchProtection.ts, 17 doctor check ids, remote-execution §11, ROADMAP, generators); 13 read-only `gh api`/`gh run`/`gh pr list` GET calls (repo, rulesets, GraphQL bypass actors, Dependabot alerts, private vulnerability reporting, Actions permissions, run history, failed log of the last run, Dependabot PRs); 3 fetches (sandbox-runtime README, GitHub rules REST docs, Claude Code sandboxing docs) plus `gh api` on the sandbox-runtime repository licence; 2 searches.

## Must Fix

MF1. §2 says the last `supply-chain.yml` success was 2026-10-13 and that "the last 40 runs all failed".
Evidence: `gh run list --workflow supply-chain.yml -L 200` returns 71 runs in total, 59 failed and 12 succeeded (that part holds). The last success is run 59 of 71, **2026-10-22T09:30 (schedule)**, and a `workflow_dispatch` succeeded on 2026-10-21 after that day's scheduled failure. All **58** runs since then, 2026-10-23 to 2026-12-20, failed. The brief's prompt carries the same wrong date.
Change: write "last success 2026-10-22; every one of the 58 runs since 2026-10-23 failed; the 71 runs are the workflow's whole history". The "red for two months" conclusion still stands.

MF2. The Dependabot table counts hono as "moderate 4 + 1". That double-counts hono's one low alert, which the low row ("25 + 1") already holds, so the rows sum to 40, not 39.
Evidence: `gh api .../dependabot/alerts?state=open` gives hono medium 4 and low 1, filelock medium 5 and low 25, qs medium 1, opentelemetry-api medium 1, cross-spawn high 2. The totals are 2 / 11 / 26 = 39, and filelock is 30.
Change: make the hono moderate row "4".

## Should Fix

SF1. §2 says "detection works and the response loop does not: no owner, no triage record, … no Dependabot update config". It leaves out that Dependabot security updates are enabled and that a fix PR is open for every alerted package.
Evidence: `security_and_analysis.dependabot_security_updates.status = enabled` (`gh api repos/firu-daniel/devscene`). `gh pr list --author app/dependabot` shows #582 (cross-spawn → 7.1.2) and #538 (filelock → 4.3.0) open against **main**, and #367 (opentelemetry-api), #360 (hono) and #259 (qs) open against **dev**, the oldest from 2026-11-05.
Change: restate the finding. The fixes are proposed automatically and go unmerged, and the two fixes that matter most target `main`, a publish branch the trunk does not flow from (`supply-chain.yml:24-25`). Re-aim addition 2 at that mismatch (security updates targeting the trunk, plus a merge or triage owner), not only at an ignore file.

SF2. §1.6 infers that "a compromised dev dependency's install script runs in the one job that can mint a publish credential". As worded, this overstates today's exposure, and it misses the larger path.
Evidence: `package-lock.json` has no `"hasInstallScript": true` entry. Neither root `package.json` nor `cli/package.json` has a `prepare`/`install` script. `npm ci` installs only integrity-pinned lock entries, so the risk needs a lockfile change that merges to `main` first. Meanwhile `npm publish --workspace cli` runs `prepublishOnly: npm run build` (`cli/package.json`), which executes dependency code (`tsc`) in the `id-token: write` job whatever `--ignore-scripts` says (`release-npm.yml:62-64`).
Change: label the risk as latent. Keep `--ignore-scripts` (it costs nothing: no package needs install scripts, and `supply-chain.yml:96-97` already builds after `npm ci --ignore-scripts`). Add the stronger option: build in a job without `id-token`, and publish the built artifact from a job behind an `environment:`.

SF3. §2 marks `RepositoryRole` 5 = admin as Unverified. It can be settled read-only.
Evidence: `gh api graphql` on `repository.rulesets.bypassActors` returns `{"repositoryRoleName":"admin","repositoryRoleDatabaseId":5,"bypassMode":"PULL_REQUEST"}` for `dev-protection`. The REST docs (https://docs.github.com/en/rest/repos/rules) give no id table, but they confirm that "`pull_request` means that an actor can only bypass rules on pull requests", which supports the fork's inference about the bypass mode.
Change: mark both as Documented, cite the GraphQL field, and note that a bypass-actor check should read `repositoryRoleName` rather than hardcode ids (addition 1). Revise the last sentence of the verdict to match.

SF4. "A correction to the brief" says "The brief calls `dev` the default branch". It does not. `_brief.md:44` and `:48` say only "the default branch". The real divergence is inside DevScene: `devscene.config.json:4` has `"defaultBranch": "dev"`, while GitHub reports `main`.
Change: drop the attribution to the brief, and state the config/GitHub divergence. That divergence is also why Dependabot's PRs land on `main` (SF1).

SF5. Extraction, the sandbox question. The conclusion is supported and not stretched, but two points are weak.
(a) The brief names "a policy format" as a candidate, and the fork never answers it. sandbox-runtime already defines one: `SandboxRuntimeConfig`, with `network.allowedDomains/deniedDomains` and `filesystem.denyRead/allowWrite/denyWrite` (https://github.com/anthropic-experimental/sandbox-runtime README).
(b) Reason 3, "most of the residuals are DevScene's (residuals 1–19)", is broader than the list. Residuals 16 and 17 (`docs/sandbox-record.md:309-310`: the file tools, hooks, MCP servers and `apiKeyHelper` run outside the sandbox) are facts about Claude Code's runtime (confirmed at https://code.claude.com/docs/en/sandboxing → "Tools and programs that run outside the sandbox"), and residual 5 (`PATH`, `:209`) is generic. These generic residuals are exactly what the proposed profile-audit split can check.
Change: add a line on the policy format: GuardScene audits the existing Claude Code and `srt` formats and defines none of its own. Reword reason 3 to "residuals 1–15, 18 and 19 are DevScene's; 5, 16 and 17 are runtime facts that a neutral settings audit can check".

SF6. Length is 4 690 words, against the brief's 2 000 – 4 000.
Change: trim. The §1.5 remote-execution paragraph and the §1.1 guard table's residual column repeat the sources nearly verbatim.

## Nice to Have

NtH1. The credentials block is cited `settings.autonomous.json:131-153`. `"credentials"` opens at `:129`. Cite `:129-153`.

NtH2. Addition 8 and "Searches that found nothing" use `minimumReleaseAge`, which is pnpm's name. npm's setting is `min-release-age` in `.npmrc` (npm ≥ 11.10, per search results; not checked against npm's own docs). The claim still holds, since the repository has no `.npmrc`. Name both, and search `.npmrc`.

NtH3. §1.3's list of scanned credential sources omits the XDG credential file (`push-branch.sh:79-80`). It cites only the header comment `:69-97`. Add the call sites `push-branch.sh:633` (`hr_credential_values_var`) and `:639` (`hr_stream_has_credential`).

NtH4. The Dependabot table gives filelock's first patched version as 4.3.0. One low filelock alert gives 4.2.12 (`first_patched_version`). Write "4.2.12 / 4.3.0".

Verified as stated:
- **Hooks and permission profile.**
  - The seven guards and their matchers (`plugin/hooks/hooks.json:3-42`) and their powers (`plugin/hooks/README.md:9-15`).
  - The jurisdiction silence and the git-trust exception (`README.md:42-46`), and "fast on-box feedback layer" and "only real floor" (`:46`).
  - The deny floor and ask list (`settings.autonomous.json:68-108`), `dontAsk` (`:109`), the strict sandbox block (`:114-128`), and the 15 credential paths and 6 env vars.
  - The derived `Read` deny pairs (`sandboxProfile.ts:15-17`, `:172`) and `writeProtection.ts:4-5`.
  - The four excluded scripts (`outerLoopScripts.ts:214-216`; `sandbox-record.md:23-32`, `:36-37`) and the seven wrapper checks (`sandbox-record.md:40-48`).
- **Residuals.**
  - Sandbox-record residuals at `:177`, `:209`, `:307`, `:309-310`; the domain-list exfiltration note (`:64`); "cosmetic" (`:70`); the N5 rows (`:74-79`).
  - The 13 guard inventory rows a–m (`guard-verification.md:602-614`) and the row letters cited.
- **The `.env` claim holds.** No `.env` rule is in the template or the generators. The profile's repo-root `Read` allow is formed by `readRule` (`permissionProfile.ts:770-779`). Sandboxed reads are allowed by default (Claude Code sandboxing docs; sandbox-runtime README: "By default, read access is allowed everywhere"). The `secret-access` check names `.env` (`prompt-injection-reviewer.md:47`), and there are 13 check ids.
- **Push wrapper.** The credential value scan and its residual (`push-branch.sh:69-97`), the workflow refusal (`:99-121`), and the lib function lines `:837`, `:1090`, `:1774`, `:4401`, `:6060`, `:6143`.
- **Prompt-injection prescan.** "A TRIPWIRE, NOT A BOUNDARY" (`prompt-injection-screen.sh:7-10`), the byte classes and thresholds (`:29-45`), and the screened set (`:51-57`).
- **Workflows.**
  - `release-npm.yml`: plain `npm ci` at `:62`, `id-token: write` at `:19`, triggered by a `devscene--v*` tag (`:12-14`), and no `environment:`.
  - `supply-chain.yml`: `:10`, `:11-12`, `:21-22`, `:24-25`, `:61`, `:62`, `:76-78` and `:101`. Every `uses:` is SHA-pinned.
- **`doctor`.** `branchProtection.ts:14-16` ("Not graded: ruleset bypass actors and the org-level ruleset view") and the rule-to-need map (`:36-41`): `dev`'s three rules grade it covered. All 17 doctor check ids are at the lines given in `checks.ts`.
- **Git hooks, remote execution and the rest.** `githooks.ts:49-54`, `:112`; `githooks/README.md:3`; `ROADMAP.md:109`, `:153-154`; `remote-execution.md:979`, `:989`, `:993`, `:995`, `:1004`, `:1017`, `:1021`, `:1027`, and no `pull_request_target` (`:985`). `credentialsPath` is absent from `checks.ts`. Every `plugin/agents/*.md` has `tools:`, and only `qa-tester.md` names browser MCP tools. No `SECURITY.md`, no `.github/dependabot.yml` and no `.npmrc`.
- **Live facts.**
  - The default branch is `main`. Visibility is public. Secret scanning and push protection are enabled; non-provider patterns and validity checks are disabled.
  - Private vulnerability reporting is `{"enabled":false}`. Actions are `all` with `sha_pinning_required:false`, and the default token is `read` with `can_approve_pull_request_reviews:false`.
  - `main-protection` has no bypass actors. `dev-protection` has the `RepositoryRole` 5 bypass in mode `pull_request`.
  - There are 39 open alerts (2/11/26), created 2026-11-05 to 2026-12-13; filelock accounts for 30, all in `docs-retrieval-service/uv.lock`. The dev lock has cross-spawn 7.0.6 (`package-lock.json:1001-1002`) and filelock 4.2.1 (`uv.lock:389-390`).
  - The 2026-12-20 run: `npm-audit` failed on cross-spawn (critical) and semver (moderate); `uv-audit` reported "filelock 4.2.1 has 30 known vulnerabilities"; `zizmor-online` and `model-revisions` passed.
- **`srt`.** `srt`, npm `@anthropic-ai/sandbox-runtime`, is Apache-2.0 (the repository API's `license.spdx_id`) and not archived. It runs on macOS through Seatbelt and on Linux through bubblewrap, with Windows in alpha. It is labelled a "Beta Research Preview" and is usable as a library (`SandboxManager`).
- **Extraction.** The moves and splits name no DevScene concept, once the configuration hooks the fork names are taken out: the prescan byte classes, the agent `tools:` rule, the branch-protection grading, the Claude Code settings audit, the domain-list review and the value-scan core. The framing holds: no proposal changes DevScene on this branch, and no GuardScene check needs DevScene.

## Re-review
verdict: PASS
Checks run 2026-12-21: each finding re-checked against the revised file; 6 new repository citations checked (`package-lock.json:1814-1819`, `:1902-1907`, `cli/package.json:17`, `push-branch.sh:76-80`, `:633`, `:639`); body word count measured.

**MF1 resolved.** §2 now reads: last success 2026-10-22, 58 failures since 2026-10-23, 71 runs being the whole history. That matches `gh run list`.

**MF2 resolved.** The hono moderate row reads 4. The rows sum to 2 / 11 / 26 = 39.

**SF1 resolved.** Security updates being on, PRs #582 and #538 on `main`, and PRs #367, #360 and #259 on `dev` are all stated. Addition 2 is re-aimed at trunk-targeted updates and an owner.

**SF2 withdrawn in its install-script half. My finding was wrong.**
- `package-lock.json:1814-1819` (`onnxruntime-node` 1.30.0) and `:1902-1907` (`protobufjs` 7.6.6) both carry `"dev": true, "hasInstallScript": true`. My earlier grep missed them because it looked only 3 lines above each match.
- The author's kept claim is correct: the plain `npm ci` at `release-npm.yml:62` runs those install scripts beside `id-token: write`.
- The half that was applied holds: `prepublishOnly: npm run build` (`cli/package.json:17`), the build/publish split, and the latent label, which rests on integrity-pinned lock entries.
- Addition 3's cost note (check that the two packages are not needed for the CLI build) is the right caveat.

**SF3 resolved.** Role `admin` (id 5) in `PULL_REQUEST` mode is Documented from GraphQL. The REST quote is correct. Addition 1 reads `repositoryRoleName`, and the verdict sentence is revised.

**SF4 resolved.** The two-default-branches paragraph cites `devscene.config.json:4` against GitHub's `main`.

**SF5 resolved.** The policy-format paragraph is added. Reason 3 now separates residuals 5, 16 and 17. The sandbox-stays conclusion is supported and not stretched.

**SF6 accepted in part.** The body above `## Review response` is 4 495 words by `wc -w`, slightly over the brief's roughly 4 000. That is acceptable for an inventory fork; see NtH1 below.

**NtH1–NtH4 resolved.**
- `:129-153` is in §1.2.
- npm `min-release-age`, pnpm `minimumReleaseAge` and uv `exclude-newer` are named, and the `.npmrc` search is recorded.
- The XDG file and the call sites `:633` and `:639` are added.
- `4.2.12 / 4.3.0` is in the table.

**New errors:** none found.

### Remaining

NtH1. Open question 3 (an `environment:` with a reviewer) now overlaps addition 3. Either fold it into that row, or reword it to ask only about the per-release click. The body could also lose about 500 words in §1.1–§1.2 to meet the brief's length.
