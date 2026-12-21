# GuardScene research — synthesis

**Who reads this:** the maintainer deciding what GuardScene is and in what order to build it, and the planning sessions of the follow-up branches in §8. **It owns:** the merged answer of the seven forks to the brief's five questions; how the forks' conflicts are resolved; GuardScene's package shape; the list of DevScene fixes the research turned up; the ordered follow-up branches; and one list of open questions. **It does not own:** the evidence. Each claim is cited to the fork section that holds it, and the sources are cited there. Nothing here was researched again.

## How this was researched

**Date and route.** One round on **2026-12-21**, on branch `chore_security_research`, cut from `dev` at `d8c1848e`. It ran under a shared brief ([`_brief.md`](_brief.md)) and a review brief ([`_review_brief.md`](_review_brief.md)). Seven forks ran in parallel: fork 01 from this repository, forks 02–07 from the web plus the repository files their part touches. Each fork was reviewed into [`reviews/`](reviews/) and revised, and appends `## Review response`. A fork whose review found a Must Fix was reviewed a second time.

| Fork | Review | Re-review | Final |
|---|---|---|---|
| [`01-devscene-as-built.md`](01-devscene-as-built.md) | FAIL (2 MF, 6 SF, 4 NtH) | PASS (1 NtH) | applied |
| [`02-demand-and-landscape.md`](02-demand-and-landscape.md) | FAIL (1 MF, 9 SF, 3 NtH) | PASS (2 NtH, applied) | applied |
| [`03-github-and-ci.md`](03-github-and-ci.md) | FAIL (3 MF, 9 SF, 6 NtH) | PASS (1 SF, applied; 1 NtH) | applied |
| [`04-local-machine-and-agents.md`](04-local-machine-and-agents.md) | PASS (9 SF, 7 NtH) | — | applied |
| [`05-dependencies-and-supply-chain.md`](05-dependencies-and-supply-chain.md) | FAIL (3 MF, 6 SF, 5 NtH) | PASS (2 NtH; NtH7 applied) | applied |
| [`06-server-api-database.md`](06-server-api-database.md) | PASS (8 SF, 7 NtH) | — | applied |
| [`07-cloud-and-storage.md`](07-cloud-and-storage.md) | FAIL (2 MF, 6 SF, 5 NtH) | PASS (1 SF, 2 NtH, applied) | applied |

