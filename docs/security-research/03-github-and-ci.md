# Security package research — GitHub and CI

**Who reads this:** the maintainer deciding what GuardScene holds for the GitHub-and-CI part, and the synthesis author. **It owns:** threats to GitHub repositories, organisations, tokens, apps and Actions workflows, agents that run in CI, what a read-only token can check, the existing tools and their licences, and how DevScene's own `doctor`, remote execution and rendered workflows compare. **It does not own:** package-registry supply chain (fork 05), agent configuration on a developer machine (fork 04), cloud credentials reached from CI (fork 07), and DevScene's full inventory and extraction verdicts (fork 01).

## How this was researched

**Date and route.** One pass on 2026-12-21, in the working copy `devscene-chore_security_research` on `chore_security_research`, cut from `dev` at `d8c1848e`, then revised after review. Every web source was retrieved on 2026-12-21. The route was: the repository files the brief names; read-only `gh api` REST and GraphQL GET calls against `firu-daniel/devscene`; GitHub's REST docs and changelog; incident reports; and the tools' repositories. Licences come from each repository's licence metadata (`gh api repos/<owner>/<repo>` → `.license.spdx_id`, which GitHub derives from the LICENSE file). No scanner, test or wrapper was run, and no token was printed. The OAuth scope header of the maintainer's `gh` login (`X-Oauth-Scopes`) was read, but the token itself was not.

**Three kinds of statement.** **Documented** means a source states it: `path:line` for this repository, a URL for the web, or "API" for a `gh api` answer read on 2026-12-21. **Inference** is this fork's own conclusion. **Unverified** means no checked source states it, the sources disagree, or only a secondary source says it. Each is marked.

**Searches that found nothing usable.**
- A Shai-Hulud 2.0 runner backdoor did not surface in a primary source, so it is left out.
- GitHub's permissions page does not list the fine-grained permission for `GET /repos/{o}/{r}/rulesets`.
- Which fields of `GET /orgs/{org}` are owner-only is not stated anywhere.
- No changelog page gives the REST path of execution protections.

**Refused calls.**
- `actions/permissions/access` → 422: it applies only to private and internal repositories.
- The fork-PR settings for private repositories → refused for a public repository.
- `GET /user/installations` → 403: it needs a GitHub App user token.

## 1. The threats that matter now

