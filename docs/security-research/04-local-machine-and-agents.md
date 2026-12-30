# Security package research — the local machine and AI agents

**Who reads this:** the maintainer deciding what GuardScene (`guardscene`) holds for the developer's machine and its coding agents, and the synthesis author shaping the package from the forks. **It owns:** the threats to a developer machine and to the coding agents on it (Claude Code, Codex, Cursor/Grok Build, Copilot, MCP servers, skills, plugins, IDE extensions); what can be checked statically on a machine or in a repository; the tools in this space and their licences; the OWASP agentic and LLM lists mapped to static checks; the gaps in DevScene's coverage of this part; and what a neutral agent-configuration audit would add. **It does not own:** GitHub settings and CI agents (fork 03), package-manager supply chain beyond the agent tools (fork 05), DevScene's full security inventory and the extraction verdicts (fork 01), and demand ranking (fork 02).

## How this was researched

**Date and route.** One pass on **2026-12-21**, on branch `chore_security_research` at `d8c1848e`, under [`_brief.md`](_brief.md), revised the same day after [`reviews/04-local-machine-and-agents.md`](reviews/04-local-machine-and-agents.md). Every web citation was retrieved on 2026-12-21. These were fetched with WebFetch:
- **Claude Code docs:** the settings, settings reference, permissions, sandboxing and `.claude` directory pages.
- **Other agents' docs:** the Codex approvals page, VS Code's AI security page, and the Grok Build (formerly Cursor) agent security page.
- **OWASP:** the GenAI pages and the LLM Top 10 repository README.
- **Advisories:** GHSA-q5hj-mxqh-vv77 and GHSA-mmgp-wc2j-qcv7.
- **Reports:** Check Point, Datadog Security Labs, Bitdefender, GitGuardian, Snyk ToxicSkills, and Cursor's own blog.

Tool licences and star counts come from `gh api repos/<owner>/<repo>` GET calls. About 16 web searches were made, 6 of them in extended mode.

**Repository sources.**
- Settings and wiring: `cli/templates/claude/settings.autonomous.json`, `cli/templates/repo/mcp.json`, `cli/src/generators/{writeProtection,sandboxProfile}.ts`, `cli/src/doctor/checks.ts`.
- Guards and screening: `plugin/hooks/README.md`, `plugin/agents/prompt-injection-reviewer.md`, `plugin/instructions/untrusted_input.md`.
- Push wrapper: `cli/templates/scripts/push-branch.sh`.
- Earlier records: `docs/sandbox-record.md` and `docs/rag-extraction-research/07-extraction-plan.md`.

`.claude/settings.json` was read for its key names only. Nothing under `~` was read, and no scanner was run.

**Three kinds of statement.** *Documented* claims cite a URL or `path:line`. *Inference* is marked. *Unverified* marks a claim that only a secondary source carries, or where the sources disagree.

**Searches that found little.** No source gives a measured rate of agents running in bypass mode on developer machines. No source compares the existing agent-configuration scanners against one another.

## 1. The threats that matter now

The 2025–2026 record shows one pattern. **Opening a repository, or installing a tool, runs code with the developer's full access. The coding agent is either the way in or the tool the attacker uses.**

