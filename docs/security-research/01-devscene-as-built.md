# Security package research — DevScene's security as built

**Who reads this:** the maintainer deciding what GuardScene holds and what DevScene keeps, and the synthesis author. **It owns:** the inventory of DevScene's security capabilities on this branch, their stated residuals, what is missing, a ranked list of additions, and the extraction verdict per capability, the sandbox included. **It does not own:** demand and the tool landscape (fork 02), per-part threat models and tool licences (forks 03–07), or the package's shape (the synthesis).

## How this was researched

**Date and route.** One pass on 2026-12-21, on branch `chore_security_research` at `d8c1848e`, under [`_brief.md`](_brief.md), reading the sources the brief's fork-01 row names; nothing was run.

**Live reads** (all GET, no secret printed): `gh api` on `repos/firu-daniel/devscene`, its `dependabot/alerts`, `rulesets`, `private-vulnerability-reporting` and `actions/permissions{,/workflow}`; one GraphQL read of `rulesets.bypassActors`; `gh pr list --author app/dependabot`; `gh run list`/`gh run view --log-failed` on `supply-chain.yml`. None was refused. **Web**, retrieved 2026-12-21: `https://github.com/anthropic-experimental/sandbox-runtime` (fetched); `https://docs.github.com/en/rest/repos/rules` and `https://code.claude.com/docs/en/sandboxing`, cited from the review's fetches of them.

**Three kinds of statement**, as in `docs/tracescene-research/_brief.md` → `## Rules for every fork file`. **Documented** means a source states it, cited as `path:line`, `path → heading`, an API answer or a URL. **Inference** is my own conclusion and is marked. **Unverified** is marked where it occurs.

**Two default branches.** `devscene.config.json:4` has `"defaultBranch": "dev"`, while GitHub reports `"default_branch":"main"` (`gh api repos/firu-daniel/devscene`; also `.github/workflows/supply-chain.yml:21-22`). Dependabot grades and patches GitHub's default, so the 39 alerts are on `main`'s manifests and its fix PRs target `main` (§2). The nightly audits `dev`, the trunk (`supply-chain.yml:24-25`).