| Threat | Real incident (date, report) | Precondition | Static or config signal |
|---|---|---|---|
| **Compromised third-party action** (tag moved) | tj-actions/changed-files, 12–15 Mar 2025, CVE-2025-30066, chained from reviewdog/action-setup (CVE-2025-30154) ([CISA](https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-github-action-cve-2025-30066)). actions-cool/issues-helper, May 2026: all tags moved to an imposter commit ([The Hacker News](https://thehackernews.com/2026/05/github-actions-supply-chain-attack.html), secondary) | `uses: owner/action@v1` follows a mutable tag | an unpinned `uses:`; the `sha_pinning_required` policy is off |
| **Malicious workflow pushed with a stolen account** | GhostAction, from 2 Sep 2025: `github_actions_security.yml`, 3 325 secrets stolen from 817 repositories ([GitGuardian](https://blog.gitguardian.com/ghostaction-campaign-3-325-secrets-stolen/)). Its return from 7 Oct 2026: `security-audit.yml` pushed by more than 500 accounts ([Socket](https://www.socket.dev/blog/ghostaction-cloud-credentials), vendor; the counts disagree across sources, Unverified) | a token with `repo` + `workflow` scope; secrets any workflow can name | token scopes; secrets not bound to environments; no rule on workflow paths |
| **`pull_request_target` and script injection** | Nx "s1ngularity", Aug 2025: the PR title was echoed into bash under `pull_request_target`, and the bug survived on an outdated branch after `master` was fixed (CVE-2025-10894) ([Nx postmortem](https://nx.dev/blog/s1ngularity-postmortem)) | `${{ github.event.* }}` in `run:`; a privileged trigger | `template-injection` and `dangerous-triggers` patterns, which are fully static |
| **Cache poisoning** from a low-privilege job to a release job | Angular dev-infra ([Khan](https://adnanthekhan.com/posts/angular-compromise-through-dev-infra/)); Clinejection's second stage ([Khan](https://adnanthekhan.com/posts/clinejection)). Cacheract has automated single-run evict-and-refill since Dec 2025 | jobs of different privilege share one cache scope | a publish job that restores a cache (zizmor `cache-poisoning`) |
| **Agent in CI reading untrusted input** | Clinejection: `claude-issue-triage.yml` added Dec 2025, disclosed 9 Feb 2026, `cline@2.3.0` published with a stolen npm token on 17 Feb 2026 ([Khan, primary](https://adnanthekhan.com/posts/clinejection); "about 4 000 downloads" from the [CSA note](https://labs.cloudsecurityalliance.org/research/csa-research-note-clinejection-prompt-injection-cicd-cache-p/) only, secondary). PromptPwnd, 4 Dec 2025 ([Aikido](https://aikido.dev/blog/promptpwnd-github-actions-ai-agents), vendor research): its demonstrated exploit is a Gemini CLI proof of concept, which Google fixed; Codex is exposed only with `allow-users: "*"` plus a non-default `safety-strategy`. claude-code-action's `Read` could open `/proc/self/environ`: reported 29 Apr 2026, fixed in Claude Code 2.1.128 on 5 May 2026 ([Microsoft](https://www.microsoft.com/en-us/security/blog/2026/06/05/securing-ci-cd-in-agentic-world-claude-code-github-action-case)) | `allowed_non_write_users: "*"`; `Bash`/`Write`/`Edit` given to a triage agent; the issue title in the prompt; a shared cache; long-lived publish tokens | every one is readable in workflow YAML |
| **Bypass actors and weak defaults** | No named incident. A bypass is the step that turns a stolen admin or app token into a direct push (Inference) | a ruleset bypass list holding a role, team or app | `bypass_actors`, readable only with write access to the ruleset |

**Inference.** Nearly every precondition above shows in the YAML or in the settings. That covers mutable tags, `pull_request_target`, interpolation, agent tool grants and secret scope. Only runtime tools see what a payload does, such as exfiltration traffic and memory reads.

### What GitHub itself changed (2025–2026)

| Date | Change | Source |
|---|---|---|
| 15 Aug 2025 | The allowed-actions policy can block actions (`!owner/action`) and can require SHA pinning (`sha_pinning_required`) | [changelog](https://github.blog/changelog/2025-08-15-github-actions-policy-now-supports-blocking-and-sha-pinning-actions/) |
| 8 Dec 2025 | `pull_request_target` always runs the default branch's workflow file | [changelog](https://github.blog/changelog/2025-11-07-actions-pull_request_target-and-environment-branch-protections-changes/) |
| 26 Mar 2026 | Roadmap: `dependencies:` locking, scoped secrets, a Data Stream, and a native L7 egress firewall | [GitHub blog](https://blog.github.com/news-insights/product-news/whats-coming-to-our-github-actions-2026-security-roadmap/) (whether these shipped is Unverified) |
| 28 Jul 2026 | Actions holds runs it flags as potentially malicious until a writer approves them; the detection signals are undisclosed | [changelog](https://github.blog/changelog/2026-07-28-github-actions-holds-potentially-malicious-workflows-for-approval) (its scope is Unverified) |
| 17 Sep 2026 | **Workflow execution protections GA**: actor rules and event rules, on repository, organisation and enterprise rulesets, with an evaluate mode and a REST API | [changelog](https://blog.github.com/changelog/2026-09-17-workflow-execution-protections-in-github-actions-generally-available/) |
| 2 Dec 2026 | `pull_request_target` blocked by default in public repositories unless an event policy allows it | [changelog](https://blog.github.com/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2/) |

**Inference.** GitHub is turning lint findings into platform policy. A posture package should therefore check that the policy is on, as well as lint the YAML.

## 2. What a read-only token can check

The answers below are from the maintainer's `gh` on `firu-daniel/devscene`, a public repository on a personal account (API). The permission column is GitHub's fine-grained mapping ([permissions page](https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens)). **Administration (read) is the recurring cost.** `GITHUB_TOKEN` and a plain writer cannot read most posture settings. S4 measured a 403 from `GITHUB_TOKEN` on `actions/permissions/workflow` (`docs/github-integration-research.md:140`, its evidence).

| Check | Endpoint | Permission | This repository |
|---|---|---|---|
| Rules in force | `GET .../rules/branches/{b}` | Metadata | `dev`: deletion, non-fast-forward, PR (1 approval). `main`: the same plus `update`. `publish`: **`[]`** |
| Rulesets and **bypass actors** | `GET .../rulesets/{id}`; GraphQL `rulesets.bypassActors` | not listed. `bypass_actors` "only returned if the user … has write access to the ruleset" ([rules docs](https://docs.github.com/en/rest/repos/rules)) | `dev-protection`: `repositoryRoleName: "admin"` (database id 5), `bypassMode: PULL_REQUEST` (GraphQL). `main-protection`: none. Branch rulesets only, **no tag ruleset** |
| Classic protection | `GET .../branches/{b}/protection` | Administration | 404 on both branches |
| Default token permission; Actions may approve PRs | `GET .../actions/permissions/workflow` | Administration | `read`, `false` |
| Allowed actions; SHA pinning required | `GET .../actions/permissions` | Administration | `all`, **`false`** |
| Fork PR approval | `GET .../actions/permissions/fork-pr-contributor-approval` | Administration | `first_time_contributors` |
| Secret scanning, push protection, validity checks | `security_and_analysis` in `GET /repos/{o}/{r}` | admin view | scanning and push protection on; validity checks and non-provider patterns off |
| Dependabot alerts and security updates | `.../vulnerability-alerts`, `.../automated-security-fixes` | Administration | on, on |
| Open Dependabot alerts | `.../dependabot/alerts` | Dependabot alerts | 39 (2 high, 11 medium, 26 low; fork 05 reads them) |
| Private vulnerability reporting | `.../private-vulnerability-reporting` | Metadata | **off**. No `SECURITY.md` |
| Code scanning default setup | `.../code-scanning/default-setup` | Administration | `not-configured`; `actions` is among the offered languages |
| Immutable releases | `.../immutable-releases` | Administration | off |
| Environments | `.../environments` | Actions | none |
| Deploy keys; self-hosted runners | `.../keys`; `.../actions/runners` | Administration | none; 0 |
| Webhooks | `.../hooks` | **Webhooks** | none |
| Secrets (names only) | `.../actions/secrets` | **Secrets** | 0 |
| Org: 2FA required, base permission | `GET /orgs/{org}` | full details need an org owner (`admin:org` on a classic token) ([orgs docs](https://docs.github.com/en/rest/orgs/orgs#get-an-organization)) | not applicable (personal account) |
| Org: apps and their permissions | `GET /orgs/{org}/installations` | Organization Administration | not applicable |
| Caller's scopes | `X-Oauth-Scopes` header | — | `repo, workflow, admin:public_key, gist, read:org, write:ssh_signing_key` (classic or OAuth token only) |

**Inference, for the package's design:**
- A check run as a writer, or from CI, sees the rules in force but not the bypass lists or the Actions settings. The package needs an *unreadable (needs X)* outcome that is distinct from *missing*. DevScene's grading already makes that distinction (`cli/src/doctor/branchProtection.ts:6-8`).
- `rules/branches` drops rulesets in evaluate or disabled mode and omits bypass actors, so a full grade needs both reads.
- GraphQL `repositoryRoleName` gives the role name directly, so the package needs no map from role ids to names.

## 3. Tools

Licence, stars and last push are from the GitHub API. The accuracy figures are from the hand-labelled ground truth in [arXiv:2601.14455 v3](https://arxiv.org/html/2601.14455v3) (Fares, Gamage, Baudry; 19 Oct 2026). That ground truth is 54 workflows with 448 confirmed weaknesses, 330 of them unpinned dependencies, drawn from 2 722 workflows and 9 scanners.

| Tool | Licence | Covers | Mode | Measured accuracy (v3) | Fit |
|---|---|---|---|---|---|
| **zizmor** | MIT, 7.4k★ | 40+ audits: `template-injection`, `dangerous-triggers`, `excessive-permissions`, `cache-poisoning`, `artipacked`, `unpinned-uses`, `secrets-outside-env`, `use-trusted-publishing`. Online-only audits: `impostor-commit`, `known-vulnerable-actions`, `ref-confusion`, `stale-action-refs` ([audits](https://docs.zizmor.sh/audits/)). No AI-agent audit. Latest release v1.33.1 | offline + API | shared classes P 0.23 / R 0.59; permissions, injection and triggers R 0.71; unpinned dependencies P 1.00 / R 0.14 | **Wrap.** High recall but noisy: about three of four findings were false positives on the shared classes |
| **poutine** | Apache-2.0 | GitHub Actions, GitLab, Azure DevOps, Tekton; Rego rules; `analyze_org` with a read token; SARIF output | offline + API | shared classes P 0.57 / R 0.11 | **Wrap** as the base linter, as the study recommends |
| **actionlint** | MIT | syntax, expression types, runner compatibility | offline | P 0.44 / R 0.25; catches every runner-compatibility case | **Wrap**; DevScene already uses it |
| frizbee / pinny / scharf | Apache-2.0 / — / — | unpinned dependencies, with autofix (pinact, MIT, does the same) | offline | P 0.99–1.00, R 0.73–0.90 | Point to them as fix tools |
| **OpenSSF Scorecard** | Apache-2.0 | 20 repository checks, e.g. Branch-Protection, Dangerous-Workflow, Token-Permissions, Pinned-Dependencies, Security-Policy, Webhooks. "EnforceAdmins is set to false if any bypass actors are defined" ([checks](https://github.com/ossf/scorecard/blob/main/docs/checks.md)) | API | permissions, injection and triggers P 0.61 / R 0.60 | Map its check names. It outputs a score, not remediation |
| **sisakulint** | Apache-2.0, 54★ | Go workflow linter with **AI-action rules**: `aiactionunrestrictedtrigger`, `aiactionexcessivetools`, `aiactionpromptinjection`, `aiactionunsafesandbox`, `aiactionexecutionorder` (repository tree). The rules were first committed 23 Nov 2026; latest release v0.4.5 on 4 Dec 2026 | offline | not in the study | **Wrap or contribute** for G3 |
| **Trail of Bits agentic-actions-auditor** | CC-BY-SA-4.0 (`trailofbits/skills`) | An agent skill, not a linter. It audits claude-code-action, run-gemini-cli, codex-action and ai-inference ([page](https://trailofbits.com/skills/agentic-actions-auditor/)) | agent-run | not measured | Use as a rule source. A non-deterministic skill cannot serve as a gate, and CC-BY-SA terms apply to copied text |
| **Allstar** | Apache-2.0 | policy enforcer (branch protection, SECURITY.md, secret scanning, admins, Actions) that logs, opens issues or fixes. The hosted app is retired; it now runs "as a GitHub Action" or "as a service daemon" ([README](https://github.com/ossf/allstar)) | Action or daemon | — | Do not wrap. It is the model for a scheduled-Action mode |
| **Legitify** | Apache-2.0 | GitHub and GitLab org, repo, member, Actions and runner posture. Needs `admin:org`. "Fine-grained personal access tokens are currently not supported." ([README](https://github.com/Legit-Labs/legitify)) Last push 31 Aug 2026 | API | — | Use for check content only; its scope demand is too broad |
| **harden-runner** | Apache-2.0 | runtime egress, file and process monitoring. Free for public repositories on GitHub-hosted runners; on self-hosted runners it is "a no-op" without a subscription ([README](https://github.com/step-security/harden-runner)) | runtime, SaaS | — | Recommend, do not wrap |
| CodeQL | queries MIT; the CLI's licence limits free use (not re-read, Unverified) | SAST, including an `actions` language | GitHub-hosted | — | Check that it is on |
| octoscan | **GPL-3.0** | workflow static analysis | offline | — | Licence question before any wrap |

**The study's recommendation (v3), Documented.** It is tiered:
- **Fundamental:** actionlint and poutine on every workflow, failing CI on findings.
- **Essential:** add one unpinned-dependency scanner: frizbee for precision, pinny or scharf for recall.
- **Advanced:** add Semgrep for injection, at about 28 s per workflow.

The paper finds that "no single scanner performs uniformly well across all common weakness types", and that "current scanners primarily focus on weaknesses in the first level of reused actions". That no combination is complete either is Inference.

**Inference.**
- **Workflow linting is solved by free, permissive tools.** The package should wrap poutine and zizmor behind one findings format. It should not trust zizmor's volume without triage, given its 0.23 precision.
- **Agent-in-CI linting exists, but it is young.** sisakulint (Apache-2.0, deterministic) has had AI-action rules for about a month and has 54 stars. Trail of Bits offers the rule content as a skill. The choice for G3 is therefore *wrap sisakulint*, *contribute rules to it*, or *own a small rule set*. Owning means duplicating a permissive tool for coverage it already has. The case to own rests on two things: sisakulint's small adoption, and the need for rules that read claude-code-action's own inputs (§4).
- **The underserved layer is settings posture read with least privilege.** Scorecard grades part of it as a score. Legitify needs a classic `admin:org` token. Allstar's hosted app is retired. None of them grades together: bypass actors per rule, tag rulesets, execution protections, `sha_pinning_required`, immutable releases and private vulnerability reporting. Most of these settings postdate those tools.

## 4. How agents in CI should be configured

The governing rule is Meta's "Agents Rule of Two", which Microsoft applies to CI ([Microsoft](https://www.microsoft.com/en-us/security/blog/2026/06/05/securing-ci-cd-in-agentic-world-claude-code-github-action-case)). A job must not combine untrusted input, access to secrets, and the power to change state or communicate. Clinejection had all three. claude-code-action's model gives the concrete settings ([docs/security.md](https://github.com/anthropics/claude-code-action/blob/main/docs/security.md)):

| Setting | Safe value | Why |
|---|---|---|
| `allowed_non_write_users` | unset | `"*"` lets any user trigger the agent; it is meant for label-only workflows |
| `allowed_bots` | an explicit list | allowed bots "are not checked for repository permissions" |
| `restrict_untrusted_prs` | on (the default) | restores the Claude configuration paths from the default branch on PRs from authors without write access: `.claude/`, `.mcp.json`, `.claude.json`, `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, `.gitmodules`, `.ripgreprc`, `.husky/` |
| `allow_fork_prs` | off | a fork's `pr-N` branch can run CI with the repository's secrets |
| tools in `claude_args` | read and label tools only for triage | `Bash`, `Write` and `Edit` turn an injection into code execution |
| permission mode | `default` or `acceptEdits` | auto mode is "a review, not a boundary" |
| `show_full_output` | off | the logs are public on public repositories |
| trigger | no untrusted checkout under `pull_request_target` or `workflow_run` | those events carry the base repository's secrets |
| publishing | OIDC trusted publishing; no cache restored in the release job | Clinejection's damage came through a cache and a static npm token |

GitHub's Agentic Workflows run the agent read-only behind a firewall. Writes pass through validated "safe outputs" that a separate job applies ([GitHub blog, Mar 2026](https://github.blog/2026/03/09/under-the-hood-security-architecture-of-github-agentic-workflows/); the detail comes from snippets only, Unverified).

**Inference.** Each row is a static check on a workflow file. sisakulint's five rule names cover the trigger, tools, prompt-injection and sandbox rows. Whether they read these exact claude-code-action inputs was not checked (Unverified).

## 5. What DevScene already covers, and its gaps

The `doctor` checks:
- **`branch-protection`** (`cli/src/doctor/checks.ts:3530`) grades direct push, force push and deletion from `rules/branches` and classic protection, with *unreadable* as a state of its own. It states its own gap: "**Not graded: ruleset bypass actors and the org-level ruleset view.**" (`cli/src/doctor/branchProtection.ts:14-16`).
- **`remote-github`** (`checks.ts:3115`) reads `can_approve_pull_request_reviews`, but only to answer whether a run can open its pull request (`:3341-3360`).
- **`job-surfaces`** (`checks.ts:6801`) refuses a branch that changed the files the job runs.
- Nothing in `doctor` reads `default_workflow_permissions` (Inference from the code read).

The rendered workflows already apply the CI hardening rules:
- `permissions: {}` at workflow level (`devscene-run.yml:238`).
- `env:`-only interpolation (`devscene-run.yml:23-27`).
- SHA pins (`devscene-run.yml:186`).
- No `pull_request_target` (`devscene-control.yml:96-97`).
- Secrets passed only to the comment step (`devscene-control.yml:82-85`, `:383-384`).
- No uv cache in `run` (`devscene-run.yml:874-875`).

The agent meets the Rule of Two:
- The mention reader runs `--tools Read,Grep,Glob --restricted --strict-mcp-config` with the GitHub tokens unset (`docs/github-run-control.md:434`, `remote-run.sh:7675`).
- Only listed writers may act (`github-run-control.md:411-418`).
- `DEVSCENE_GIT_TOKEN` never reaches the agent's job (`docs/remote-execution.md` → `## 11. Security`, "The job's credential design.").

The repository's own CI:
- actionlint and zizmor 1.30.1 run over the rendered workflows against an eight-entry `RESIDUAL` (`scripts/check-rendered-workflows.mjs:50-67`).
- Online zizmor runs nightly (`.github/workflows/supply-chain.yml:80-101`).
- npm publishes through OIDC trusted publishing (`.github/workflows/release-npm.yml:1-6`).

| Gap | Evidence | Severity (Inference) |
|---|---|---|
| Bypass actors are not graded | `branchProtection.ts:14-16`. `dev-protection` lets the admin role bypass in pull-request mode (GraphQL, Documented) | medium |
| **Release tag unprotected** | `release-npm.yml:12-14` publishes on any `devscene--v*` tag and runs the file "as it stands in the TAGGED commit" (`:8-9`). There is no tag ruleset and no environment (API) | high in principle: a writer or a `repo`-scope token can tag a crafted commit that publishes through the OIDC trust. Low on a solo repository. Fix: a tag ruleset, or a trusted publisher bound to an environment with a reviewer |
| **`publish` has no remote rule** | `devscene.config.json:5-8` lists `"publish"` in `protectedBranches`; `rules/branches/publish` returns `[]` (API). `publish-main.yml` pushes to it with `contents: write` | medium: any writer or `repo`-scope token can force-push the staged publication that a human then merges onto `main` |
| `sha_pinning_required` off, `allowed_actions: all` | API | low cost to fix: every `uses:` is already pinned |
| zizmor pin is three minors behind | the pin is 1.30.1 (`check-rendered-workflows.mjs:51`), the latest is v1.33.1, so `dangerous-checkout` (v1.33.0) never runs | low |
| No private vulnerability reporting, no `SECURITY.md` | API; `harness-runs/task_plans/feat_prompt_injection_reviewer/task_18_plan.md:8` declined a threat-model document | medium for a tool that ships workflows to adopters |
| Code scanning not configured | API | low to medium |
| Validity checks off; immutable releases off; fork approval at its default | API | low |
| `default_workflow_permissions` and pinning policy not graded for adopters | not in `remote-github` | medium |
| Two default branches | GitHub's is `main` (API). `main` is the copy GitHub runs for `schedule`, `issues`, `issue_comment` and `pull_request_target`; "schedule fires only from the default branch's copy, the default branch is main" (`.github/workflows/supply-chain.yml:21-22`). `"defaultBranch": "dev"` (`devscene.config.json:4`) is the branch "work starts from and merges back into" (`docs/config.md:120`). Both are right | Inference: a workflow fix merged to `dev` is not live for those events until it is published to `main`. That is the Nx pattern of a fix on one branch and a live bug on another. A GuardScene check must read GitHub's `default_branch`, never a project's config |
| Comment differs from the live ruleset | `publish-main.yml:12-13` says `main`'s "only bypass actor is the admin role"; the API shows `bypass_actors: []` | doc only. The comment differs from the live ruleset while the bypass is temporarily removed (maintainer, 2026-12-21: to be restored when the current unattended series ends) |

## What the package would hold for this part

Each check names its source (*own* or *wrap <tool>*) and its route (*offline* or *API*). No check in this part is active. Severity follows §1.

| # | Check | Own / wrap | Route | Severity | Evidence | DevScene's use |
|---|---|---|---|---|---|---|
| G1 | Workflow lint: injection, triggers, permissions, artipacked, cache poisoning | wrap poutine (base) + zizmor (recall); triage zizmor's noise (P 0.23) | offline | high | tj-actions, Nx, GhostAction; arXiv v3 | a run gate over rendered workflows (already scripted); `doctor` over the adopter's `.github/` |
| G2 | Unpinned, known-vulnerable or impostor action refs | wrap a pinning scanner + zizmor online | offline + API | high | tj-actions, actions-cool | nightly CI, as `supply-chain.yml` does |
| G3 | **Agent-in-CI rules**: open triggers (`allowed_non_write_users`, `allowed_bots: "*"`), shell or write tools in a triage agent, event text in a prompt, `show_full_output`, `allow_fork_prs`, a cache in an agent job, the Rule of Two in one job | **wrap or contribute to sisakulint**; own only the rules it lacks; use the Trail of Bits auditor as a rule source | offline | high | Clinejection, Microsoft, PromptPwnd (vendor) | `doctor` over adopter workflows that use an agent action |
| G4 | Branch coverage with **bypass actors per rule** (GraphQL role names), evaluate-mode and org rulesets | **own**, generalising DevScene's grading | API | medium–high | `branchProtection.ts:14-16` | `branch-protection` keeps its sentence; the grade comes from the package |
| G5 | Publishing path: release-tag rulesets, environments with reviewers, no cache in publish jobs | **own** | offline + API | high | Clinejection; `release-npm.yml` | `doctor`; this repository's release |
| G6 | Actions settings: default token `read`, no PR approval, `sha_pinning_required`, `allowed_actions`, fork approval | **own** | API (Administration) | medium | changelog 2025; S4 | extends `remote-github`, which reads two of them |
| G7 | Execution protections: an event rule against `pull_request_target`, actor rules on dispatch | **own** | API | medium | GA 17 Sep 2026 | advisory |
| G8 | Security features on: secret scanning, push protection, validity checks, Dependabot, code scanning, private vulnerability reporting, `SECURITY.md`, immutable releases | **own** (map to Scorecard's names) | API + offline | low–medium | Scorecard, Allstar | `doctor` advisory |
| G9 | Secrets bound to environments | own | API (**Secrets** read; org admin for org secrets) | medium | GhostAction enumerated secret names | not needed today |
| G10 | Deploy keys with write; webhooks without a secret; self-hosted runners on public repositories; app permissions | own (+ Scorecard Webhooks) | API (Administration, **Webhooks** read; org admin for apps) | medium | `docs/remote-execution.md` → `## 11. Security` | `doctor` when a self-hosted runner label is set |
| G11 | Org: 2FA, base permission, repository creation | own (Legitify as reference) | API (org owner) | medium | Legitify | not needed |
| G12 | Caller token: warn on classic tokens with `workflow` or `admin:*` where agents run | own | API header | medium | GhostAction | DevScene's unattended preflight (with fork 04) |

**Shared requirements (Inference).**
- **Outcomes.** Every API check returns one of: *pass*, *finding*, *unreadable (needs X)* or *not applicable*. A missing `X-Oauth-Scopes` header, as on fine-grained and App tokens, is *not applicable: not a classic token*. It is never "no scopes".
- **Least-privilege profile.** One fine-grained token, all permissions read-only: Metadata, Administration, Actions, Secrets, Webhooks, Dependabot alerts and Secret scanning alerts. Organisation checks need an owner and are a separate tier.
- **Remedies.** Where GitHub has a policy that enforces a finding, the remedy names that policy.

## Open questions

1. **Token tier.** Should the package accept an admin-level token as the norm? Or should it ship a writer profile that grades only the rules in force and the YAML?
2. **Delivering binaries.** zizmor (Rust), poutine (Go) and sisakulint (Go) all need a binary. Should the package install them pinned, as `uvx zizmor@<pin>` already does, or report them *unavailable*? This touches fork 05's pinning stance.
3. **G3.** Contribute to sisakulint, or own a small set? That depends on whether it is still maintained in six months, and whether it accepts rules for claude-code-action's inputs.
4. **The release tag and `publish`.** Are a tag ruleset and a `publish` rule worth adding now, on a solo repository?
5. **Execution protections.** The REST path still needs a measured read, for example on the Gate 12 standing repository.
6. **Reporting intake.** Is private vulnerability reporting or a `SECURITY.md` separate from the threat-model document an earlier branch declined?
7. **Continuous mode.** Allstar now runs as a scheduled GitHub Action. Should GuardScene offer the same mode, since it keeps hosting open without a hosted app?
8. **The `main` bypass.** When the unattended series ends, the admin bypass is to be restored. Should G4 then grade it as a finding or as an accepted exception?

## Fork verdict

GitHub and CI is the part where GuardScene does the most for the least code. The threats are current and well reported: tj-actions, GhostAction's two waves, Nx and Clinejection. Nearly every precondition is visible in YAML or in settings that a read-only token can fetch. Workflow linting is served by free, permissive tools. The v3 ground truth shows they trade precision for recall (poutine 0.57 / 0.11, zizmor 0.23 / 0.59), so the package should wrap more than one and triage what they report. Agent-in-CI linting is no longer unowned, though it is young: sisakulint (Apache-2.0) added AI-action rules in November 2026, and Trail of Bits publishes an auditor skill. G3 is therefore a choice between wrapping, contributing and owning a small remainder. Settings posture is the clear gap a small project can own: bypass actors, tag and branch rule coverage, the 2025–2026 Actions policies, and security features, all read with a least-privilege token. DevScene's own workflows already follow the hardening rules and the Rule of Two. Its gaps are in what `doctor` grades for adopters, and in this repository's own release tag and `publish` branch. Confidence is high on the threats, licences and measured settings, and moderate on GitHub's newest features and on sisakulint's depth.

## Review response

- **MF1** applied: v3 is cited, with the 54-workflow ground truth, the per-tool precision and recall, and the tiered recommendation (§3); G1 and the verdict use zizmor's 0.23 precision.
- **MF2** applied: sisakulint (Apache-2.0, rules first committed 23 Nov 2026, v0.4.5) and the Trail of Bits auditor (CC-BY-SA-4.0) are added to §3. §3, §4, G3 and the verdict are reframed as wrap, contribute or own.
- **MF3** applied: webhooks are split out under Webhooks (read) and secrets under Secrets (read). Both are in the profile; G9 and G10 name them.
- **SF1** applied: the 23 000 figure is dropped.
- **SF2** applied: GraphQL `repositoryRoleName: "admin"` is Documented, the open question is dropped, and §2 notes that the package needs no id map.
- **SF3** applied: the default-branch row is rewritten. Both values are right; the consequence and the GuardScene rule are stated.
- **SF4** applied: the `publish` gap row is added.
- **SF5** applied in part: trimmed from 4 975 to about 4 270 words before this section (4 620 with it). The new evidence MF1, MF2 and SF3–SF4 asked for took back part of the cut.
- **SF6** applied: Allstar runs as a GitHub Action or a service daemon; open question 7 uses this.
- **SF7** applied: PromptPwnd is dated, labelled vendor research and narrowed. The Clinejection download count is marked secondary.
- **SF8** applied: G5 keys on publish steps and tag triggers, not on `id-token: write` alone.
- **SF9** applied: a *not applicable: not a classic token* outcome is added.
- **NtH1** applied: Legitify is quoted exactly.
- **NtH2** applied: the range is `:383-384`.
- **NtH3** applied: the row now says the comment differs from the live ruleset, with the maintainer's statement that the bypass is temporarily removed; open question 8 is added.
- **NtH4** applied: the restored paths are listed.
- **NtH5** applied: the rule is attributed to Meta, as applied by Microsoft.
- **NtH6** applied: the zizmor pin gap is a §5 row.
- **Re-review:** SF10 applied: both sentences from the paper are now quoted as written, and the claim that no combination is complete is marked Inference. NtH7 needed no change.
