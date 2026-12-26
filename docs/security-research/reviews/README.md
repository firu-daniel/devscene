# Review — README.md (synthesis)
verdict: FAIL
Checks run 2026-12-21: `_brief.md`, `_review_brief.md`, forks 01–07 and their seven reviews (re-reviews included) read in full; 14 repository facts checked read-only on `chore_security_research` at `d8c1848e`; 0 fetches, 0 web searches (out of scope for this review).

## Must Fix

MF1. The §3 gap table says "All are Documented in the fork cited", but several rows are the forks' Inference.
Evidence: D-8 is fork 01's "**Gap (Inference):** the scan matches values…" (`01` §1.3) and fork 04's "**Gaps** (Inference unless cited)" (`04` §7). D-9 is fork 07's "**Gaps (Inference).** … as I read the code", and the fork marks the readability itself **Unverified** until it is measured (`07` §6, gap 1). D-10 comes from the same Inference list in `04` §7. In D-4, "`doctor` would report it covered" is "Inference: derived from the code, not run" (`01` §2). In D-2, "latent" is fork 01's Inference (`01` §1.6).
Change: drop the blanket sentence. Label each row Documented, Inference or Unverified as its fork does: D-1, D-3, D-5, D-6 and D-7 are Documented; D-4 is Documented for the bypass and Inference for the doctor output; D-8 and D-10 are Inference; D-9 is Inference and Unverified.

MF2. The §8 order builds checks after the branches that use them, leaves some checks unbuilt, and does not name the dependencies.
Evidence:
- Branch 11 (phase 2) carries "the refusals before an unattended run (L8, C4)", but C4 is first built in branch 13 (phase 3). §4 itself says "C4 and C9 earlier".
- Branch 11's "new-dependency screen (D6)" is built by no branch. Branch 6 lists "D1–D4, D7, D8, and D5", without D6. D6 is also one of §9's open question 3 candidates for where GuardScene leads.
- G3 (agent-in-CI rules) is in §4's "DevScene takes" list, but no branch builds it. Branch 8 only compares it, and branch 9 builds L checks only. C6 and C8 are not built either, though §7 → 6 makes C8 a package guard that C7 needs.
- Branch 9 says "All four wait on branch 8", but it lists L1–L4, L5, L6 and L8.
- Branches 10–14 name no dependency. Branch 10 needs branches 6, 7 and 9. Branch 11 needs 6 (D5, D6), 9 (L6, L8) and whichever branch builds C4. Branches 12–14 need branch 5.
Change: add D6 to branch 6, or give it its own phase-1 branch tied to `05` open question 5. Move C4 into a phase-1 branch, beside L8 or in branch 9, or move C4 out of branch 11. Put G3 into branch 7 or branch 9, after the spike. Add C8 to branch 13. Give each branch from 5 onward a "depends on" line, and fix the "four".

MF3. R3 is not applied everywhere. Wording that R3 says it replaces is still in the synthesis, and some of it contradicts §6.
Evidence:
- §4, GitHub row: "**G3 sisakulint** (Apache-2.0) for agent-in-CI, owning only the rules it lacks". This is the "own only the remainder" wording R3 names, and it contradicts §6.1 ("Wrapping either tool is no longer the default") and branch 8.
- §2: "Then only those GitHub settings that Checkov, Prowler, Scorecard and Allstar miss." This treats existing tools as the reason not to own a check. It copies `02` fit item 2, which predates R3.
- §1, bullet 2: "The gap GuardScene can own is narrower than 'a multi-part audit'". Under R3, existing tools do not limit what GuardScene may own. They only show where it can lead.
- §1, bullet 4: "a few owned parsers where nothing exists". This again makes ownership conditional on no tool existing.
Change: for G3, write "own (R3); sisakulint and the Trail of Bits auditor are rule sources, and wrapping sisakulint is an option where it saves work". In §2, write "GitHub settings, leading where Checkov, Prowler, Scorecard and Allstar are thin (bypass actors, tag rulesets, execution protections)". In §1 bullet 2, recast "the gap GuardScene can own" as "where GuardScene can lead". In §1 bullet 4, write "owned parsers, leading where no tool reads these files".

## Should Fix