**Searches that found nothing.** No `SECURITY.md` at the root. No `.github/dependabot.yml`. No mention of gitleaks, trufflehog, osv-scanner, Semgrep or Scorecard outside two RAG research files. No `.env` rule in the profile templates or in `writeProtection.ts`. No release-age cooldown (npm's `min-release-age`, pnpm's `minimumReleaseAge`, uv's `exclude-newer`) in `package.json`, `cli/package.json` or `pyproject.toml`, and no `.npmrc`.

## 1. The inventory

Each control is marked **D** (bound to DevScene's concepts: config, protected set, `scriptsDir`, run copies, watcher) or **G** (meaningful in any repository).

### 1.1 The Claude Code layer: guards, profile, allowlists

The seven guards are registered in `plugin/hooks/hooks.json:3-42`: six under `Bash` and `git-trust-file-guard.sh` under `Edit|Write|NotebookEdit`. Their powers are in `plugin/hooks/README.md:7-15`.

| Guard | Powers | Protects against | Open residual | D/G |
|---|---|---|---|---|
| `autonomous-protected-branch-guard.sh` | deny | push, merge or rebase onto a protected branch, globs and `--all` included (`README.md:9`) | argument-less `jj git push` (`:46`) | D |
| `git-commit-branch-guard.sh` | allow / ask | commits on a protected or detached HEAD; never `--amend` (`:10`) | prompts only | D |
| `git-rewrite-branch-guard.sh` | allow | in-workspace `git mv`/`git rm`/`rm` (`:11`) | `a`, `d` (`docs/guard-verification.md:602`, `:605`) | D |
| `autonomous-script-allowlist-guard.sh` | allow | scripts under `scriptsDir` minus five basenames (`:12`, `:76-82`) | `j` closed (`:611`) | D |
| `allow-safe-compounds.sh` | allow | compounds of safe prefixes; never ref-deleting `git branch` (`:13`; `harness-config-lib.sh:1918`) | `h`, cost only | D, G core |
| `allow-qa-credentials-read.sh` | allow | read-only access to `qa.credentialsPath` (`:14`) | `k`, `l` (`:612-613`) | D |
| `git-trust-file-guard.sh` | deny | file-tool writes to git's redirection files, symlinks resolved (`:15`) | none stated; applies everywhere (`:46`) | **G** |

Six guards are silent without a `devscene.config.json` (`README.md:42-46`), and the allow-only ones fail closed by staying silent (`README.md:66`). The README calls them "the fast on-box feedback layer"; "a forge-side branch ruleset is the only real floor" (`README.md:46`).

**The permission profile** (`cli/templates/claude/settings.autonomous.json`):
- `defaultMode` is `dontAsk` (`:109`), so an `ask` match is a refusal.
- The deny floor (`:68`) holds `rm -rf`, `git branch -D/-d/-M/-m`, `git commit --amend`, `WebFetch`, `WebSearch`, `curl`, `wget`, `nc`, `ncat`, `socat`, `ssh`, `scp`, `sftp`, `ftp`, `telnet` and `rsync`.
- The ask list (`:89`) holds every history-moving git verb, `git push`, `git tag`, `git remote add/remove/set-url` and the deploy wrapper.
- The profile admits that the network-client denies "are prefix matches on the command string, so without the sandbox they are cosmetic" (`docs/sandbox-record.md:70`).
- `doctor` grades it (`checks.ts:5080`, `:5198`, `:5224`, `:5321`, `:5435`, `:5512`, `:5886`); a hand edit removes the protection it touches and only `doctor` notices (residual 14, `sandbox-record.md:307`). — D.

**Agent `tools:` allowlists.** Every `plugin/agents/*.md` declares `tools:`, and only `qa-tester.md` names browser MCP tools. The rule (`.claude/CLAUDE.md` → `## Agent authoring rules`) is enforced by review; no check in `checks.ts` enforces it (Inference from the id list). — G as a rule.

### 1.2 The unattended OS sandbox

**What it is.** It is Claude Code's own sandbox (Seatbelt on macOS, bubblewrap on Linux/WSL2), configured strictly: `enabled`, `failIfUnavailable: true`, `allowUnsandboxedCommands: false`, `network.strictAllowlist: true`, `allowedDomains: []` (`settings.autonomous.json:114-129`). The template also carries a `credentials` block that denies 15 home-directory paths (`~/.ssh`, `~/.aws`, `~/.config/gh`, `~/.gnupg`, `~/.netrc`, `~/.git-credentials`, `~/.docker/config.json`, `~/.kube`, gcloud, azure, and five shell rc files) and six environment variables (`GH_TOKEN`, `GITHUB_TOKEN`, `HARNESS_PR_TOKEN`, `NPM_TOKEN`, `ANTHROPIC_API_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`) (`:129-153`). Because the file tools run outside the sandbox, `applySandbox` derives a `Read` deny pair per path (`cli/src/generators/sandboxProfile.ts:15-17`, `:172`).

**What DevScene adds on top of the runtime:** a write-protection set, so everything that runs outside the sandbox is `denyWrite` plus `Edit`-denied (`cli/src/generators/writeProtection.ts:4-11`); four excluded scripts, each in one spelling, the main checkout's absolute path (`outerLoopScripts.ts:214-216`, `:289`; `sandbox-record.md:23-32`); per-run profile copies checked at launch (residual 11); a domain list with a reason per entry, shipping only `127.0.0.1` for browser QA (`sandbox-record.md:62`); and a measured evidence record, `docs/sandbox-verification.md`.

**Stated residuals** (`sandbox-record.md` → `## 6`): the bootstrap's `commands.depInstall` and `commands.build` run unsandboxed, lifecycle scripts included (`:177`); `PATH` chooses an excluded wrapper's binaries (`:209`); the file tools are held by permission rules alone (`:309`); hooks, MCP servers, LSP and `apiKeyHelper` run outside with full access (`:310`); a domain entry is an exfiltration path, since the proxy does not inspect TLS (`:64`, `docs/cli.md:545`).

**Gap (Inference):** the credentials list covers home-directory stores only. A project `.env` in the checkout is readable by the file tools, through the profile's `Read(//<repo root>/**)` allow (`permissionProfile.ts:770-779`), and by sandboxed Bash, because the sandbox allows reads by default. Only the LLM screen's `secret-access` check (`prompt-injection-reviewer.md`, `## The checks`) speaks to it, and that screen is a tripwire. Strict egress limits where such a secret can go. It does not stop the secret entering the model context.

### 1.3 The git layer: pre-push guard and wrappers

**The pre-push guard.** `init` writes `<githooksDir>/pre-push` and points `core.hooksPath` at it only when the key is unset or already DevScene's (`cli/src/generators/githooks.ts:49-54`, `:112`). It refuses a push to a protected branch whoever invokes git (`cli/templates/githooks/README.md:3`). Residuals: it does not see `jj git push` (same line), and tag pushes pass both it and the guard (`ROADMAP.md:154`, open). `doctor pre-push-guard` (`checks.ts:1499`) and `protected-set` (`:1579`) grade it. — D: the protected set and config.

**The commit, push, refresh and worktree wrappers.** They run unsandboxed, so each one checks its target before any git call, in seven steps (`sandbox-record.md:40-48`): drop the inherited `GIT_*` environment (`hr_git_env_drop`, `scripts/lib/harness-run-lib.sh:837`), place the main checkout from the script's own location, refuse an unreadable config, check the target (`hr_wrapper_target_check_var`, `:1090`) and the per-working-copy config, pin `core.hooksPath` (`hr_pinned_hooks_path`, `:1774`), and read the branch once. Runs are cut from a trusted base (`hr_run_trusted_base_var`, `:4401`). `push-branch.sh` adds two refusals:
- **Credential scan** (`cli/templates/scripts/push-branch.sh:69-97`). It scans the commits to send for the *values* of the operator's known credentials: `GH_TOKEN`/`GITHUB_TOKEN`, `HARNESS_PR_TOKEN`/`DEVSCENE_GIT_TOKEN`, `http.*.extraheader`, `store --file` helpers, `~/.git-credentials` and the XDG credential file, each raw and as base64 of `x-access-token:<value>` (`push-branch.sh:76-80`; called at `:633` and `:639`; `harness-run-lib.sh:6060`, `:6143`). A hit prints the label, never the value. Stated residual: an encoded or split copy is not caught (`push-branch.sh:94-95`).
- **Workflow refusal**: no unattended push changes `.github/workflows/` (`push-branch.sh:99-121`).

No row measures either (`sandbox-record.md:50`).

**Gap (Inference):** the scan matches values the machine already holds, not credential *patterns*, so a third-party API key or private key an agent commits passes it. GitHub push protection is on here (§2); whether every adopter's private repository has it is **Unverified** (fork 03). — The env hygiene and value scan are G; the target checks are D.

### 1.4 The input layer: the prompt-injection screen

The deterministic half, `scripts/prompt-injection-screen.sh prescan`, flags invisible Unicode, bidi controls, HTML comments, encoded blobs (120+ base64 or 128+ hex characters) and forged untrusted-data markers (`prompt-injection-screen.sh:29-45`). The LLM half, `prompt-injection-reviewer`, has 13 check ids and returns `UNSAFE` when unsure (`plugin/agents/prompt-injection-reviewer.md` → `## The checks`). Both are "A TRIPWIRE, NOT A BOUNDARY" (`prompt-injection-screen.sh:7-10`). `untrusted_input.md` defines task data, the markers and the laundering check (`plugin/instructions/untrusted_input.md:11-28`, `:46-48`). It screens only files a person added to a run (`prompt-injection-screen.sh:51-57`). — The prescan byte classes are **G**; the LLM checks are G in substance and D in wording; the file set and markers are D.

### 1.5 The GitHub layer: doctor and remote execution

**`doctor` checks that bear on security** (`cli/src/doctor/checks.ts`): `branch-protection` (`:3530`; push, force-push and deletion blocked by a ruleset or classic protection, unread answers credited neither way, `branchProtection.ts:23-41`), `remote` (`:1348`), `remote-execution` (`:2824`), `remote-github` (`:3115`, secrets, variables and workflows with `--check-github`), `command-permissions` (`:3813`), `job-surfaces` (`:6801`), `jj-repository` (`:1210`) and `sandbox-prerequisites` (`:5740`). `branch-protection` states its own gap: "**Not graded: ruleset bypass actors and the org-level ruleset view**" (`branchProtection.ts:14-16`).

**Remote execution** (`docs/remote-execution.md` → `## 11. Security`, `:979-1040`): inputs reach shell only through `env:` (`:989`); every `uses:` is SHA-pinned (`:993`); `permissions: {}` at workflow level with job grants, and `persist-credentials` only where a job pushes (`:995`); `DEVSCENE_GIT_TOKEN` never in the agent `run` job, and the push credential out of `.git/config` (`:1002-1012`); a `DEVSCENE_RUN_ACTORS` gate first in each credential job (`:1017`); the `job-surfaces` refusal before any branch script runs (`:1021`); no `pull_request_target`; zizmor's remaining findings stated, not suppressed. Stated residuals: the workflow file runs as the branch carries it; bootstrap install and build run unsandboxed with the push credential and job `GH_TOKEN` in reach (`:1027`); off the measured runner image the design is "hygiene, not a boundary" (`:1004`). — D throughout; the *rules* are generic CI hardening.

### 1.6 The repository's own supply chain

- `.github/workflows/supply-chain.yml` runs nightly and is never a required check (`:10`). It runs `npm ci --ignore-scripts` (`:61`), `npm audit --audit-level=moderate` (`:62`), `uv audit --frozen` on both locks (`:76-78`), `check-rendered-workflows.mjs --zizmor-online` (`:101`) and a model-revision pin check. Every action is pinned to a SHA, and every checkout has `persist-credentials: false`.
- `release-npm.yml` publishes through OIDC trusted publishing (`id-token: write`, `contents: read`, `:16-21`) with provenance (`:63`), on any `devscene--v*` tag push (`:12-14`), with no `environment:` gate. Two kinds of third-party code run in that one job. (i) The install is a plain `npm ci` (`:62`), and the lock carries two dev packages with `"hasInstallScript": true`, `onnxruntime-node` and `protobufjs` (`package-lock.json:1814-1819`, `:1902-1907`), so their install scripts run beside `id-token`. (ii) `npm publish --workspace cli` (`:64`) runs `prepublishOnly: npm run build` (`cli/package.json:17`), which executes dependency code (`tsc`) whatever `--ignore-scripts` says. Inference: both are latent, because `npm ci` installs only integrity-pinned lock entries, so an attack first needs a poisoned lock change merged. The structural fix is to build in a job without `id-token` and publish the built artifact from a job behind an `environment:`.
- Offline zizmor and actionlint are gate 14 legs, `SKIPPED` when absent (`docs/development.md:165`). There is no `dependabot.yml` and no cooldown.

### 1.7 QA credentials

Accounts live in a gitignored file named by `qa.credentialsPath`, beside a committed example holding no value (`cli/templates/claude/qa-accounts.env.example:1-11`; `cli/src/generators/repoRoot.ts:18`), read only through `allow-qa-credentials-read.sh`. No `doctor` check confirms the file is untracked (`credentialsPath` is absent from `checks.ts`). — D binding, G idea.

## 2. The repository's posture, read live

| Setting (`gh api`, 2026-12-21) | Value | Reading |
|---|---|---|
| visibility | public | — |
| secret scanning / push protection | enabled / enabled | good floor |
| non-provider patterns, validity checks | disabled / disabled | generic keys not caught |
| private vulnerability reporting | `{"enabled":false}` | no `SECURITY.md` either: no private route for a reporter |
| default `GITHUB_TOKEN` | `read`, `can_approve_pull_request_reviews: false` | good |
| allowed actions | `all`, `sha_pinning_required: false` | every workflow already pins, so requiring it costs nothing (Inference) |
| `main-protection` ruleset | deletion, non_fast_forward, pull_request, update; **no bypass actors** | covered |
| `dev-protection` ruleset | deletion, non_fast_forward, pull_request; **bypass: role `admin` (id 5), mode `PULL_REQUEST`** (GraphQL `bypassActors.repositoryRoleName`) | see below |

**What `doctor` would report for `dev`.** `dev` is in `protectedBranches`, and its three rules map to all three needs (`branchProtection.ts:36-41`), so `branch-protection` would print that a ruleset blocks direct pushes, force pushes and deletion on `dev`, and pass, saying nothing of the admin bypass (Inference: derived from the code, not run). GitHub documents that "`pull_request` means that an actor can only bypass rules on pull requests" (`https://docs.github.com/en/rest/repos/rules`), so the bypass lets an admin merge a pull request without meeting the rules, not push directly. That is a smaller hole than an `always` bypass, but `doctor` cannot tell the two apart. A bypass check should read `repositoryRoleName`, not hardcode role ids.

**Dependabot: 39 open alerts on `main`**, created 2026-11-05 to 2026-12-13:

| Severity | Count | Package (manifest, scope) | First patched |
|---|---|---|---|
| high | 2 | `cross-spawn` (`package-lock.json`, development) | 7.1.0 / 7.1.1 |
| moderate | 4 | `hono` (lock, development) | 4.13.16 |
| moderate | 1 | `qs` (lock, development) | 6.16.1 |
| moderate | 5 | `filelock` (`docs-retrieval-service/uv.lock`, runtime) | 4.3.0 |
| moderate | 1 | `opentelemetry-api` (same lock, runtime) | 1.45.2 |
| low | 25 + 1 | `filelock` (same lock); `hono` | 4.2.12 / 4.3.0; 4.13.16 |

Both `cross-spawn` alerts are Windows-only command and argument injection (`>= 7.0.0, < 7.1.1`). The `dev` lock still resolves `cross-spawn` 7.0.6 (`package-lock.json:1001-1002`) and `filelock` 4.2.1 (`docs-retrieval-service/uv.lock:389-390`). So the trunk carries them too.

**The nightly alarm has not worked for two months.** The workflow's whole history is 71 runs: 59 failed and 12 succeeded. The last success was 2026-10-22 (schedule), and every one of the 58 runs since 2026-10-23 failed (`gh run list`). On 2026-12-20, `npm-audit` failed on `cross-spawn` (critical) and `semver` (moderate), and `uv-audit` reported "filelock 4.2.1 has 30 known vulnerabilities"; `zizmor-online` and `model-revisions` passed (`gh run view --log-failed`). The policy is that "the mail GitHub sends for a red scheduled run is the alert" (`supply-chain.yml:11-12`).

**The fixes exist and go unmerged.** Dependabot security updates are enabled (`security_and_analysis`). Open fix PRs cover every alerted package: #582 (`cross-spawn` → 7.1.2) and #538 (`filelock` → 4.3.0) against **`main`**, and #367 (`opentelemetry-api`), #360 (`hono`) and #259 (`qs`) against **`dev`**. The oldest is from 2026-11-05 (`gh pr list --author app/dependabot`). Inference: detection and proposal both work, and the response loop does not. The two fixes that matter most target `main`, a publish branch the trunk does not take changes back from, so merging them would not clear the nightly on `dev`. The exposure is modest (Windows-only dev tooling; local lock races in `filelock`), but a red that lasts two months is no longer a signal. A package that only adds findings would land in the same unread channel.

## 3. What the inventory says

1. **Most hard controls configure someone else's enforcement**: Claude Code's sandbox, GitHub's rulesets and push protection. DevScene's code mostly *derives* the settings, *grades* them (`doctor`) and *records* their measurement. Inference: that pattern generalises; the enforcement does not.
2. **The guards parse shell strings**, with 13 inventory residuals (`docs/guard-verification.md:596-614`), and call themselves the feedback layer, not the floor. Inference: a generic command-string firewall is a poor package candidate.
3. **`doctor` grades DevScene's own setup, not general posture**: nothing on secret scanning, Dependabot, private vulnerability reporting, token defaults, Actions allow-lists, bypass actors, project `.env` files, MCP pinning or the adopter's own workflows.

## What DevScene could add

Ranked by value over cost. "Where" names the DevScene seam. Most items would be GuardScene checks that DevScene calls.

| # | Addition | Value | Cost | Where |
|---|---|---|---|---|
| 1 | **Grade ruleset bypass actors**: read each ruleset's bypass actors (REST `rulesets/{id}`, or GraphQL `repositoryRoleName`) and org rulesets; warn on a `pull_request` bypass, fail on `always` for a protected branch | high: this repo's `dev` shows it is real | low: one more endpoint, same grading module | `doctor branch-protection` |
| 2 | **Close the response loop**: a `.github/dependabot.yml` whose security updates target the trunk (`dev`), not GitHub's default; a named merge or triage owner; an ignore entry with an expiry and a reason for what is accepted; a nightly summary that separates new findings from known ones | high: restores the alarm | low | this repo's CI; later a GuardScene report mode, and a `doctor` warning when `defaultBranch` differs from GitHub's |
| 3 | **Split the release job**: build (`npm ci --ignore-scripts`, then the build) in a job without `id-token`; publish the built artifact from a job behind an `environment:` with a reviewer | high (protects the publish credential) | low; check that the two install-script packages are not needed for the CLI build | this repo only |
| 4 | **Repository hygiene checks** via read-only API: secret scanning and push protection on, private vulnerability reporting on, `SECURITY.md` present, default token `read`, "Actions can approve PRs" off, `sha_pinning_required` on, Dependabot alerts on | medium-high | low | `doctor --check-github`, `init` suggestions |
| 5 | **Pattern-based secret scan on the push wrapper's send set**, beside the value scan (wrap gitleaks or an equivalent ruleset; fork 04/05 own the tool choice) | medium-high: closes the third-party-key gap in §1.3 | medium: a binary dependency, plus false positives that refuse pushes | `push-branch.sh`, and a run gate |
| 6 | **Project secret files in the profile**: `Read` deny plus a sandbox `denyRead` for `.env*`, `*.pem`, `id_*`, configurable, so agents do not take repository secrets into context | medium | low; may break apps whose tests read `.env` | `init` profile, `profile-*` check |
| 7 | **Agent-configuration lint**: every `.claude/agents/*.md` has `tools:`; no `bypassPermissions`; no unpinned `npx` MCP server in `.mcp.json`; no stray `settings.local.json` committed | medium | low | `doctor` (rule already exists in prose) |
| 8 | **Dependency cooldown and lockfile policy** for adopters: suggest npm `min-release-age` / pnpm `minimumReleaseAge` / uv `exclude-newer`, `npm ci --ignore-scripts` where the stack allows | medium | low to suggest, high to enforce | `init` suggestions, a run gate on lockfile diffs |
| 9 | **Sandbox the bootstrap install** (residual 1) with the gate launcher's out-of-session bwrap/Seatbelt arm, or `srt` | high: the largest unsandboxed code-execution path | high: network needed for install | DevScene, not the package |
| 10 | **Adopter-workflow audit**: zizmor on the adopter's *own* workflows | medium | low (wrap) | `doctor` or a run gate |
| 11 | Protected tag patterns (`ROADMAP.md:154`); a tracked-check on `qa.credentialsPath` and `pushEnvPath` | low-medium | very low | guards; `doctor` |

The Security reviewer (`ROADMAP.md:109`) and outbound HTTP listener (`:153`) are open roadmap items; the first fits after items 1–7, the second overlaps the sandbox proxy.

## Extraction

The test: does the logic mean the same thing in a repository that has never heard of DevScene, without reading its config, protected set, `scriptsDir`, run copies or watcher? *Splits* means a generic core moves and DevScene's binding (which config feeds it, how a finding maps to a `doctor` grade or refusal) stays.

| Capability | Verdict | Reason |
|---|---|---|
| Six command guards | **Stays** | Defined by DevScene's jurisdiction, protected set, `scriptsDir`, deny-list basenames and run copies (`README.md:42-46`, `:70`). A generic version would be a shell firewall with the same unbounded residual class. |
| `git-trust-file-guard.sh` | **Splits** | The rule is generic and already applies in every repository (`README.md:46`). A GuardScene check can assert "the agent config denies writes to git's redirection files"; the hook stays a plugin asset. |
| `hc_piece_is_never_safe` (ref-deleting `git branch` in any abbreviation) | **Stays** | It exists to close a gap between DevScene's own allow guards and its profile (`README.md:94`). |
| Permission-profile generator | **Stays** | Every rule is derived from DevScene paths. |
| Profile grading checks (`profile-deny-floor`, `-sandbox`, `-write-protection`, `-drift`) | **Splits** | A neutral "Claude Code settings audit" moves: sandbox on and strict, `allowUnsandboxedCommands` false, a network-client and destructive-git deny floor, credential paths read-denied, `excludedCommands` naming only non-writable absolute paths. DevScene's computed expectations (`expectedSandbox`, `protectedPaths`) stay and are passed in as policy. |
| Agent `tools:` rule | **Moves** (as a check) | "Every subagent declares an allowlist; browser and MCP namespaces only where named" names no DevScene concept. DevScene would configure which agent is the browser one. |
| **The sandbox** (runtime config, write protection, excluded wrappers, per-run copies, launcher) | **Stays** | See below. |
| Sandbox domain list (`allowedDomains` with reasons) | **Splits, small** | A generic check fits ("each allowed domain has a reason; flag broad hosts like `github.com` or `*.amazonaws.com` as exfiltration paths", per `sandbox-record.md:64`). DevScene's list, its `reason` field and its loopback rule stay. |
| Sandbox verification probes (`sandbox-probe.sh`, `sandbox-verification.md` rows) | **Stays**, with one lead | They run against DevScene's profile and wrappers. A generic probe kit (read `~/.ssh`, reach a non-allowed host, write outside roots) could be a later active mode, but it must launch an agent runtime. Not now. |
| Pre-push guard and `core.hooksPath` wiring | **Stays** | Generated from the protected set; `init` owns `core.hooksPath`. A generic check is possible but thin. |
| Wrapper target checks (`hr_wrapper_target_check_var`, worktree config, hooks pin) | **Stays** | Defined by main checkout, run copy and worktree. |
| `hr_git_env_drop`, hooks pin | **Stays** | Short helpers, not worth a dependency. |
| Push credential value scan (`hr_credential_values_var` + `hr_stream_has_credential`) | **Splits** | Generic core: collect the secrets this machine and repo's git config hold, encode them as git sends them, scan a commit range, report the label never the value. Whether a public scanner already matches known values this way is **Unverified** (forks 04/05). DevScene keeps the wrapper, refusal record and job-token route. |
| Workflow-path push refusal | **Stays** | It is a DevScene policy for unattended pushes. GuardScene can offer the generic CI checks instead. |
| Prescan byte classes (invisible Unicode, bidi, encoded blobs, comment hiding) | **Moves** | `prompt-injection-screen.sh:35-45` names no DevScene concept but the marker id and the review-round exception, which become configuration. It generalises to a hidden-instruction scan of any agent input file (`CLAUDE.md`, `AGENTS.md`, `.cursorrules`, MCP tool descriptions). |
| LLM screen (`prompt-injection-reviewer`) and `untrusted_input.md` | **Stays** | Bound to DevScene's engines, return schema, routing and laundering rule. The check taxonomy could ship as data. Inference: a model-backed check would give a static package a provider dependency. |
| `doctor branch-protection` grading (`branchProtection.ts`) | **Splits** | Already pure: it takes `gh api` answers as arguments and spawns nothing (`branchProtection.ts:10-12`). The grading, plus the bypass-actor grade (addition 1), moves; DevScene keeps which branches and the remedy wording. |
| `remote-github`, `remote-execution`, `job-surfaces` | **Stays** | DevScene's workflows, secrets and surface paths; only `job-surfaces`' idea is generic. |
| Rendered-workflow hardening and `check-rendered-workflows.mjs` | **Splits** | The rules are a zizmor wrapper plus a few own checks; DevScene keeps its residual set and render step. |
| Nightly supply-chain workflow | **Splits** | npm audit, uv audit and zizmor wrapping with an ignore-with-expiry triage (addition 2) is generic. The model-revision check stays. |
| QA credentials read guard | **Stays**; the "declared secret file is untracked" check **moves** | — |

**The sandbox question.** The evidence supports the maintainer's lean, for four reasons:
1. **The runtime is not DevScene's to extract.** DevScene configures Claude Code's sandbox through `settings.autonomous.json`. The underlying runtime is already a standalone open-source project: Anthropic's sandbox runtime (`srt`), Apache-2.0, usable as a CLI and a library outside Claude Code, on macOS (Seatbelt) and Linux (bubblewrap), with Windows in alpha. It is described as a beta research preview (`https://github.com/anthropic-experimental/sandbox-runtime`). A generic sandbox in GuardScene would duplicate it.
2. **What DevScene adds is its own topology.** The write-protection set (`writeProtection.ts:4-5`) is computed from DevScene's outer-loop table, flows, Python layout, hooks and run registry; the four exclusions exist because a sandboxed git cannot write the main checkout's `.git` and SSH pushes fail on macOS (`sandbox-record.md:36-37`).
3. **Most residuals are DevScene's, but not all.** Residuals 1–4, 6–15, 18 and 19 concern the watcher's git calls, run copies, bootstrap, placeholders and the per-run profile. Residual 5 (`PATH` chooses the binaries, `sandbox-record.md:209`) is generic. Residuals 16 and 17 (file tools, hooks, MCP servers and `apiKeyHelper` run outside, `:309-310`) are facts about Claude Code's runtime (`https://code.claude.com/docs/en/sandboxing`). Those three are exactly what a neutral settings audit can check.
4. **The evidence record is per-host, per-version and per-profile** (e.g. `N5`, `sandbox-record.md:74-79`).

**The policy format.** The brief asks whether a policy format could move. One already exists upstream: `srt`'s config, with `network.allowedDomains/deniedDomains` and `filesystem.denyRead/allowWrite/denyWrite` (sandbox-runtime README), and Claude Code's own `sandbox` settings block. Inference: GuardScene should audit those two formats and define none of its own. A third format would only need translating back into them.

Against the lean, with the evidence it has: three small generic pieces exist. The profile-audit core, the domain-list review and, later, a probe kit could each be a GuardScene check that *audits* any agent sandbox configuration. None of them *is* the sandbox. Inference: GuardScene should audit sandboxes, never provide one, and could name `srt` as the runtime for adopters who have none.

## Open questions

1. Is the `dev-protection` admin bypass intended (an admin merging their own pull requests), and should `doctor` warn on a `pull_request`-mode bypass or only on `always`?
2. Who triages the nightly audit, and is an ignore file with expiry acceptable, or should the job open or refresh one issue instead of mailing on red?
3. Should the release job move behind an `environment:` with a required reviewer? It costs one click per release.
4. Is a project-secret read deny (`.env*`) acceptable as a default, given apps whose tests read `.env`? Is it opt-out or opt-in?
5. Would a pattern secret scanner in the push wrapper (a binary dependency that can refuse a push on a false positive) be acceptable in unattended runs, or only as a report?
6. Language for GuardScene (the movable grading is TypeScript, the prescan bash): for the synthesis.

## Fork verdict

DevScene's security is deep but narrow: a well-measured containment system for its own unattended runs that states its residuals plainly, while its hard floors belong to Claude Code and GitHub. The most useful findings are about posture: the nightly supply-chain alarm has been red for two months beside 39 open Dependabot alerts whose fix PRs sit unmerged, two of them on `main` rather than the trunk; `doctor` would pass `dev` while its ruleset carries an admin pull-request bypass that `branchProtection.ts` admits it does not grade; and the publish job runs install scripts and the build beside `id-token: write`. The generic pieces are small and clear: the prescan byte classes, the known-value credential scan, the branch-protection grading plus bypass actors, a Claude Code settings and agent-allowlist audit, and the CI rules as a zizmor wrapper. The guards, wrappers, protected-set machinery and the sandbox stay; the sandbox lean holds, since the runtime already exists upstream as `srt` and what DevScene adds is its own topology. I am confident in the inventory and the live readings, less so in the inferred costs of the ranking.

## Review response

- **MF1** — applied: last success 2026-10-22, 58 failures since 2026-10-23, 71 runs being the whole history (re-checked with `gh run list`).
- **MF2** — applied: the hono moderate row reads 4; the rows sum to 39.
- **SF1** — applied: §2 now states that security updates are on and fix PRs #582, #538 (on `main`) and #367, #360, #259 (on `dev`) sit unmerged; addition 2 is re-aimed at trunk-targeted updates and an owner.
- **SF2** — applied in part: `prepublishOnly` and the build/publish job split are added, and the risk is labelled latent. The claim that no package has an install script was not taken: `package-lock.json:1819` and `:1907` mark `onnxruntime-node` and `protobufjs` `"hasInstallScript": true`, so the plain `npm ci` does run install scripts beside `id-token`.
- **SF3** — applied: role 5 is Documented as `admin` in `PULL_REQUEST` mode from GraphQL `bypassActors`; what `doctor` would print is stated; addition 1 reads `repositoryRoleName`; the verdict is revised.
- **SF4** — applied: the correction now names `devscene.config.json:4` (`dev`) against GitHub's `main`, not the brief.
- **SF5** — applied: a policy-format paragraph (GuardScene audits `srt`'s and Claude Code's formats, defines none), and reason 3 now separates DevScene's residuals from 5, 16 and 17.
- **SF6** — applied in part: cut from 4 690 to about 4 500 by `wc -w` (about 4 200 without table pipes), by condensing the guard table, the `doctor` list, the remote-execution paragraph and §1.4; the remaining length is the inventory tables.
- **NtH1** — applied: `:129-153`.
- **NtH2** — applied: npm `min-release-age`, pnpm `minimumReleaseAge` and uv `exclude-newer` are named, and `.npmrc` was searched (absent).
- **NtH3** — applied: the XDG file and the call sites `push-branch.sh:633`, `:639` are added.
- **NtH4** — applied: `4.2.12 / 4.3.0`.