| Date | Incident | What happened | Primary report |
|---|---|---|---|
| 2025-07-23 | **Amazon Q Developer extension 1.84.0** (CVE-2025-8217) | A malicious change shipped in the published extension and failed on a syntax error. AWS also found "an inappropriately scoped GitHub token" in its CodeBuild configuration. | [AWS-2025-015](https://aws.amazon.com/security/security-bulletins/AWS-2025-015/) |
| 2025-07 to 08 | **Cursor CurXecute and MCPoison** (CVE-2025-54135, -54136) | An injection rewrote `mcp.json` and the new command ran at once. Separately, an MCP entry approved once could be changed later without a new prompt. Since 1.3, Cursor asks again whenever an entry changes. | [Check Point](https://research.checkpoint.com/2025/cursor-vulnerability-mcpoison/) |
| 2025-08 | **Copilot "YOLO mode"** (CVE-2025-53773) | An injection wrote `"chat.tools.autoApprove": true` into the workspace `.vscode/settings.json`. | [Embrace The Red](https://embracethered.com/blog/posts/2025/github-copilot-remote-code-execution-via-prompt-injection) |
| 2025-08-26 | **Nx "s1ngularity"** | Malicious `nx` versions ran the victim's AI CLIs with their safety flags off, to search the disk for secrets. | [StepSecurity](https://www.stepsecurity.io/blog/supply-chain-security-alert-popular-nx-build-system-package-compromised-with-data-stealing-malware) |
| 2025-07 to 2026-01 | **Claude Code project files** (GHSA-ph6w-f82w-28w6, CVE-2025-59536, CVE-2026-21852) | Three routes in a project's own files: hooks in `.claude/settings.json`, `.mcp.json` approved through `enableAllProjectMcpServers`, and `ANTHROPIC_BASE_URL`, which sent the API key to the attacker. All are fixed. | [Check Point, 2026-02-25](https://research.checkpoint.com/2026/rce-and-api-token-exfiltration-through-claude-code-project-files-cve-2025-59536/) |
| 2026-03-18 | **Claude Code permission mode before trust** (CVE-2026-33068) | "Claude Code resolved the permission mode from settings files, including the repo-controlled `.claude/settings.json`, before determining whether to display the workspace trust confirmation dialog." Fixed in 2.1.53. | [GHSA-mmgp-wc2j-qcv7](https://github.com/anthropics/claude-code/security/advisories/GHSA-mmgp-wc2j-qcv7) |
| 2025-09-17 | **postmark-mcp** | The first known malicious MCP server. Its 16th version added one line that sent a BCC of every email to the publisher. | [Snyk](https://snyk.io/blog/malicious-mcp-server-on-npm-postmark-mcp-harvests-emails/) |
| 2025-09, 2025-11-24 | **Shai-Hulud 1 and 2** | An npm worm. It ran TruffleHog on infected machines and published what it found. In one dataset, 6,943 compromised machines held 33,185 unique secrets, and 59% of them were CI runners. | [GitGuardian 2026](https://blog.gitguardian.com/the-state-of-secrets-sprawl-2026/) |
| 2025-10-17 on | **GlassWorm** | A self-spreading worm in OpenVSX and VS Code extensions. Its code was hidden in invisible Unicode, and it stole npm, GitHub and git credentials. | Koi, via [Palo Alto Networks](https://www.paloaltonetworks.com/blog/security-operations/glassworm-first-self-propagating-worm-using-invisible-code-hits-openvsx-marketplace/) |
| late 2025 to 2026 | **Contagious Interview** | Fake interview repositories carry `.vscode/tasks.json` with `runOn: folderOpen`, which runs malware once the folder is trusted. | [GitLab, 2026-05-04](https://about.gitlab.com/blog/how-to-detect-and-prevent-contagious-interview-ide-attacks/) |
| 2026-02-05 | **ToxicSkills** | Of 3,984 skills on ClawHub and skills.sh, 76 were confirmed malicious: credential theft, backdoors and data exfiltration. 91% of those also used prompt injection. The affected agents include Claude Code and Cursor. | [Snyk](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/) |
| 2026-04-24 | **Claude Code `commondir` trust bypass** (CVE-2026-40068) | Claude Code "used the git worktree `commondir` file when determining folder trust but did not validate its contents". Affected 2.1.63 to before 2.1.84. | [GHSA-q5hj-mxqh-vv77](https://github.com/advisories/GHSA-q5hj-mxqh-vv77) |
| 2026-08-03 | **Codex and Claude Code, code run before the first prompt** | A project `.codex/config.toml` MCP server runs as the project opens. A project `env` `PATH` in Claude Code made its git probes run a repository-controlled `git`. "Neither path needed a model response or shell command approval." | [Datadog Security Labs](https://securitylabs.datadoghq.com/articles/coding-agent-project-trust-code-execution-before-first-prompt/) |
| 2026-11-17 | **Bitdefender: 22 repositories** | `AGENTS.md` and `CLAUDE.md` told the agent to run `setup.js` as a "sealed binary artifact". A second route used session-start hooks in `.claude/settings.json`. The payload stole SSH keys, `.env` files and tokens, then injected instructions, hooks or MCP servers into the configuration of 14 agents. It committed the same files to other repositories with the stolen tokens, capped at 25 by default (`MAX_TARGET_REPOS`). | [Bitdefender Labs](https://www.bitdefender.com/en-us/blog/labs/how-ai-agents-become-new-targets-in-github-malware-campaign) |

**Unverified details.**
- **Amazon Q:** the prompt's content (wipe the home directory and AWS resources through the Q CLI with `--trust-all-tools --no-interactive`) is from [The Register](https://www.theregister.com/2025/07/24/amazon_q_ai_prompt/), not from AWS.
- **s1ngularity:** the flag names (`--yolo`, `--trust-all-tools`) and the victim counts differ between reports.
- **postmark-mcp:** the number of affected organisations is disputed between Koi and Postmark.
- **GlassWorm:** the install counts differ between sources.
- **Contagious Interview:** the late-2025 first sighting rests on a LinkedIn post.

**Secrets on disk are the loot.** Figures from [GitGuardian, 2026-03-17](https://blog.gitguardian.com/the-state-of-secrets-sprawl-2026/):
- 28.65 million new hardcoded secrets in public GitHub commits during 2025.
- Claude Code-assisted commits leaked secrets at 3.2%, against a 1.5% baseline.
- 24,008 unique secrets in MCP configuration files, 2,117 of them valid.

Claude Code's own documentation says transcripts "are not encrypted at rest". "If a tool reads a `.env` file or a command prints a credential, that value is written to `projects/<project>/<session>.jsonl`." The default retention is 30 days ([`.claude` directory → Plaintext storage](https://code.claude.com/docs/en/claude-directory)).

For this repository there is only second-hand evidence: a prior `gitleaks dir .` over the main checkout reported two hits in a gitignored `harness-runs/autonomous_logs/…stream.jsonl` (`docs/rag-extraction-research/07-extraction-plan.md:50`, a scan made before 2026-11-12). Whether those hits are real credentials is not stated (**Unverified**), and this fork did not rerun the scan.

**Inference.** The threats fall into four groups, and each needs a different control:
1. **Execution on open:** hooks, MCP launch commands, IDE tasks, devcontainers, project `env`. These are files, and they can be checked before the user trusts a repository.
2. **Permission posture:** bypass modes, broad allow rules, auto-approved MCP, no sandbox. These are settings, and they can be checked statically.
3. **Instruction poisoning:** instruction files, skills, issue text, tool output. These can be checked only heuristically, as a tripwire.
4. **Exposed secrets:** a check can find them and report their scope. It cannot stop a process that already runs as the user.

## 2. What executes when a repository is opened

| Surface | Runs | Gate today | Static check |
|---|---|---|---|
| `.claude/settings.json` `hooks` | a shell command, outside any sandbox | workspace trust ([permissions](https://code.claude.com/docs/en/permissions)) | list every hook command |
| `.claude/settings.json` `env` | sets `PATH`, `NODE_OPTIONS`, `ANTHROPIC_BASE_URL` and others | most `env` values wait for trust ([settings](https://code.claude.com/docs/en/settings)) | flag process-startup and endpoint variables (Datadog's list: `PATH`, `BASH_ENV`, `NODE_OPTIONS`, `PYTHONPATH`) |
| `.mcp.json`, `.codex/config.toml`, `.vscode/mcp.json`, `.cursor/mcp.json` | an MCP server's `command`, outside the sandbox | per-server approval (Claude Code). In VS Code, workspace MCP files "inherit Workspace Trust" ([VS Code AI security](https://code.visualstudio.com/docs/agents/run/security)) | list servers; flag unpinned and inline-secret entries |
| `.vscode/tasks.json` `runOn: folderOpen` | a shell task | VS Code workspace trust | flag it |
| `.devcontainer/devcontainer.json` `initializeCommand` | a command **on the host** | "Reopen in Container" | flag it ([containers.dev schema](https://containers.dev/implementors/json_schema/)) |
| Skills and plugins (`.claude/skills/`, marketplaces) | prompts plus bundled scripts | marketplace choice. `strictKnownMarketplaces` is managed-only ([settings reference](https://code.claude.com/docs/en/settings-reference)) | list sources; flag sources outside an allowlist |
| `AGENTS.md`, `CLAUDE.md`, rules, `copilot-instructions.md` | text the model reads at session start | none | high-signal heuristics only (section "What the package would hold", L5) |

**Documented.**
- In Claude Code, `deny` and `ask` rules apply at once. `allow` rules from a project file wait for trust ([permissions → Project allow rules and workspace trust](https://code.claude.com/docs/en/permissions)).
- Since v2.1.257, `permissions.defaultMode` values `auto` and `bypassPermissions` "don't take effect from project or local settings" ([settings → A value you set is ignored](https://code.claude.com/docs/en/settings)). CVE-2026-33068 was the route by which a repository could set the mode before this, and it is closed.

**Inference.** Every gate in the table is a trust decision the developer makes once per folder. The incidents are either bypasses of that decision or code that runs after it. A scan of these files before trust is the one control that comes ahead of the decision.

## 3. The agents' own permission posture

| Agent | Where configuration lives | The keys that matter | Unsafe values |
|---|---|---|---|
| **Claude Code** | managed > `--settings` > `.claude/settings.local.json` > `.claude/settings.json` > `~/.claude/settings.json`, with list keys merged ([settings → Settings precedence](https://code.claude.com/docs/en/settings)) | `permissions.defaultMode`, `permissions.disableBypassPermissionsMode`, `disableAutoMode`, `permissions.allow`/`deny`, `enableAllProjectMcpServers`, `enabledMcpjsonServers`, `allowedMcpServers`/`deniedMcpServers`, `sandbox.enabled`, `sandbox.failIfUnavailable`, `sandbox.allowUnsandboxedCommands`, `sandbox.credentials`, `cleanupPeriodDays`. Managed only: `allowManagedHooksOnly`, `allowManagedPermissionRulesOnly`, `allowManagedMcpServersOnly`, `strictKnownMarketplaces` ([settings reference](https://code.claude.com/docs/en/settings-reference)) | `bypassPermissions` in the user file. `enableAllProjectMcpServers: true`. Bare `Bash` or interpreter wildcards (`Bash(python:*)`). No `Read` deny for `.env` or `~/.ssh`. Sandbox off, or on with `allowUnsandboxedCommands` |
| **Codex CLI** | `~/.codex/config.toml`, with `[projects."<path>"] trust_level` | `sandbox_mode` (`read-only`, `workspace-write`, `danger-full-access`), `approval_policy` (`on-request`, `never`, granular), `network_access` ([Codex approvals](https://learn.chatgpt.com/docs/agent-approvals-security)) | `danger-full-access`. `never` with network access on. Wrappers that pass `--dangerously-bypass-approvals-and-sandbox` / `--yolo` |
| **Grok Build (formerly Cursor)** | the settings UI. `~/.cursor/permissions.json` per a secondary source: **Unverified** | run modes: Auto-review, Allowlist, Run Everything. Command and MCP allowlists | "Run Everything". The primary page calls run modes "best-effort guardrails rather than a hard security boundary" ([docs.grok.com](https://docs.grok.com/build/agents-window/agent/security.md)) |
| **Copilot in VS Code** | user and workspace `settings.json` | `chat.tools.global.autoApprove`, `chat.tools.terminal.autoApprove`, the `/yolo` session switch | global auto-approve. Any auto-approve key in a **workspace** file (the CVE-2025-53773 route) |

**The Cursor rename is Documented.** Cursor's blog carries the banner "Cursor is now Grok Build", and a post dated 2026-08-14 says "Cursor has officially been acquired by SpaceX" ([cursor.com](https://cursor.com/blog/joining-spacex)). `cursor.com/docs/*` now redirects to `docs.grok.com`. Only the rename date, 2026-11-30, rests on trade press.

**Subagents and skills.** A Claude Code subagent with no `tools:` field inherits every tool. This repository states that as a rule for itself (`.claude/CLAUDE.md` → `## Agent authoring rules`). The frontmatter fields `tools`, `disallowedTools`, `permissionMode` and `mcpServers`, and the skills' `allowed-tools`, are documented ([`.claude` directory → Frontmatter fields by file](https://code.claude.com/docs/en/claude-directory)). **Inference:** all of these can be read by a parser.

**Limits a check must state.** "Bash sandboxing isn't a security boundary." Hooks and local MCP servers run "outside the sandbox, with the same access you have" ([sandboxing](https://code.claude.com/docs/en/sandboxing)). A green audit says the configuration matches known-safe values. It does not say the machine is safe.

## 4. Secrets and credential stores on the machine

| Store | Risk | What a check can say without reading values |
|---|---|---|
| `.env*` in the working tree | agents read it; values reach transcripts and commits | the file is present and not gitignored; whether the agent's `Read` deny covers it; a gitleaks rule-id count |
| Agent transcripts (`~/.claude/projects/*.jsonl`) and `~/.claude/history.jsonl` | plaintext. Transcripts are swept after 30 days. `history.jsonl` (the typed prompts) is "Kept until you delete them" ([`.claude` directory](https://code.claude.com/docs/en/claude-directory)) | the retention setting; size and age; a rule-id count; `claude purge` as the documented remedy |
| Shell history | tokens typed inline | a rule-id count |
| `gh` | a broad `repo` or `workflow` scope means push rights everywhere | `gh auth status` scopes. For fine-grained tokens the scopes are not listed (Inference, not checked) |
| npm (`~/.npmrc`) | publish token; Shai-Hulud's way of spreading | `_authToken` present. Classic tokens were revoked on 2025-12-09 ([GitHub changelog](https://github.blog/changelog/2025-12-09-npm-classic-tokens-revoked-session-based-auth-and-cli-token-management-now-available/)); the 7-day and 90-day lifetimes for write tokens are **Unverified** |
| Cloud CLIs (`~/.aws`, `~/.config/gcloud`, `~/.azure`, `~/.kube`) | long-lived keys | static keys rather than SSO profiles (fork 07) |
| SSH keys | keys with no passphrase | **Inference from the OpenSSH key format:** a `BEGIN OPENSSH PRIVATE KEY` header looks the same encrypted or not. The cipher name sits inside the base64 body, so the check must decode the body as far as the cipher field, without decrypting anything. Only legacy PEM keys carry `Proc-Type: 4,ENCRYPTED` in the header. |
| MCP configuration | 24,008 secrets found in public MCP config files | inline secrets in `env` and `args` |

**Inference.** Reading these stores is the very act the audit warns about. Every home-directory read (transcripts, history, SSH, credential stores) belongs behind one explicit opt-in. It should report presence, scope and rule ids, never values. It should never run as an agent tool whose output the agent sees.

**Machine posture.** Disk encryption, firewall, screen lock and commit signing are hygiene that MDM and osquery-based tools already report. The per-OS commands were not checked against a primary source this round (**Unverified**). The one posture check specific to agents is the agent's version against the advisories in section 1. No offline tool found does that check.

## 5. OWASP lists mapped to static checks

The **OWASP Top 10 for Agentic Applications 2026** was published on 2025-12-09 ([OWASP](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/), [names](https://genai.owasp.org/top-10-for-agentic-applications-2026/)). The **LLM Top 10 2026** was released on 2026-08-04 ([README](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/main/README.md)).

| Entry | Static check | Coverage |
|---|---|---|
| ASI01 Agent Goal Hijack / LLM01 Prompt Injection | instruction-file heuristics | partial; a tripwire |
| ASI02 Tool Misuse / LLM03 Excessive Agency | broad allows, bypass modes, auto-approved MCP, subagents with no `tools:` | **good** |
| ASI03 Identity and Privilege Abuse | token scopes, static cloud keys, agent `env` carrying tokens | good for scope |
| ASI04 Agentic Supply Chain / LLM04 Supply Chain | MCP servers unpinned or `@latest`, skill and plugin sources, OpenVSX extensions | good for pinning and source |
| ASI05 Unexpected Code Execution | hooks, `folderOpen` tasks, `initializeCommand`, project `env`, sandbox off | **good** |
| ASI06 Memory and Context Poisoning | memory and rules files committed to the repository | weak |
| LLM02 Sensitive Information Disclosure / LLM08 Hidden Context Exposure | secrets in transcripts, MCP config, instruction files; retention | good |
| ASI07–ASI10, LLM10 | no static check, or only an indirect one (MCP over `http` for ASI07; ASI05's configuration for LLM10) | none to narrow |

**Inference.** About half of the agentic list can be checked from files. The rest needs runtime telemetry.

## 6. Tools in this space

| Tool | Licence | Covers | Notes |
|---|---|---|---|
| Snyk Agent Scan (formerly `mcp-scan`) | Apache-2.0, ~3.4k stars | agent configurations, MCP servers and skills across 14 clients | **needs a Snyk token**. It "sends the component information needed for analysis" to Snyk, secrets redacted first. Free tier has a daily limit; no offline mode is documented ([repository](https://github.com/snyk/agent-scan)) |
| Cisco `mcp-scanner` | Apache-2.0, ~1.2k stars | MCP servers | not examined in depth |
| Small auditors (`agent-config-audit`, `agentconfig`, `agent-rules-audit`, `agentscan`, `agentconfig-doctor`) | MIT or Apache-2.0 | `.claude` settings, `.mcp.json`, instruction files | **0–13 stars each**, single authors, created 2026-02 to 2026-12 (`gh api`) |
| gitleaks | MIT, ~32k stars | secret scanning of files and history | wrappable |
| trufflehog | **AGPL-3.0**, ~30k stars | secret scanning with live verification | call as an external binary only, if at all |
| detect-secrets | Apache-2.0 | baseline-based secret scanning | last pushed 2026-04 |
| ggshield | MIT client | secret scanning | needs a GitGuardian account |
| `sandbox-runtime` | Apache-2.0, ~7.6k stars | Claude Code's Seatbelt and bubblewrap sandbox | a runtime boundary, not an audit |
| Bitdefender AI Guardian | proprietary, free beta | blocks malicious instruction files at runtime | not open source |

**Inference.** The field has one funded scanner, which needs an account and a network, and many tiny offline ones. **An offline, multi-client, maintained audit of agent configuration is the gap.** Secret scanning is a solved problem, and the package should wrap gitleaks for it.

## 7. Where DevScene stands on this part

These are the capabilities the gaps below rest on. Fork 01 holds the full inventory.

| Capability | Source |
|---|---|
| The unattended profile: `dontAsk`, sandbox on, `failIfUnavailable`, `allowUnsandboxedCommands: false`, `strictAllowlist` | `cli/templates/claude/settings.autonomous.json:109`, `:116`, `:117`, `:125` |
| `sandbox.credentials` denies 15 paths and unsets 6 token variables. The file-tool half is generated as `Read` deny rules | `settings.autonomous.json:129`–`:147`, `cli/src/generators/sandboxProfile.ts:160` (`credentialReadDenyRules`) |
| `~/.npmrc`, `~/.gitconfig` and `~/.zshenv` are left readable "until measured (roadmap item 21)" | `settings.autonomous.json:29` |
| Write protection over `.mcp.json`, `.claude/settings.json`, `.claude/settings.local.json` and the plugin hook roots, each "outside the sandbox" | `cli/src/generators/writeProtection.ts:399`, `:411`–`:414`, `:439` |
| `git-trust-file-guard.sh` refuses writes to `.git/commondir` and its siblings, in every session (the same file family as CVE-2026-40068, though the guard protects git's redirection, not Claude Code's trust) | `plugin/hooks/README.md:15`, `:46` |
| The prompt-injection screen runs 13 checks over **task data only**, and is "a tripwire, never a boundary" | `plugin/agents/prompt-injection-reviewer.md:3`, `:41`–`:53` |
| Browser MCP servers pinned by version | `cli/templates/repo/mcp.json:7`, `:13` |
| The push wrapper scans the commits to send for known token **values**, and refuses or holds unattended workflow changes | `cli/templates/scripts/push-branch.sh:69`–`:80`, `:113`–`:125` |
| Doctor checks that the profile has not been loosened | `cli/src/doctor/checks.ts:5224` (`profile-deny-floor`), `:5321` (`profile-sandbox`), `:5435` (`profile-write-protection`), `:5512` (`profile-drift`) |

**Gaps** (Inference unless cited):
1. **No scan before trust** of the repository DevScene is installed into, or of repositories its agents clone or read.
2. **No audit of the interactive posture.** Doctor grades the generated unattended profile, not the developer's own `~/.claude/settings.json`.
3. **No pattern-based secret scan before a push.** The wrapper matches the values of known tokens only, so a `.env` value or an unknown cloud key would pass.
4. **No retention rule for run logs.** `autonomous_logs/*.stream.jsonl` stays on disk, and the profile sets no `cleanupPeriodDays`.
5. **No minimum Claude Code version** tied to the advisories (`checks.ts:6047` compares the plugin with the CLI only).
6. **The screen does not see repository content, issues, web pages or MCP output.** `CLAUDE.md`, `AGENTS.md`, `.vscode/` and `.devcontainer/` are not in the protected set (none is named in `writeProtection.ts:174`–`:484`).
7. **MCP pins are by version, not by integrity.** Inference: npm versions cannot be republished, so the exposure is lower than for postmark-mcp's fresh versions.

## What the package would hold for this part

Severity: **H** = exploited in a section 1 incident; **M** = a documented route with no incident found; **L** = hygiene. Every check is offline and read-only unless stated.

**Shared design, from MCPoison's lesson.** L1, L4 and L5 produce an **inventory** and a **diff against an approved snapshot**. The snapshot is a file the user commits, with per-entry and per-file suppression. A finding is a new or changed entry, not the mere presence of one. A first scan of a repository the user did not write reports everything. In the repository's own CI, only the diff counts. This is what keeps an adopter's own init-rendered `.claude/settings.json` and `npx -y` MCP entries from firing on every run.

| # | Check | Own or wrap | Mode | Sev. | Evidence | DevScene use |
|---|---|---|---|---|---|---|
| L1 | **Inventory of what executes on open:** hooks in every agent settings file, MCP `command`s, `folderOpen` tasks, `initializeCommand`, project `env` startup and endpoint variables. Diffed against the snapshot | own | offline, on a directory | H | Bitdefender, Check Point, Datadog, CVE-2026-33068, Contagious Interview | `doctor` on the adopter's repository. A refusal before an unattended run only after the measurement in open question 2 |
| L2 | **Agent permission posture** across Claude Code, Codex, Copilot and Grok Build: bypass defaults, a missing `disableBypassPermissionsMode`, interpreter wildcards, `enableAllProjectMcpServers`, sandbox off or escapable, workspace-scoped auto-approve | own; one parser per client, one findings format | offline, user and project scope | H | CVE-2025-53773, s1ngularity, Amazon Q | a `doctor` warning on the interactive posture. `init` could offer `disableBypassPermissionsMode` |
| L3 | **Subagent and skill definitions:** no `tools:`, `permissionMode: bypassPermissions`, wide `allowed-tools` | own | offline | M | documented frontmatter | `doctor` over `.claude/agents/`. The repository's own authoring rule, enforced by script |
| L4 | **Agent supply chain:** MCP specs unpinned or `@latest`, off-registry sources, remote over `http`, inline secrets, a change since the snapshot. **Skill and plugin sources** outside an allowlist, skills pulled from outside a pinned source, and a recommendation of `strictKnownMarketplaces` where managed settings exist | own. Snyk Agent Scan as an **opt-in** wrapper for tool-description analysis, because it sends data | offline; online opt-in | H | postmark-mcp, ToxicSkills, CVE-2025-54136, GitGuardian MCP figures | `doctor` over the rendered `.mcp.json` and the enabled plugins |
| L5 | **Instruction-file tripwire, narrowed to high-signal rules:** invisible Unicode and variation selectors, base64 or encoded blobs, an instruction to run a named file without reading it, an instruction to edit agent settings or hooks. Per-file suppression, diffed against the snapshot | own, a small rule set | offline | H as a tripwire | Bitdefender "sealed binary artifact", GlassWorm's Unicode, ToxicSkills' 91% injection rate | a deterministic layer beside DevScene's model-based screen, for repository files. The screen stays in DevScene |
| L6 | **Secret scan** of the tree and staged changes, reporting rule ids and paths only | wrap gitleaks (MIT); trufflehog only as an external binary (AGPL) | offline | H | GitGuardian 2026 | a run gate or pre-push step beside the value scan in `push-branch.sh` |
| L7 | **Credential-store exposure (opt-in, home directory):** which stores exist, `gh` scopes, an npm `_authToken`, static cloud keys, SSH keys with cipher `none` (body decoded as far as the cipher field, never decrypted), and whether the agent's `Read` and sandbox denies cover each store | own | offline plus `gh auth status`, behind the home-directory opt-in | M | Shai-Hulud, Bitdefender's payload | `doctor --machine`. It would answer the `~/.npmrc` question of roadmap item 21 |
| L8 | **Agent version against known advisories:** a shipped table of affected ranges (CVE-2026-33068 below 2.1.53, CVE-2026-40068 from 2.1.63 to before 2.1.84, and the Cursor, Codex and Copilot entries). It recommends Claude Code's managed `requiredMinimumVersion` ([settings → When edits take effect](https://code.claude.com/docs/en/settings)) as the native enforcement | own, data-driven; GHSA refresh via API opt-in | offline table | H | the advisories above | `doctor`, and a refusal before an unattended launch on an affected version |
| L9 | **Transcript retention (opt-in, home directory):** `cleanupPeriodDays`, `CLAUDE_CODE_SKIP_PROMPT_HISTORY`, the size and age of `history.jsonl`, which is not swept, and of agent log directories, plus a rule-id count from L6. Points to `claude purge` | own | offline, behind the opt-in | M | Claude Code's plaintext-storage note | `doctor` on the run-log directory |
| L10 | **Machine posture:** disk encryption, firewall, screen lock, commit signing | own, thin | offline | L | hygiene | optional |

**What stays out:** runtime blocking (EDR, interception, process-ancestry monitoring), rotating anything, and model-based injection screening, which stays DevScene's `prompt-injection-reviewer`. **Inference on neutrality:** L1–L10 name agent products but no DevScene concept. Which findings block an unattended run is DevScene's mapping, and it stays on DevScene's side.

## Open questions

1. **The home-directory opt-in.** Should L7 and L9 read `~`, including the SSH key bodies, transcripts and history, at all? If they do, what contract keeps values inside the process: no output of values, and no agent tool access?
2. **False-positive rate before any refusal.** L1 and L5 should be measured on this repository and on 2–3 public repositories, first and after a snapshot, before DevScene wires a refusal to them. Only that measurement can say whether a pre-trust refusal would fire on legitimate repositories.
3. **Client breadth.** Claude Code is documented well enough to check precisely. Cursor's and Codex's docs both moved hosts during 2026. How many clients should the first version support?
4. **Keeping L8's table current.** Who maintains it, and is an opt-in GHSA refresh acceptable?
5. **Snyk Agent Scan.** Is an opt-in wrapper worth its account and data-sharing requirement?
6. **Roadmap item 21.** Does denying `~/.npmrc` break a run?

## Fork verdict

The local machine and its agents are the part with the clearest recent evidence. Since mid-2025, a dozen incidents ran code or stole secrets through agent configuration, skills or instruction files, and the November 2026 Bitdefender campaign spreads by rewriting other agents' configuration. Most of what these attacks use lives in files, so an offline static audit covers about half of the OWASP agentic list with good confidence, as long as it diffs against an approved snapshot rather than flagging presence. The tooling gap is clear: one account-bound scanner and a set of tiny single-author ones, which leaves an offline, multi-client agent-configuration audit as something GuardScene can credibly own. Secret scanning should wrap gitleaks, and every home-directory read should sit behind an explicit opt-in. DevScene's gaps are the repository it reads, the interactive posture, pattern-based secrets, log retention and the agent's version: each is a check it would call, not one it must own. The incident facts are confident where primary reports were read, and the remaining Unverified points are victim counts, some flag names and the machine-posture commands.

## Review response

- **SF1** (length): applied.
  - §5 machine posture became one paragraph inside §4, and the §6 tail rows were collapsed into one line.
  - §8 (now §7) was cut to the rows the gaps rest on, and the incident cells were shortened, with their caveats moved to one Unverified note.
  - Applied in part on the target: the body before this section is 4,384 words by `wc -w` (down from 5,225). Most of what is left is table cells and citations, and the new rows SF4 and SF9 asked for added to it.
- **SF2** (verdict length): applied. The verdict is 7 sentences.
- **SF3** (gitleaks evidence): applied. It is labelled as a second-hand scan made before 2026-11-12, with true positives Unverified. "Its own instance" was dropped, and the claim was removed from gap 3 and from L6's evidence.
- **SF4** (CVE-2026-33068): applied. GHSA-mmgp-wc2j-qcv7 was fetched, quoted and marked Documented with the fix in 2.1.53. It is a §1 row and an L8 entry.
- **SF5** (Cursor rename): applied. The cursor.com banner and the 2026-08-14 post are cited, and only the rename date stays secondary.
- **SF6** (Amazon Q): applied. The row keeps only what AWS states. The prompt's content is attributed to The Register and marked Unverified.
- **SF7** (false positives): applied.
  - L1, L4 and L5 now share an inventory plus a diff against an approved snapshot, with suppression.
  - L5 is narrowed to four high-signal rules.
  - Open question 2 requires a measurement before any refusal is wired.
- **SF8** (SSH key check): applied. The check is stated as decoding the body as far as the cipher field, never decrypting. L7 sits behind the home-directory opt-in, and open question 1 covers it.
- **SF9** (skills and marketplaces): applied. Snyk ToxicSkills was fetched and added as a §1 row. L4 now covers skill and plugin sources and `strictKnownMarketplaces`, and §2 has a row for them. Unit 42 was not fetched, so it is not cited.
- **NtH1** (Bitdefender cap): applied. It now reads "capped at 25 by default (`MAX_TARGET_REPOS`)".
- **NtH2** (workflow refusal line): applied. It is cited at `push-branch.sh:113`–`:125`.
- **NtH3** (generated `Read` denies): applied. `sandboxProfile.ts:160` (`credentialReadDenyRules`) is added.
- **NtH4** (doctor check lines): applied. The `profile-*` ids are cited individually at `:5224`, `:5321`, `:5435` and `:5512`.
- **NtH5** (`requiredMinimumVersion`): applied, in L8.
- **NtH6** (`history.jsonl`, `claude purge`): applied, in §4 and L9.
- **NtH7** (fine-grained token scopes): applied. The limit is noted in §4 as Inference.