SF1. §1 says "That combination is the path the 2025–2026 incidents took: s1ngularity, Clinejection and the Shai-Hulud worms." The fork makes this claim for s1ngularity only.
Evidence: `02` → `## Where the package fits`, item 1: "s1ngularity ran through a CI workflow injection, a stolen publish token, an install script and permission-skipping agent flags in a single chain". No fork shows Clinejection or the Shai-Hulud worms running through agent configuration, dependency policy and GitHub settings together. The nearest evidence is ChainDrop writing `.claude/settings.json` (`05` §1).
Change: cite s1ngularity as `02`'s evidence. Mark the extension to Clinejection and ChainDrop as the synthesis's Inference, or drop it.

SF2. §9 leaves out open questions the forks raised. Several of them gate a §8 branch.
Evidence and missing items:
- gating branch 5: `03` open question 2 (install wrapped binaries pinned, or report them *unavailable*); `05` open question 4 (the baseline as a committed file or a workflow artifact).
- gating branch 11: `05` open question 5 (whether D6's registry lookups can run inside the sandbox domain list).
- gating G4: `01` open question 1 (whether `dev-protection`'s admin `PULL_REQUEST` bypass is intended, and whether to warn on that mode). Open question 7 covers only `main`.
- for DevScene's adoption: `01` open questions 4 and 5 (whether the `.env` read deny is opt-in or opt-out; whether a pattern scanner may refuse unattended pushes); `04` open question 6 (roadmap item 21, `~/.npmrc`).
- per part: `04` open questions 3–5 (client breadth, who keeps L8's table current, Snyk Agent Scan); `06` open questions 2, 3, 5 and 6 (rule-pack scope, Semgrep CE or Opengrep, active checks in v1, false positives on `0.0.0.0`); `07` open questions 2–4 (default IaC scanner, C7 in v1, own patterns or gitleaks).
- stated as settled but still open: §7's "scheduled GitHub Action mode" is `03` open question 7. §4's "Checkov (default)" is `07` open question 2. §4 says "keep GuardScene Apache-2.0", but no ruling sets GuardScene's licence; forks 02 and 06 only state DevScene's (`LICENSE:1-2`).
Change: add these questions, grouped by the branch they gate. Mark the §7 and §4 statements as leans that wait on those questions.

SF3. D-1 says the fixes for every alerted package are open and unmerged. That is out of date against fork 05's split.
Evidence: `05` §6: "7 are already fixed on `dev` (`hono`, `qs` and `opentelemetry-api` … #505) … **32 remain on `dev`**", and "#367, #360 and #259 target `dev`, and #505 has already superseded them."
Change: write "7 alerts are already fixed on `dev` and close at the next publication; 32 remain on `dev` (`filelock` 30, `cross-spawn` 2), and their fix PRs #538 and #582 target `main`".

SF4. §4's "DevScene takes" column leaves out checks for which the forks name a DevScene use.
Evidence:
- `04` L5's DevScene use: "a deterministic layer beside DevScene's model-based screen". §3 itself names L5 among the refusals.
- `04` L7: `doctor --machine`.
- `03` G2: "nightly CI, as `supply-chain.yml` does". G10 applies when a self-hosted runner label is set.
- `05` D8: the retrieval service's Dockerfiles. D9: an optional release artifact. D10: a run gate on a lockfile change.
Change: write L1–L7, L8 and L9; G1–G8, G10 (conditional) and G12; D1–D10. Otherwise say why a row is dropped.

SF5. §3 says DevScene has "ten concrete security gaps" but drops gaps the forks list.
Evidence:
- `01` → `## What DevScene could add`, item 9: sandboxing the bootstrap install, residual 1, "the largest unsandboxed code-execution path", rated high value. §8 also leaves it out.
- `05` §4, gap 4: images pinned by tag, and `pg_textsearch` fetched from a git-tag tarball with no checksum (`docs-retrieval-service/postgres/Dockerfile:41`).
- `05` gap 5: `uvx zizmor@1.30.1` with no hash.
- `03` §5: the zizmor pin is three minors behind, so `dangerous-checkout` never runs.
Change: add rows for these, or add one line saying why they are left out. Name residual 1 as a DevScene-side lead in §8, beside D-9.

SF6. §4's licence list calls Trivy wrappable and does not repeat the forks' caveat.
Evidence: `05` §3 says of Trivy: "**Compromised in March 2026.** Wrap only by version plus checksum, if at all". `07` open question 2 leaves Checkov against Trivy open.
Change: add "(compromised 2026-03; pinned only, and the choice is open)" after Trivy.

## Nice to Have

NtH1. The §8 branch 7 entry "G1 and G2 wrapping poutine and zizmor" misnames G2's tools.
Evidence: `03` G2 is "wrap a pinning scanner + zizmor online", and §3 names frizbee, pinny and scharf.
Change: write "G1 wrapping poutine and zizmor; G2 wrapping a pinning scanner and online zizmor".

NtH2. The "How this was researched" table gives fork 01's Final as "applied", but fork 01's re-review NtH1 has no Review response line and was not applied.
Evidence: open question 3 in `01` still overlaps addition 3.
Change: write "applied (re-review NtH1 open)".

NtH3. §5's Stays column leaves out three of fork 01's rows: `hc_piece_is_never_safe`, `hr_git_env_drop` with the hooks pin, and the QA credentials read guard.
Change: add them, so the table is complete against `01` → `## Extraction`.

Verified as stated:
- **Review table.** It matches `reviews/`: 01: 2/6/4, re-review 1 NtH. 02: 1/9/3, re-review 2 NtH. 03: 3/9/6, re-review SF10 and NtH7. 04: 0/9/7. 05: 3/6/5, re-review NtH6 and NtH7. 06: 0/8/7. 07: 2/6/5, re-review SF7, NtH6 and NtH7.
- **§6 conflicts.** Both stand as stated: fork 01's reviewer withdrew SF2's install-script half, and fork 03 moved from v2 to v3 with the precision and recall it gives.
- **D-1 figures.** They match forks 01 and 05: 58 failures since the 2026-10-22 success; 2 high, 11 moderate and 26 low alerts; 31 pip and 8 npm; 30 `filelock`; #582 and #538 on `main`.
- **§2 figures.** They match fork 02: Sonatype's 454,600, 30 Claude Code advisories, the Datadog 71%, and the Invariant, Koi and Protect AI deals. AgentShield is MIT, about 1,545 stars, created 2026-02-11. sisakulint's rules date from 2026-11-23.
- **Sandbox (§5).** The residual split matches fork 01: residuals 1–4, 6–15, 18 and 19 are DevScene's, and 5, 16 and 17 are the runtime's. `srt` is Apache-2.0 and a beta research preview. The settled framing holds: GuardScene neutral, no scene using another, the sandbox staying, hosting not closed off.
- **Licence buckets.** They match forks 02, 05, 06 and 07.
- **Repository facts checked:**
  - the branch is `chore_security_research` at `d8c1848e`
  - `cli/src/doctor/branchProtection.ts:14-16` ("Not graded: ruleset bypass actors and the org-level ruleset view")
  - `cli/src/retrieval/setup.ts:87-96` (`npm install --prefix … --no-audit --no-fund`, peers by range)
  - `package-lock.json:1814-1819` and `:1902-1907` (`onnxruntime-node`, `protobufjs`: `"dev": true, "hasInstallScript": true`)
  - `.github/workflows/release-npm.yml` (`tags: ['devscene--v*']`, `id-token: write`, a bare `npm ci`, no `environment:`)
  - `.github/workflows/supply-chain.yml:61-62`, `:77-78` (`npm ci --ignore-scripts`, `npm audit`, `uv audit … --frozen`)
  - `devscene.config.json:4` (`"defaultBranch": "dev"`; `publish` among the `protectedBranches`)
  - no `SECURITY.md`, no `.github/dependabot.yml` and no `.npmrc`
  - `cross-spawn` 7.0.6 (`package-lock.json:1001-1002`) and `filelock` 4.2.1 (`docs-retrieval-service/uv.lock:389-390`)
  - `LICENSE` is Apache-2.0
  - `docs/sandbox-record.md` → `## 6` (residuals 1–19; 5 at `:209`; 16 and 17 at `:309-310`)
  - seven guard scripts in `plugin/hooks/hooks.json`
  - the encoded-copy residual at `cli/templates/scripts/push-branch.sh:94-95`
  - `credentialsPath` absent from `cli/src/doctor/checks.ts`
  - `.claude/context/graphscene.md` → `## What it may depend on` exists