**Three kinds of statement**, as in the forks: **Documented** (a fork cites a source), **Inference** (this synthesis's own unless it is attributed to a fork) and **Unverified** (no source states it, or the sources disagree).

**Maintainer rulings during the round** (2026-12-21):
- **R1.** The package is named **GuardScene** (`guardscene`).
- **R2.** `main`'s admin bypass was removed on purpose and only for now. It is to be restored when the current unattended series ends (`03 → G4`, open question 8).
- **R3. Competitors do not rule a check out.** GuardScene is part of the broader DevScene suite, so a check another tool already does can still be implemented, as part of the broader package. The preferred direction is where tooling is thin or where GuardScene could lead, wherever the research finds one. This ruling replaces the forks' "wrap, contribute or own only the remainder" wherever that wording appears.

**A correction to the starting point.** GitHub's default branch for this repository is `main`; `devscene.config.json`'s `"defaultBranch": "dev"` names the integration branch. Both are right for different things (`03`, re-review). It matters for security in two ways. Dependabot alerts and their fix PRs grade `main`, and a workflow fix merged to `dev` does not take effect for `schedule`, `issue_comment` or `pull_request_target` events until it is published. So a GuardScene check reads GitHub's `default_branch`, never a project's configuration.

---

## 1. The answer in brief

- **Demand is real, and it is led by supply chain and AI-agent security,** with CI/CD close behind. Secrets, cloud and application security are in demand, but free tools already serve them well (`02 → verdict`).
- **Where GuardScene can lead is narrower than "a multi-part audit".** Checkov and Prowler already join cloud, IaC, containers, workflows and GitHub settings for free (`02 → ## Where the package fits`, item 1). Under R3 that does not stop GuardScene from covering those parts too. The thin area, where it can lead, is what no free tool joins: **coding-agent and MCP configuration, dependency policy and GitHub settings posture in one pass, offline or through a read-only API, with one findings format**. s1ngularity took that whole path in one chain (`02`, item 1). That Clinejection and ChainDrop each cross two of these parts is this synthesis's Inference, from `03 → §1` and `05 → §1`.
- **Own the configuration checks; wrap the scanners.** Across all five parts, the forks agree:
  - GuardScene **owns** small, offline policy checks that read files and settings.
  - It **wraps** mature, permissively licensed scanners, each pinned by version and checksum: OSV-Scanner, gitleaks, zizmor, poutine, sisakulint, Checkov or KICS, Kubescape and Prowler.
  - It **calls** AGPL or GPL tools only as binaries the adopter installs, never vendored or linked.
  - It **stays out of** runtime protection and malware feeds.
- **Three parts give the most value for the code:** supply-chain policy (`05`), GitHub and CI settings posture (`03`), and the agent-configuration audit (`04`). The agent audit has open competitors, AgentShield and sisakulint. Under R3 they do not rule it out: GuardScene implements the full audit as part of the suite, and leads on the parts no one covers well (§6).
- **Server, API, database and cloud start mostly with wrappers.** Under R3 GuardScene may own more there later. Its first owned checks are where tooling is thinnest: datastore config, SQL migrations, Firebase rules (`06`), the OIDC trust between CI and the cloud, and agent cloud-credential exposure (`07`). Active checks against live targets are opt-in, guarded and never unattended (`06 → §4`).
- **The sandbox stays in DevScene.** The evidence supports the maintainer's lean (`01 → ## Extraction`, the sandbox question). GuardScene **audits** sandbox configuration and **provides none**.
- **DevScene has concrete security gaps of its own** (§3). Several need no GuardScene at all, and the cheapest of them should not wait for it.

## 2. Demand (question 1)

Ranked by demand and growth (`02`):
1. **Supply chain.** The evidence is strong: CISA alerts, CVEs and postmortems agree. Sonatype counted about 454,600 new malicious packages in 2025; Sonatype sells in this market.
2. **AI agents and MCP.** It grows fastest:
   - 30 Claude Code advisories in the GitHub Advisory Database.
   - The Nx "s1ngularity" malware ran local agents with permission-skipping flags.
   - Snyk bought Invariant, and Palo Alto bought Koi and Protect AI.

   Its spending and survey figures are secondary.
3. **CI/CD.** Among Datadog customers, 71% never pin an Action to a commit (Datadog sells the remedy).
4. **Secrets, cloud posture and AppSec** are in demand but well served.

**Where GuardScene fits** (`02 → ## Where the package fits`): first, supply-chain policy, which is the least contested piece. Then the agent audit, where AgentShield competes directly. Then GitHub settings posture, where GuardScene leads first on what Checkov, Prowler, Scorecard and Allstar miss (bypass actors, tag rulesets, the 2025–2026 Actions policies), without ruling out the rest (R3). For DevScene, GuardScene is a **supporting** reason to adopt, not a headline one. It answers the first objection people raise to running agents unattended (Inference, `02`, item 5).

## 3. DevScene as built, and what it should fix (question 2)

**What is there** (`01`): deep containment for DevScene's own unattended runs:
- seven `PreToolUse` guards
- the pre-push guard
- a permission profile with deny floors
- agent `tools:` allowlists
- the OS sandbox with a domain list
- the prompt-injection screen
- wrappers with trusted-target checks
- `doctor`'s branch-protection grading
- a hardened CI supply chain (SHA pins, `--ignore-scripts` in the audit jobs, zizmor on rendered workflows, OIDC trusted publishing)

Its stated residuals are plain, and its hard floors belong to Claude Code and GitHub.

**What it lacks.** These are the gaps found in the code and in live, read-only settings, with the severity given by the fork cited. Each row is Documented unless it says otherwise. Where a row rests on the fork's own Inference, or was derived from the code rather than run, the row says so.

| # | Gap | Fork | Needs GuardScene? |
|---|---|---|---|
| D-1 | **The nightly supply-chain check has failed 58 runs in a row since its last success on 2026-10-22.** Its red email no longer stands out. 7 alerts are already fixed on `dev` and close at the next publication. 32 remain on `dev` (filelock 30, cross-spawn 2), and their fix PRs (#538 filelock, #582 cross-spawn) target `main`. 39 alerts: 2 high, 11 moderate, 26 low; 31 pip and 8 npm; none malicious; 30 are filelock in `docs-retrieval-service/uv.lock` | `01`, `05 → §7` | no |
| D-2 | **The release job** runs a plain `npm ci` (install scripts on; `onnxruntime-node` and `protobufjs` carry `hasInstallScript`). It also runs the `prepublishOnly` build in the job holding `id-token: write`, with no `environment:`. Calling the build risk "latent" is `01`'s Inference | `01`, `05 → D7` | no |
| D-3 | **No release tag ruleset and no `publish` branch rule.** The `devscene--v*` tags are unprotected. With trusted publishing, a writer could tag a crafted commit and publish it to npm. High in principle, low on a solo repository | `03` | no (settings) |
| D-4 | **`doctor` does not grade bypass actors** (`branchProtection.ts:14-16`). `dev-protection` has an admin `PULL_REQUEST` bypass, and `doctor` would report it covered (derived from the code, not run) | `01`, `03 → G4` | grading moves (§5) |
| D-5 | **Repository hygiene:** private vulnerability reporting off, no `SECURITY.md`, `allowed_actions: all` with `sha_pinning_required: false`, no code scanning | `01`, `03` | no (settings); `doctor` checks later |
| D-6 | **The docs-retrieval runtime install on adopters' machines** has no lockfile, uses caret ranges, runs install scripts and passes `--no-audit` (`cli/src/retrieval/setup.ts:87-96`) | `05` | no |
| D-7 | **No release-age cooldown** anywhere: no `.npmrc`, no uv `exclude-newer`, no `dependabot.yml` | `05` | no, here; checks for adopters later |
| D-8 | **The push wrapper's credential scan matches known token values only,** not secret patterns. A project `.env` is readable by agents. That this is a gap worth closing is the forks' Inference | `01`, `04` | a pattern scan wraps gitleaks |
| D-9 | **A cloud key an operator passes through `sandbox.passEnv` is probably readable by sandboxed Bash.** The empty network allowlist bounds it. It cannot be fixed with today's code without stripping the key from the session too (Bedrock, Vertex). It is `07`'s Inference and stays Unverified until measured | `07 → open question 1` | no |
| D-10 | **No check of what DevScene reads or runs on:** no pre-trust scan of a repository's agent configuration, no audit of the interactive `~/.claude` posture, no minimum Claude Code version tied to advisories, no run-log retention rule. These are gaps by `04`'s Inference, against what L1–L9 would check | `04` | yes (L1, L2, L8, L9) |
| D-11 | **The bootstrap install runs unsandboxed** (residual 1), "the largest unsandboxed code-execution path" | `01`, addition 9 | no; DevScene-side |
| D-12 | **Mutable references in DevScene's own build:** images pinned by tag, not digest; `pg_textsearch` fetched from a git-tag tarball with no checksum (`docs-retrieval-service/postgres/Dockerfile:41`); `uvx zizmor@1.30.1` with no hash; the zizmor pin three minors behind, so `dangerous-checkout` never runs | `05 → §4`, gaps 4–5; `03 → §5` | no; D8 checks it later |

D-1 to D-3, D-6, D-7 and D-12 are small, need nothing new, and protect the publish credential and adopters' machines. They come first (§8, phase 0).

**What DevScene could add with GuardScene.** This is `01 → ## What DevScene could add`, mapped onto the checks in §4:
- **`doctor`:** grade bypass actors, check GitHub hygiene, lint agent configuration, audit adopters' workflows.
- **`init`:** advise on cooldowns, install scripts, `disableBypassPermissionsMode`, and project secret-file read denies.
- **Run gates:**
  - a secret scan of the branch diff;
  - OSV checks of dependencies against a baseline;
  - **a screen of each dependency an agent adds, before the next unsandboxed `depInstall`** (`05 → D6`), the most DevScene-specific use;
  - an IaC scan when the diff touches IaC;
  - offline datastore checks.
- **Refusals before an unattended run:** an affected agent version (L8), long-lived cloud keys within the agent's reach (C4), and possibly a missing cooldown (D2). L1 and L5 need a false-positive measurement first (`04`, open question 2).

## 4. Per part: what GuardScene holds (question 3)

The check ids are the forks'. **Own** means GuardScene writes it; **wrap** means it calls a pinned tool. Priority is this synthesis's Inference, from the evidence and from §2.

| Part | Own | Wrap | Priority | DevScene takes |
|---|---|---|---|---|
| **Dependencies** (`05`) | D1 install-script policy (npm 12-aware), D2 cooldowns, D3 lockfile discipline, D4 exotic sources, D6 new-dependency screen, D7 publishing posture, D8 mutable references, D10 provenance downgrade (low: TanStack and ChainDrop defeat it) | D5 OSV-Scanner (Apache-2.0); D9 Syft or cdxgen. Overlaps `dependency-review-action` on GitHub PRs | **1** | D1–D10 (D8 for the retrieval service's Dockerfiles; D9 an optional release artifact; D10 a gate on lockfile changes) |
| **GitHub and CI** (`03`) | G4 bypass actors per rule, G5 publishing path (tag rulesets, environments), G6 Actions settings, G7 execution protections, G8 security features, G9–G12 secrets, keys, webhooks, org and caller token | G1 poutine as the base and zizmor for recall (triage zizmor's noise: precision 0.23); G2 pinning; G3 agent-in-CI rules: GuardScene's own (R3), with sisakulint (Apache-2.0) and the Trail of Bits auditor as the coverage baseline | **1** | G1–G8, G10 (when a self-hosted runner label is set), G12 |
| **Local machine and agents** (`04`) | L1 what runs when a repository opens, L2 agent permission posture across clients, L3 subagent and skill definitions, L4 agent supply chain (MCP, skills, plugins), L5 instruction-file tripwire, L7 credential stores (opt-in), L8 agent version table, L9 transcript retention (opt-in), L10 machine posture | L6 gitleaks (MIT); Snyk Agent Scan opt-in only (it sends data); **AgentShield** (MIT) as an alternative for L2–L4 (§6) | **2** | L1–L9 (L5 as a deterministic layer beside the model-based screen; L7 as `doctor --machine`) |
| **Server, API and database** (`06`) | Datastore bind and auth, RLS, Firebase rules, a framework rule pack on an LGPL engine, the active-check guard, TLS and headers, exposed paths | KICS or Trivy config (Compose, Dockerfile, OpenAPI), gitleaks, gixy (nginx), Semgrep CE or Opengrep engine with **its own rules**, Bandit, ZAP baseline (opt-in) | **3** | the offline rows only |
| **Cloud and storage** (`07`) | C2 static keys in workflows, C3 OIDC trust across AWS, GCP and Azure, C4 agent cloud-credential exposure, C6 guardrails, C8 scan-credential guard, **C9 pinned scanner provenance** (applies to every part) | C1 gitleaks, C5 Checkov (the lean; open, `07` open question 2) or Trivy config, plus Kubescape, C7 Prowler (operator-launched) | **3**; C4 and C9 earlier | C1–C4; C5 as an optional gate |

**Licences** (`02`, `05`, `06`, `07`):
- **Wrappable** (permissive, or LGPL called as a separate process): gitleaks, zizmor, poutine, sisakulint, OSV-Scanner, Checkov, KICS, Kubescape, Prowler, Trivy (compromised in March 2026, so pinned only, if at all; Checkov against Trivy is open, `07` open question 2), Syft, gixy (MPL-2.0), and the Semgrep CE and Opengrep engines (LGPL-2.1).
- **Only as an adopter-installed binary** (AGPL or GPL): trufflehog, Steampipe and Powerpipe, Renovate, safe-chain, hadolint, ScoutSuite, CloudSploit and octoscan.
- **Unusable:** Semgrep's registry rules, which cannot ship in the package or back any hosted mode, and the Opengrep rules, which are archived.
- **Limited:** CodeQL, which is free only on open-source code.

GuardScene's own licence is not yet set (§9); the forks assume a permissive one like DevScene's Apache-2.0 (`LICENSE:1-2`). Whether calling a binary as a separate process keeps such a licence clean is a legal reading (**Unverified**).

## 5. Extraction (question 4)

The test (`01 → ## Extraction`): does the logic mean the same thing in a repository that has never heard of DevScene?

| Moves to GuardScene | Splits (a generic core moves, DevScene's binding stays) | Stays in DevScene |
|---|---|---|
| The prescan's byte classes (invisible Unicode, bidi, encoded blobs, comment hiding), as a hidden-instruction scan of any agent input file; it merges with L5 | Branch-protection grading (`branchProtection.ts`, already pure) plus bypass actors, which become G4 | The six command guards |
| The agent `tools:` allowlist rule, which becomes L3 | The profile grading checks, which become a neutral Claude Code settings audit (L2); DevScene passes its computed expectations in as policy | The permission-profile generator |
| The "declared secret file is untracked" check | The known-value credential scan's core | **The sandbox**: runtime configuration, write protection, excluded wrappers, run copies, launcher |
| | The domain-list review (a reason per domain; flag broad hosts) | The sandbox verification probes (a generic probe kit is a later lead, not now) |
| | The `git-trust-file-guard.sh` rule, as an audit; the hook stays a plugin asset | The pre-push guard, the wrapper target checks, the workflow-path push refusal |
| | The rendered-workflow hardening, which becomes the G1 wrapper; DevScene keeps its residual set | The LLM prompt-injection screen and `untrusted_input.md` |
| | The nightly audit pattern with an ignore list that carries expiries | `remote-github`, `remote-execution`, `job-surfaces` |
| | | `hc_piece_is_never_safe`, `hr_git_env_drop` and the hooks pin, the QA credentials read guard |

**The sandbox** (`01`, the sandbox question). The lean holds, for four reasons:
- **The runtime is not DevScene's.** It is Claude Code's sandbox, already published standalone as Anthropic's `srt` (Apache-2.0, a beta research preview).
- **What DevScene adds is its own layout:** the write-protection set, the four exclusions and the run copies.
- **Most residuals are DevScene's:** residuals 1–4, 6–15, 18 and 19. Residuals 5, 16 and 17 are facts about the runtime, and a neutral audit can check them.
- **The evidence is per host and per version.**

**`srt`'s configuration and Claude Code's `sandbox` block already define a policy format.** So GuardScene audits those two and defines none of its own (Inference, `01`). It can name `srt` for adopters who have no sandbox.

## 6. Conflicts between the forks, and how they are resolved

1. **"No tool audits agent configuration"** (`04`) **against AgentShield** (`02`, revised). Fork 04 was written before fork 02's review found AgentShield (MIT, about 1,545 stars, created 2026-02-11), which is offline and has permission rules and several agent adapters. Fork 03 found sisakulint's AI-action rules (2026-11-23) and the Trail of Bits auditor for CI agents.

   **Resolution (Inference).** The agent audit is contested, not empty. GuardScene's distinct value is in three things:
   - L1's diff against an approved snapshot, which addresses MCPoison;
   - L8's advisory version table;
   - one findings format shared with the other parts.

   **R3 settles the direction.** GuardScene implements L1–L5 itself, as part of the broader package. A spike compares AgentShield's and sisakulint's rules with L2–L4 and G3, so that GuardScene covers at least what they cover and finds where it can lead. Wrapping either tool is no longer the default; it is an option only where it saves real work. The same holds for every part: Checkov, Prowler or Scorecard covering a check does not stop GuardScene from owning it when the check belongs to the suite's core.
2. **"No free tool spans parts"** (`02`, first draft) **against Checkov, Prowler and Trivy.** It was resolved in fork 02's revision: the gap is the combination in §1, not breadth itself.
3. **The scanner study.** Fork 03 first cited arXiv 2601.14455 v2; v3 has ground truth (poutine P 0.57 / R 0.11, zizmor P 0.23 / R 0.59). **Resolution:** wrap both and triage.
4. **Install scripts in the release job.** Fork 01's reviewer first doubted that any package in the lockfile has an install script, then withdrew the doubt (`package-lock.json:1819`, `:1907`). Both risks stand: install scripts now, and the build beside `id-token`.
5. **The ChainDrop provenance claim.** Fork 05's first draft used it as evidence for D10. Corrected: valid or self-generated provenance defeats D10, so D10 is low severity.
6. **The default branch.** It is resolved in "How this was researched" above. Forks 01, 03 and 05 all grade the alerts against `main`.

## 7. GuardScene's package shape (question 5)

Every item below is Inference from the forks' shared requirements unless cited.

**Boundary.** GuardScene is neutral. It imports and reads nothing of DevScene, `devscene-flow-host` or any other scene. DevScene calls it and maps the findings into `doctor` grades, `init` advice, run-gate outcomes and refusals on DevScene's side. It follows `.claude/context/graphscene.md` → `## What it may depend on` in spirit.

**Core interfaces.**
1. **A check registry.** Each check has:
   - an id (`supply-chain/cooldown`, `github/bypass-actors`, …);
   - its part;
   - its mode: *offline*, *api*, *active* or *home* (opt-in);
   - the access it needs (file paths, or token permissions such as `Administration: read`);
   - a default severity, with the evidence for it;
   - a remedy, naming the platform policy that enforces it where one exists (`03`).
2. **One findings format.** A JSON record per finding: check id, outcome, severity, location, evidence (never a secret value; rule ids and paths only), and remedy. A SARIF export lets GitHub code scanning and IDEs show the findings.
3. **Four outcomes:** *pass*, *finding*, *unreadable (needs X)* and *not applicable*. An API answer that could not be read never grades as pass or fail. That is DevScene's `branchProtection.ts` rule, made general (`03`, shared requirements).
4. **Snapshots and suppression.**
   - **An approved snapshot.** A committed file that turns inventory checks into a diff, so a finding is a new or changed entry (`04`, from MCPoison).
   - **A baseline of known findings**, so "new since baseline" is what fails (`05 → D5`), which answers D-1's alarm fatigue.
   - **Suppressions carry a reason and an expiry** (`01`, addition 2).
5. **Wrappers.**
   - Each wrapped tool runs as a separate process, pinned by version and checksum or digest (`07 → C9`). The Trivy and KICS compromises of March 2026 make this mandatory.
   - The wrapper's output is normalised into the findings format.
   - A missing binary gives *unavailable*, never a pass.
   - AGPL and GPL tools are never installed by GuardScene.
6. **Guards inside the package:**
   - Active checks run only against a committed target list, with proof of control except for loopback and `*.localhost`, DNS resolution pinned for the run, hard rate and payload ceilings, a record of what was sent, and targets never taken from a prompt (`06 → §4`).
   - Cloud scans refuse a principal that can write (`07 → C8`).
   - Home-directory reads need an explicit opt-in (`04`, L7 and L9).
7. **Delivery.**
   - A CLI, `guardscene scan --parts … --format json|sarif`, plus a library API.
   - A scheduled GitHub Action mode (a lean, `03` open question 7), which keeps continuous scanning possible without a hosted app (`03`, open question 7) and keeps self-hosted and maintainer-hosted modes open.
   - GuardScene itself is published with trusted publishing and no install scripts, because a security package is a target (`05 → Principles`).

**Language and home.** Open; see §9.
- **Where:** like `graphscene/` before it, GuardScene can start as its own layer in this repository and be extracted when it has users outside DevScene.
- **Language:** the scenes are Python. The forks' own checks are file parsers and API reads, with nothing that needs TypeScript. `branchProtection.ts` would be ported, and DevScene's TypeScript CLI would call GuardScene's CLI and read JSON.
- **Lean:** a Python package, `guardscene`, in this repository first. This is the synthesis's lean, not a finding.

## 8. Follow-up branches, in order

Each branch is `<type>_<name>`: its goal, then *waits on* (the branches or open questions it depends on).

**Phase 0: DevScene fixes that need no GuardScene.** These are the cheapest, and they protect the publish credential now.

1. **`chore_dependency_alarm`:** turn the nightly red back into a signal.
   - Land the filelock and cross-spawn fixes on `dev`.
   - Add a `dependabot.yml` with `target-branch: dev`, cooldowns and grouping.
   - Give the nightly a baseline so that only new findings fail (D-1, D-7).

   *Waits on:* Q4 and Q13.
2. **`chore_release_job_split`:** keep dependency code away from the publish credential. A build job runs without `id-token`, with `npm ci --ignore-scripts` if the build does not need the two scripts (measure that first, Q20). A publish job behind an `environment:` with a reviewer publishes the built artifact (D-2). *Waits on:* none.
3. **Maintainer settings, no branch:**
   - a tag ruleset for `devscene--v*` and a rule for `publish` (D-3);
   - private vulnerability reporting and a `SECURITY.md` (D-5);
   - `sha_pinning_required` on.
4. **`fix_retrieval_runtime_install`:** make the adopter-side install reproducible, with a lockfile, exact versions and scripts off (D-6). *Waits on:* none.
5. **`chore_build_reference_pins`:** pin the images by digest, checksum the `pg_textsearch` tarball, hash-pin `uvx zizmor` and bring its version current (D-12). *Waits on:* none.

**Phase 1: GuardScene's core and the areas where it can lead first.**

6. **`feat_guardscene_core`:** the layer and what every check uses:
   - the registry, the findings format with its SARIF export, and the four outcomes;
   - snapshots, baselines and suppression with expiry;
   - the pinned-wrapper runner, including C9 pinned scanner provenance and the *unavailable* outcome;
   - the conventions document and the dependency boundary.

   *Waits on:* Q1, Q12, Q13 and Q14.
7. **`feat_guardscene_supply_chain`:** D1–D4, D6 (the new-dependency screen, through public registry APIs), D7, D8 and D10, plus D5 wrapping OSV-Scanner and D9 wrapping Syft or cdxgen. *Waits on:* 6, Q5.
8. **`feat_guardscene_github`:** G4 (porting `branchProtection.ts`'s grading and adding bypass actors), G5–G12, and G1 and G2 (poutine and zizmor for workflows; a pinning scanner and online zizmor for refs). *Waits on:* 6, Q6, Q7 and Q11.
9. **`chore_guardscene_agent_audit_spike`:** find where GuardScene leads before writing its agent rules.
   - Compare AgentShield's and sisakulint's rules, and the Trail of Bits auditor's, with L2–L4 and G3, so that GuardScene's own rules cover at least as much (R3).
   - Name where it leads: the snapshot diff, the advisory table, several clients, one format.
   - Measure L1 and L5 false positives on this repository and 2–3 public ones (`04`, open question 2).

   *Waits on:* none; it can run beside 6.
10. **`feat_guardscene_agents`:**
    - L1–L5, with L5 taking in the prescan's byte classes;
    - L6, wrapping gitleaks;
    - L8, with its advisory table;
    - G3, the agent-in-CI rules;
    - L7, L9 and L10 behind the home-directory opt-in.

    *Waits on:* 6, 9, Q8, Q15 and Q16.

**Phase 2: DevScene uses GuardScene.**

11. **`feat_doctor_guardscene`:** `doctor` calls the GitHub, supply-chain and agent parts. `branch-protection` keeps its sentence and takes its grade from G4. It comes with an `init` advice pass (cooldowns, install scripts, `disableBypassPermissionsMode`, project secret-file read denies). *Waits on:* 7, 8, 10, Q18.
12. **`feat_run_gate_guardscene`:** DevScene's gates and refusals call GuardScene.
    - Run gates:
      - the secret scan and the OSV baseline;
      - D6 after an agent edits a manifest, before `depInstall`;
      - a pattern scan beside the push wrapper's value scan.
    - Refusals before an unattended run on L8. The C4 refusal joins after branch 14.

    *Waits on:* 7, 10, Q2, Q3 and Q19.

**Phase 3: breadth.**

13. **`feat_guardscene_datastores`:** datastore config, SQL migrations (RLS) and Firebase rules (`06`), the framework rule pack on an LGPL engine, and the KICS, gixy and Bandit wrappers. *Waits on:* 6, Q9 and Q21.
14. **`feat_guardscene_cloud`:** C1–C4, C6 and C8, with the Checkov or Trivy and Kubescape wrappers. C7 (Prowler, operator-launched) is in scope only once C8 exists. The C4 refusal then joins branch 12's gate. *Waits on:* 6, Q22.
15. **`feat_guardscene_active_checks`:** the guard first (target list, proof of control, pinned resolution, ceilings, record), then TLS, headers, exposed paths and the ZAP baseline. Supervised only. *Waits on:* 6, Q10 and Q23.

**DevScene-side leads, not ordered:**
- a measurement branch for D-9 (what a `passEnv` name reaches in sandboxed Bash) before any fix (`07`, open question 1);
- sandboxing the bootstrap install, residual 1 (D-11), through the gate launcher's out-of-session arm or `srt` (`01`, addition 9).

## 9. Open questions

**On GuardScene as a whole**
1. **Language, home and licence.** The synthesis leans towards Python, in this repository first, with a permissive licence (§7). None is decided. *Gates branch 6.*
2. **Gate, park or input.** For each part, should a high finding fail Run gates, park the run, or only reach the reviewers (`06`, `05`)? *Gates branch 12.*
3. **Where GuardScene leads.** R3 settles that GuardScene owns the agent audit. Still open: which thin areas to lead in first, and how durable the lead is once agent vendors audit their own settings (`02`). The candidates:
   - the snapshot diff of what runs when a repository opens (L1);
   - the agent advisory table (L8);
   - supply-chain policy across ecosystems (D1–D4);
   - bypass-actor grading (G4);
   - the new-dependency screen (D6).
4. **Dependabot's target.** Should security PRs target `dev` through `target-branch`, reversing the earlier choice not to ship a `dependabot.yml` (`05`, open question 6)? *Gates branch 1.*
5. **The cooldown length** (1, 3 or 7 days), and whether a missing cooldown refuses an unattended run or only warns (`05`, open questions 2–3). *Gates branch 7.*
6. **The token tier.** Should GuardScene expect an admin-level read token for settings checks, or ship a writer profile that grades less (`03`, open question 1)? *Gates branch 8.*
7. **Bypass grading.** Is `dev-protection`'s admin `PULL_REQUEST` bypass intended, and should G4 warn on that mode or only on `always` (`01`, open question 1)? After the series ends, is the restored `main` bypass a finding or an accepted exception (`03`, open question 8; R2)? *Gates branch 8.*
8. **Home-directory reads** (L7, L9). Should GuardScene read `~`, SSH key bodies and transcripts at all, and under what contract (`04`, open question 1)? *Gates branch 10.*
9. **Product-tied checks** (Supabase, Firebase). Are they in scope for a neutral package (`06`, open question 4)? *Gates branch 13.*
10. **Licences and the law.** Is calling an AGPL or GPL binary as a separate process enough? Is DNS TXT proof plus a committed target list enough for active checks (`06`, open question 7)? Both are legal questions. *The second gates branch 15.*
11. **Continuous mode.** Should GuardScene offer a scheduled GitHub Action mode, as Allstar does (`03`, open question 7)?

**On the core (branch 6)**

12. **Wrapped binaries.** Should GuardScene install zizmor, poutine, sisakulint and the others pinned, as `uvx zizmor@<pin>` already does, or report them *unavailable* (`03`, open question 2)?
13. **The baseline's form.** Is the "new since baseline" state a committed, reviewable file, or a workflow artifact, which is not tamper-evident (`05`, open question 4)?
14. **Hosted mode.** A hosted GuardScene would hold adopters' read credentials. Nothing above closes that off, and only the maintainer can take the step (`07`, open question 5).

**On the agent part (branch 10)**

15. **Client breadth.** How many agent clients should the first version support (`04`, open question 3)?
16. **L8's table.** Who keeps it current, and is an opt-in GHSA refresh acceptable (`04`, open question 4)? Is an opt-in Snyk Agent Scan wrapper worth its account and data-sharing requirement (`04`, open question 5)?
17. **Roadmap item 21.** Does denying `~/.npmrc` break a run (`04`, open question 6)?

**On DevScene's adoption (branches 11 and 12)**

18. **The project secret-file read deny** (`.env*`). Is it opt-in or opt-out, given apps whose tests read `.env` (`01`, open question 4)?
19. **Pattern scans in unattended runs.** May a pattern secret scanner refuse an unattended push on a false positive, or only report (`01`, open question 5)? Can D6's registry lookups run inside the sandbox domain list, or must they run before the gate (`05`, open question 5)?

**On the breadth branches (13–15)**

20. **The release build.** Does the CLI build, or `@huggingface/transformers` at run time, need the `onnxruntime-node` and `protobufjs` install scripts (`05`, open question 1)? *Gates branch 2.*
21. **The application-security rule pack.** How large is it, and which stacks come first? Semgrep CE or Opengrep as the engine? How should `0.0.0.0` false positives be handled (`06`, open questions 2, 3 and 6)?
22. **The cloud defaults.** Checkov or Trivy as the default IaC scanner? C7 in a first version? GuardScene's own cloud-key patterns, or gitleaks (`07`, open questions 2–4)?
23. **Active checks in v1,** or later, given the cost of the guard (`06`, open question 5)?
24. **Other measurements owed:**
    - what a `passEnv` name reaches in sandboxed Bash (D-9);
    - the REST path for execution protections (`03`, open question 5);
    - the false-positive rate of L1 and L5 (branch 9).

## Review response

The synthesis review ([`reviews/README.md`](reviews/README.md)) was a FAIL (3 MF, 6 SF, 3 NtH). Every finding is applied:
- **MF1:** the §3 table now labels its Inference rows (D-2, D-4, D-8, D-9 and D-10) as such.
- **MF2:** §8 is rewritten:
  - every branch now names what it waits on;
  - D6 is built in branch 7, G3 in branch 10, and C6 and C8 in branch 14, with C7 gated on C8;
  - the C4 refusal joins only after branch 14.
- **MF3:** R3 wording is applied in §1, §2 and the G3 cell.
- **SF1:** the incident path is s1ngularity's, from `02`; the extension to Clinejection and ChainDrop is labelled Inference.
- **SF2:** §9 now carries the forks' open questions, grouped by the branch each gates. The scheduled Action mode, the Checkov default and the licence are marked as leans.
- **SF3:** D-1 corrected: 7 alerts fixed on `dev`, 32 remaining.
- **SF4:** the "DevScene takes" column is completed.
- **SF5:** D-11 (the bootstrap install) and D-12 (mutable references) added, and both appear in §8.
- **SF6:** the Trivy caveat is added.
- **NtH1:** G2's tools are corrected in branch 8.
- **NtH2:** fork 01's re-review NtH1 is left unapplied. It is a small overlap the reviewer marked optional, and the fork table's "applied" means every Must Fix and Should Fix was applied.
- **NtH3:** the missing "Stays" rows are added.
