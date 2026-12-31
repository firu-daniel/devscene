# Security package research — Demand and the landscape

**Who reads this:** the maintainer deciding what GuardScene covers first, and the synthesis that settles the package shape. **It owns:** evidence of demand per security domain in late 2026, the ranking of the domains by demand and by growth, the players per domain with what they give free and their licences, and where a free, neutral, multi-part posture package fits. **It does not own:** DevScene's capabilities as built (fork 01), the per-part threats, checks and wrap-or-own calls (forks 03–07), or the package shape (the synthesis).

## How this was researched

- **Date and route.** Web research on 2026-12-21; every URL below was retrieved that day. WebSearch (standard; extended for 2026 figures and deals); WebFetch for the report and pricing pages and press releases cited. Stars, licences, READMEs and advisories came from `gh api` GET calls, and downloads from the pypistats.org and api.npmjs.org APIs. Nothing was installed or run.
- **Repository reads.** `README.md`, `ROADMAP.md` and `LICENSE` only.
- **Three kinds of statement**, per `_brief.md` → `## Rules for every fork file`. **Documented:** a source states it, cited by URL or `path:line`. **Inference:** my own conclusion. **Unverified:** only a secondary source says it, sources disagree, or none I checked states it. Every Unverified claim is marked.
- **Stake.** Most demand data comes from vendors that sell the remedy, so each claim names its publisher and stake. Vendor telemetry (Datadog, GitGuardian, Sonatype) is measurement, but the seller picks the population and the framing.
- **Searches that found nothing usable:** a security section in GitHub Octoverse 2025 (the report URL returns 404); a 2025–2026 OpenSSF or Linux Foundation survey of small teams' security needs; a CISA alert for the November 2025 Shai-Hulud wave; a repository count for tj-actions from a primary source; a published free tier for Legit Security, Cycode or Wiz; public figures on GitHub Marketplace installs for security apps.

## 1. Demand evidence, domain by domain

### Supply chain (dependencies, packages, publishing)

| Claim | Source | Stake |
|---|---|---|
| More than 454,600 new malicious packages found in 2025; cumulative over 1.233 million; "over 99% of open source malware occurred on npm" | [Sonatype 2026 report, malware chapter](https://sonatype.com/state-of-the-software-supply-chain/2026/open-source-malware) | Vendor; it counts what its own repository firewall flags. Spam campaigns inflate it: "IndonesianFoods" alone is "more than 150,000" in the text and 169,538 in the table, a third or more of the total |
| Shai-Hulud, a self-replicating npm worm, compromised more than 500 packages (September 2025) | [CISA alert, 2025-09-23](https://www.cisa.gov/news-events/alerts/2025/09/23/widespread-supply-chain-compromise-impacting-npm-ecosystem) | Government, no stake |
| Among Datadog customers' organisations: 1.6% of those using npm pulled at least one malicious dependency in the past year; 54% of JavaScript and 55% of Python organisations used a new library version less than a day after release; median dependency 278 days behind its latest major version (215 a year before) | [Datadog State of DevSecOps 2026](https://www.datadoghq.com/state-of-devsecops/) | Vendor telemetry (sells SCA and CI security); measured on services using Datadog SCA, no sample size given. Not an industry rate |
| The 2026 DBIR: 48% of confirmed breaches involve a trusted third party; exploitation is the top entry point at 31% | [Verizon 2026 DBIR news release](https://www.verizon.com/about/news/breach-industry-wide-dbir-finds) | Verizon sells security services; the DBIR is a multi-contributor dataset, the least vendor-shaped source here. The 48% figure is quoted in secondary summaries ([Help Net Security](https://www.helpnetsecurity.com/2026/05/25/lessons-from-verizon-dbir-2026-findings/)); I read it only there. **Unverified** against the full PDF |
| 2025 DBIR: third-party involvement doubled, 15% → 30% | [Verizon 2025 DBIR release](https://www.verizon.com/about/news/2025-data-breach-investigations-report) via [ASIS](https://www.asisonline.org/security-management-magazine/latest-news/today-in-security/2025/april/verizon-dbir-2025/) | As above |
| 2026 campaigns: axios (npm, maintainer account, March), LiteLLM (PyPI, March), "Mini Shai-Hulud" through TanStack's Actions pipeline (May) | [Zscaler](https://www.zscaler.com/blogs/security-research/supply-chain-attacks-surge-march-2026), [Arctic Wolf](https://arcticwolf.com/resources/blog/mini-shai-hulud-supply-chain-malware-attack/) | Vendor blogs. **Unverified:** dates and package counts differ between sources; fork 05 owns the primary reports |

### Secrets

| Claim | Source | Stake |
|---|---|---|
| 28,649,024 new secrets in public GitHub commits in 2025; leaks grew 152% since 2021, "1.6× faster than the developer population" | [GitGuardian State of Secrets Sprawl 2026](https://www.gitguardian.com/state-of-secrets-sprawl-report-2026) | Vendor telemetry (sells secrets detection) |
| AI-service secrets: 1,275,105 exposed, +81% year on year. Claude Code co-authored commits "leak secrets at ~2× the baseline". 24,008 unique secrets in public MCP configuration files | same page | Same. The ~2× is a correlation; the report does not control for who uses the tool ([critique](https://iancloud.ai/blog/gitguardian-state-of-secrets-sprawl-2026-ai-service-leaks-claude-code-2x-baseline-mcp-config-files-active-operational-layer)) |
| Of valid secrets found in 2022, 64% were still exploitable four years later | same page | Same |
| The Nx "s1ngularity" compromise (2025-08-26/27, GHSA-cxm3-wv7p-598c): a `pull_request_target` workflow echoed an unsanitised PR title, and a read/write default token let the attacker run the publish workflow and steal the npm token. The malicious `postinstall` ran the local Claude, Gemini and Q CLIs with permission-skipping flags to hunt secrets | [Nx postmortem](https://nx.dev/blog/s1ngularity-postmortem) (primary); mechanism in [Snyk](https://snyk.io/blog/weaponizing-ai-coding-agents-for-malware-in-the-nx-malicious-package), [Socket](https://socket.dev/blog/nx-packages-compromised) | The postmortem is the victim's own. This is CI/CD evidence too: workflow injection was the root cause |
| GitGuardian counted 2,349 distinct secrets in 1,079 repositories, about half valid at writing | [GitGuardian blog](https://blog.gitguardian.com/the-nx-s1ngularity-attack-inside-the-credential-leak/) | Vendor, sells secrets detection; a later update gives 2,399 repositories, a different scope |

### CI/CD and GitHub

| Claim | Source | Stake |
|---|---|---|
| Of Datadog customers' organisations, only 4% pin every marketplace action to a SHA; 71% never pin any; 2% run a previously compromised action unpinned | [Datadog 2026](https://www.datadoghq.com/state-of-devsecops/) | Vendor telemetry from its static-analysis and CI Visibility customers; no sample size given |
| tj-actions/changed-files: tags repointed to a malicious commit, secrets dumped to logs (CVE-2025-30066, 2025-03-14/15); CISA alert and KEV listing | [CISA, 2025-03-18](https://cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-github-action-cve-2025-30066), [NVD](https://nvd.nist.gov/vuln/detail/CVE-2025-30066) | Government, no stake |
| GitHub unbundled Advanced Security on 2025-04-01: Secret Protection $19 and Code Security $30 per active committer per month, now sold to Team plans | [GitHub changelog](https://github.blog/changelog/2025-03-04-introducing-github-secret-protection-and-github-code-security/) | Platform vendor; a move toward small teams (Inference) |

### AI agents and MCP

| Claim | Source | Stake |
|---|---|---|
| OWASP published the Top 10 for Agentic Applications (ASI01–ASI10) on 2025-12-09 | [OWASP GenAI](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications/) | Non-profit; vendor-sponsored contributors |
| 81% of developers using AI agents have security and data-privacy concerns about them; 87% worry about accuracy | Stack Overflow 2025 survey, via [The Decoder](https://the-decoder.com/developers-rely-on-ai-tools-more-than-ever-but-trust-is-slipping/); [SO blog](https://stackoverflow.blog/2025/07/29/developers-remain-willing-but-reluctant-to-use-ai-the-2025-developer-survey-results-are-here/) | Survey; Stack Overflow sells AI products. **Unverified:** the 81% and 87% figures were read only in secondary reports |
| First in-the-wild malicious MCP server: `postmark-mcp` 1.0.16 (2025-09-17) BCC'd every email to an attacker | [The Hacker News](https://thehackernews.com/2025/09/first-malicious-mcp-server-found.html), from Koi Security's report | Koi sells extension and agent security. Impact figures (300 vs 500 organisations) differ: **Unverified** |
| The GitHub advisory database lists 30 advisories for `@anthropic-ai/claude-code` (13 published 2025, 17 in 2026), including repository-controlled settings that run before or bypass the trust dialog (GHSA-4fgq-fpq9-mr3g, GHSA-mmgp-wc2j-qcv7) and a sandbox escape through a planted `settings.json` hook (GHSA-ff64-7w26-62rf) | `gh api "/advisories?ecosystem=npm&affects=@anthropic-ai/claude-code"` | Neutral registry |
| Gartner first counted "securing AI" as its own segment in 2026, at about $3 billion, the only segment it expects to accelerate to 2030 | [softwarestrategiesblog](https://softwarestrategiesblog.com/2026/07/06/gartner-2q26-information-security-forecast-securing-ai-2030/) | **Unverified:** secondary blog; another figure ($2.835 billion) circulates |

### Cloud posture and identity

| Claim | Source | Stake |
|---|---|---|
| CSA Top Threats 2026 (507 respondents): inadequate IAM ranked first; misconfiguration fell from first (2024) to fifth; insecure third-party resources rose to third | [CSA press release, 2026-08-13](https://cloudsecurityalliance.org/press-releases/2026/08/13/ai-emerges-as-an-attack-enabler-and-target-in-csa-2026-top-threats-report) | Non-profit, vendor members; opinion survey |
| Google closed its $32 billion purchase of Wiz on 2026-03-11 | [Cleary Gottlieb](https://www.clearygottlieb.com/news-and-insights/news-listing/google-completes-32-billion-acquisition-of-wiz), [SEC 8-K](https://www.sec.gov/Archives/edgar/data/1652044/000165204425000027/goog-20250318.htm) | Primary |

### Application security (SAST, DAST, runtime)

| Claim | Source | Stake |
|---|---|---|
| 87% of organisations run at least one service with a known exploitable vulnerability; only 18% of "critical" findings stay critical with runtime context | [Datadog 2026 press release](https://www.datadoghq.com/about/latest-news/press-releases/datadog-state-of-devsecops-report-2026/) | Vendor telemetry; the 18% argues for the vendor's runtime product |
| Exploitation overtook stolen credentials as the top breach entry point (31%) for the first time in the DBIR's history | [Verizon 2026](https://www.verizon.com/about/news/breach-industry-wide-dbir-finds) | As above |

## 2. Money: funding and acquisitions, 2025–2026

| Deal | Date | Domain | Source | Notes |
|---|---|---|---|---|
| Google buys Wiz, $32 billion | closed 2026-03-11 | Cloud posture (CNAPP) | [Cleary](https://www.clearygottlieb.com/news-and-insights/news-listing/google-completes-32-billion-acquisition-of-wiz) | Primary |
| Palo Alto Networks buys Protect AI | closed 2025-07-22 | AI models and agents | [Palo Alto completion release](https://www.paloaltonetworks.com/company/press/2025/palo-alto-networks-completes-acquisition-of-protect-ai) | No price in the release; $634.5m (said to be from the 10-K) vs ~$700m: **Unverified** |
| Snyk buys Invariant Labs (mcp-scan) | 2025-06-24 | MCP and agents | [Snyk](https://snyk.io/news/snyk-acquires-invariant-labs-to-accelerate-agentic-ai-security-innovation) | Undisclosed. `invariantlabs-ai/mcp-scan` now resolves to `snyk/agent-scan` (gh api) |
| SentinelOne buys Prompt Security; Check Point buys Lakera | Aug and Sep 2025 | AI agents, prompt injection | secondary trackers | Prices **Unverified** |
| Palo Alto Networks buys Koi ("agentic endpoint") | announced 2026-02-17, completed 2026-04-14 | Extensions, MCP, agents on dev machines | [intent](https://www.paloaltonetworks.com/company/press/2026/palo-alto-networks-announces-intent-to-acquire-koi-to-secure-the-agentic-endpoint), [completion](https://www.paloaltonetworks.com/company/press/2026/palo-alto-networks-completes-acquisition-of-koi-to-secure-the-agentic-endpoint) | No price in either release; $231m (attributed to the FY2026 10-Q) vs ~$400m (press): **Unverified** |
| OpenAI buys Promptfoo (stays open source, MIT) | announced 2026-03-09 | Agent red-teaming | [OpenAI](https://openai.com/index/openai-to-acquire-promptfoo/) | Closing **Unverified** |
| Aikido: $60m Series B at $1bn | 2026-01-14 | All-in-one AppSec for small teams | [GlobeNewswire](https://www.globenewswire.com/news-release/2026/01/14/3218567/0/en/aikido-security-raises-60-million-series-b-at-1-billion-valuation-to-lead-software-security.html) | A reported $370m at $4bn in December 2026 is **Unverified** (one wire, via [Dealroom](https://dealroom.co/companies/aikido-security/)) |
| Socket: $60m Series C at $1bn | 2026-05-20 | Supply chain, now extensions and MCP | [Socket](https://socket.dev/blog/series-c) | Funds Claude Code, Cursor and Copilot integrations |
| Chainguard: $356m Series D at $3.5bn | 2025 | Hardened images and packages | [CyberWire](https://thecyberwire.com/newsletters/business-briefing/7/16) | |
| StepSecurity: $20m Series A | 2025 | GitHub Actions runtime | [Pulse 2.0](https://pulse2.com/stepsecurity-raises-20-million-to-prevent-software-supply-chain-attacks/) | |

**Reading** (Inference). Large platforms buy agent-security startups early, and their open tools either move under a vendor (mcp-scan) or stay open under a pledge (Promptfoo). One tracker counts AI security as the most acquired sector, with 11 deals in 2025–2026 ([aifundingtracker](https://aifundingtracker.com/ai-acquisitions-tracker), **Unverified**). Supply-chain and developer-first AppSec vendors reached unicorn valuations in the same window. Cloud posture is mature, consolidated and priced for enterprises.

## 3. Adoption of open-source tools

Stars, licences and last push from `gh api repos/...` on 2026-12-21; PyPI and npm downloads for the 30 days to 2026-12-20. Downloads are mostly CI jobs: they measure pipeline wiring, not users (Inference).

| Domain | Tool | Stars | Licence (SPDX from GitHub) | Downloads / month | Note |
|---|---|---|---|---|---|
| Supply chain | aquasecurity/trivy | 41,253 | Apache-2.0 | — | Also IaC, containers, secrets |
| | google/osv-scanner | 11,842 | Apache-2.0 | — | |
| | anchore/grype, syft | 13,505 / 10,104 | Apache-2.0 | — | |
| | pip-audit | — | Apache-2.0 | 44.1m (PyPI) | |
| | renovatebot/renovate | 23,591 | **AGPL-3.0** | — | |
| | DataDog/guarddog | 1,290 | Apache-2.0 | — | Malicious-package heuristics |
| | AikidoSec/safe-chain | 1,992 | **AGPL-3.0 or commercial** (LICENSE file) | — | Commercial licence "mandatory" for closed-source commercial use |
| | Socket CLI (`@socketsecurity/cli`) | 352 | MIT (LICENSE file) | 245k (npm) | The service behind it needs an account |
| Secrets | gitleaks | 31,980 | MIT | — | |
| | trufflehog | 30,255 | **AGPL-3.0** | — | |
| | detect-secrets | 4,695 | Apache-2.0 | 12.3m (PyPI) | Last push 2026-04 |
| CI/CD | zizmor | 7,366 | MIT | 13.8m (PyPI) | Fastest-adopted here: CI-installed at scale |
| | ossf/scorecard / allstar | 5,954 / 1,466 | Apache-2.0 | — | |
| | actionlint | 4,501 | MIT | — | |
| | step-security/harden-runner | 1,323 | Apache-2.0 | — | Agent free on public repos only |
| | poutine / legitify | 549 / 899 | Apache-2.0 | — | legitify last push 2026-08 |
| AI agents, MCP | promptfoo | 28,681 | MIT | — | Red-teaming LLM apps, now OpenAI's; not a posture check |
| | anthropics/claude-code-security-review | 7,419 | MIT | — | A review Action, not a posture check |
| | snyk/agent-scan (was mcp-scan) | 3,371 | Apache-2.0 | 68k (`snyk-agent-scan`) | Needs a `SNYK_TOKEN`; free tier "subject to a daily usage limit"; discovers Claude, Cursor, Copilot, Windsurf, Gemini CLI, Amazon Q configs (README) |
| | affaan-m/agentshield | 1,545 | MIT | — | Created 2026-02-11. "Permission Audit (17 rules)": `Bash(*)`, `--dangerously-skip-permissions`, agents with no `allowedTools`, hook injection, MCP risks; adapters for Claude Code, Codex, Gemini, VS Code; one maintainer |
| | mcp-audit-scanner, mcp-guard, codegate | small | mcp-audit-scanner Apache-2.0 | — | Young MCP-config linters, named in the review; not read here (**Unverified**) |
| | cisco-ai-defense/mcp-scanner | 1,162 | Apache-2.0 | — | |
| AppSec | semgrep / opengrep | 18,401 / 3,536 | LGPL-2.1 engine | 24.5m (semgrep) | `semgrep/semgrep-rules` is under "Semgrep Rules License v1.0" (LICENSE file); Opengrep forked the engine in response ([InfoQ](https://www.infoq.com/news/2025/02/semgrep-forked-opengrep)); its repository was created 2024-12-14 (gh api) |
| | github/codeql | 10,542 | MIT (queries) | — | The CLI's own terms limit use on private code without a licence (**Unverified** here; fork 06 owns it) |
| | bandit | 8,443 | Apache-2.0 | 31.4m | |
| | hadolint | 12,594 | **GPL-3.0** | — | |
| Cloud | prowler | 15,489 | Apache-2.0 | 125k | AWS, Azure, GCP, Kubernetes, and a GitHub provider: `repository_default_branch_protection_enabled`, `organization_members_mfa_required`, secret scanning and Dependabot settings, via a read-only fine-grained token ([docs](https://docs.prowler.com/user-guide/providers/github/getting-started-github)) |
| | checkov | 9,236 | Apache-2.0 | 5.7m | IaC, Dockerfiles, Kubernetes, Actions workflows, secrets, SCA, and GitHub org/repo settings via API (`github_configuration`, [policy index](https://www.checkov.io/5.Policy%20Index/github_configuration.html)) |
| | turbot/steampipe | 8,046 | **AGPL-3.0** | — | |
| | ScoutSuite | 7,913 | GPL-2.0 | — | Last push 2025-09: stalling |
| | tfsec | 7,053 | MIT | — | Folded into Trivy; last push 2026-03 |

**Reading.** Free multi-part tools already exist. Trivy covers dependencies, containers, IaC and secrets: three of the brief's parts. Checkov joins supply chain, server (Dockerfiles, Kubernetes), cloud (IaC) and GitHub/CI (workflows and org/repo settings through the API). Prowler joins cloud with GitHub settings. All three are Apache-2.0. None of them reads coding-agent or MCP configuration, and none checks dependency policy (cooldowns, install-script settings, trusted publishing) as distinct from known vulnerabilities (Inference from their documented scopes; forks 03, 05 and 07 own the detail). Agent and MCP tools are young: AgentShield, snyk/agent-scan and the MCP linters are under 3,500 stars, mostly single-maintainer, and the best-funded one is account-bound (Inference).

## 4. The players per domain: what is free

| Domain | Paid leaders | Their free offer (from their pricing pages) | Free/OSS alternatives |
|---|---|---|---|
| Supply chain | Socket, Snyk, Sonatype, Endor, Chainguard | **Socket:** 1 seat, 1,000 scans/month, install-time blocking; "always free" for open source, Business plan on request for OSI-licensed public projects ([pricing](https://socket.dev/pricing)). **Snyk:** 5 projects; 200 SCA tests, 100 SAST tests/month ([plans](https://snyk.io/plans/)) | OSV-Scanner, npm audit, pip-audit/uv audit, Trivy, Grype, Dependabot (free on GitHub), Renovate |
| Secrets | GitGuardian, GitHub Secret Protection ($19/committer) | **GitGuardian:** free up to 25 developers ([pricing](https://www.gitguardian.com/pricing)). **GitHub:** push protection and secret scanning free on public repositories | gitleaks, trufflehog (AGPL), detect-secrets |
| CI/CD | StepSecurity, Legit, Cycode, Aikido | **StepSecurity:** unlimited public repositories; private repositories are Enterprise ([pricing](https://www.stepsecurity.io/pricing)). Legit, Cycode: no published free tier found (**Unverified**) | zizmor, Scorecard, Allstar, actionlint, poutine, legitify |
| AI agents, MCP | Palo Alto (Protect AI, Koi), Snyk (Invariant), Check Point (Lakera), SentinelOne | Mostly enterprise sales. snyk/agent-scan is Apache-2.0 code but needs a Snyk token and has a daily free limit, so it is account-bound like Aikido | AgentShield (MIT, offline permission audit), cisco mcp-scanner, mcp-audit-scanner; the agents' own sandboxes and managed settings |
| Cloud posture | Wiz (Google), Palo Alto Prisma, the clouds' own consoles | **Aikido:** 1 cloud account free ([pricing](https://www.aikido.dev/pricing)). Wiz: no free tier found (**Unverified**) | Prowler, Checkov, Trivy config, KICS, Steampipe (AGPL) |
| AppSec | Snyk, Semgrep, GitHub Code Security, Checkmarx, Aikido | **Aikido:** 2 users, 10 repositories, SCA + SAST + secrets + IaC + DAST + 1 cloud account, free forever; Basic tier ~300/month for 10 users ([pricing](https://www.aikido.dev/pricing)). CodeQL free on public repositories | Opengrep, Semgrep CE with community rules, Bandit, ZAP, nuclei |
| Identity | Okta, Entra, CyberArk | Out of a code-posture package's reach beyond token scope and 2FA checks (Inference) | — |

**Two kinds of free multi-part offer already exist** (Inference, from the rows above). Checkov and Prowler are open, offline-capable and cover several parts, GitHub settings included. Aikido's free tier joins five AppSec domains but is hosted, account-bound and capped at two users and ten repositories; a G2 review says it "is primarily based on already available tools" (**Unverified**). What neither kind reads is how coding agents are configured.

## 5. Ranking the domains

Demand is spending plus how often the domain appears in incidents now; growth is the change since 2024–2025. Both are Inference from §1–§3. Identity is left out: it ranks high on both, but a code-posture package reaches it only through token-scope, 2FA and key-age checks.

| Domain | Demand | Growth | Evidence | Saturation for a free tool |
|---|---|---|---|---|
| Supply chain | High | High | Shai-Hulud and 2026 successors; Sonatype counts; DBIR third-party 30% → 48% (48% **Unverified**); Socket and Chainguard rounds | Crowded for detection (OSV, Trivy, Grype, Checkov SCA). Thin for **policy**: cooldowns, `--ignore-scripts`, lockfile enforcement, trusted publishing |
| AI agents and MCP | Medium (small budgets; ~$3bn "securing AI", **Unverified**) | Highest | OWASP ASI list; 30 Claude Code advisories; s1ngularity; postmark-mcp; acquisition wave | **Open but crowding**: AgentShield (MIT, offline) already audits Claude Code permissions; agent-scan is account-bound; the rest are young single-maintainer linters |
| CI/CD and GitHub | Medium-high | High | tj-actions; Nx root cause; Mini Shai-Hulud through Actions; Datadog-customer pinning rates | Workflow files: well served (zizmor, actionlint, Checkov). Settings through the API: served in part (Checkov `github_configuration`, Prowler's GitHub provider, Scorecard, Allstar); bypass actors and rulesets depth is fork 03's question |
| Secrets | High | Medium-high | 28.65m leaked secrets; AI-service secrets +81%; MCP configs | Saturated for scanning (gitleaks, trufflehog, push protection); room only in agent-specific places (MCP configs, transcripts) |
| Cloud posture | High (Wiz at $32bn) | Medium, shifting to identity | CSA 2026 | Saturated: Prowler and Checkov free, CNAPP paid |
| Application security | High | Medium | DBIR exploitation 31%; Datadog 87% | Saturated; rules licensing is the trap |

## Where the package fits

1. **The gap is narrower than "a multi-part posture audit"** (Inference). Checkov and Prowler already join cloud, IaC, containers, workflows and GitHub settings for free under Apache-2.0. What no free tool found here joins is **coding-agent and MCP configuration, dependency policy and GitHub settings in one pass, offline or through a read-only API, with one findings format**. That combination is the attack path of the incidents in §1: s1ngularity ran through a CI workflow injection, a stolen publish token, an install script and permission-skipping agent flags in a single chain.
2. **What GuardScene can credibly own** (Inference, ranked):
   - **Supply-chain policy checks** over files: cooldowns, install-script settings, lockfile use, trusted publishing, SHA pinning. The gap is measured (among Datadog customers, over half adopt new versions within a day and 4% fully pin) and no listed tool checks it as policy.
   - **Agent and MCP configuration audit**, across Claude Code, Cursor, Codex and Copilot settings: permission modes, bypass flags, missing tool allowlists, unpinned MCP servers, secrets in MCP configs, repository-controlled hooks. Demand grows fastest, but **AgentShield is a direct competitor**: MIT, offline, 17 permission rules, several agent adapters. GuardScene's case against it is depth, not novelty: working knowledge from DevScene's own guards and profile (fork 01), and a findings format shared with the other parts. Wrapping AgentShield, or contributing to it, is a real option; fork 04 should weigh it.
   - **GitHub settings** through a read-only token, only where Checkov's `github_configuration`, Prowler's GitHub provider, Scorecard and Allstar fall short (for example ruleset bypass actors). Otherwise call them.
3. **Wrap, do not write** (Inference): gitleaks (MIT), OSV-Scanner, zizmor (MIT), Checkov, Prowler, Trivy (Apache-2.0), Opengrep (LGPL-2.1) with rules whose licence permits redistribution. DevScene is Apache-2.0 (`LICENSE:1-2`). trufflehog, Steampipe, Renovate and safe-chain are AGPL (safe-chain dual-licensed with a commercial option), and hadolint is GPL-3.0. Calling them as separate processes is common practice; bundling or importing them would bind GuardScene's licence. Whether subprocess use is enough is a legal question (**Unverified**).
4. **Stay out of** malicious-package detection (needs a live feed and a research team), CNAPP, runtime protection and identity platforms (Inference).
5. **As a reason to choose DevScene.** DevScene is "an autonomous software-delivery harness for Claude Code" (`README.md:3`). Its security work contains its own agents: the sandbox (`ROADMAP.md:149`), a planned security reviewer (`:109`), an outbound HTTP listener (`:153`) and a threat model (`:173`). Agent-borne incidents and developer distrust of agents (81%, **Unverified**) are the first objection to unattended agents, and a posture audit answers it (Inference). That makes it a supporting reason, not a headline one, and AgentShield and funded vendors contest it.
6. **Breadth.** Server, API, database and cloud are well served by free tools. GuardScene's value there is a thin wrapper into its findings format, not new checks, which fits "breadth is intended" only if the wrappers are cheap (Inference).

## Open questions

- **Who adopts it without DevScene.** No source measured demand for a multi-part posture CLI among small teams; only a release and its downloads and issues can show it.
- **The licence line** for AGPL and GPL tools called as subprocesses: a legal reading, not research.
- **Wrap or overlap** AgentShield, Checkov's and Prowler's GitHub checks, Scorecard and Allstar: forks 03 and 04 decide per check.
- **How durable the agent-audit niche is** once each agent vendor audits its own settings and funded vendors integrate. That is a judgement for the maintainer, with a year of evidence.
- **Hosted mode.** Small teams go to the free tiers of hosted products (Aikido, Socket). Whether the findings format should stay ready for a self-hosted or maintainer-hosted view is a maintainer call; the framing says not to close it off.

## Fork verdict

Supply chain and AI-agent security lead on demand and growth, with CI/CD close behind; secrets, cloud and AppSec are in demand but well served. The supply-chain and CI evidence is strong where government alerts, CVEs and postmortems agree; the DBIR 48% and the Datadog rates are weaker. The agent evidence rests on real incidents and advisories, but its spending and survey figures are secondary. Free multi-part tools exist: Checkov and Prowler already join cloud, containers, workflows and GitHub settings. The gap that survives is narrower: one pass, offline or through a read-only API, over agent and MCP configuration, dependency policy and GitHub settings. Supply-chain policy is the least contested part of it. The agent audit has a direct open competitor in AgentShield. GuardScene should wrap permissive tools for everything else. As a reason to choose DevScene it is supporting, not decisive. I am fairly sure of the ranking. I am only moderately sure the agent niche leaves room for another tool.

## Review response

- MF1: applied. Checkov and Prowler are named as free multi-part tools that read GitHub settings (§3, §4). The gap is restated as agent configuration plus dependency policy plus GitHub settings (fit item 1). The overlap is named in the GitHub bullet, and the verdict is rewritten.
- SF1: applied. AgentShield is added (`gh api`: MIT, 1,545 stars) as a direct competitor. The MCP linters are listed as Unverified. The niche is restated as "open but crowding", and confidence is lowered.
- SF2: applied. agent-scan's token and daily limit are Documented from its README; it is called account-bound.
- SF3: applied. safe-chain is AGPL-3.0 or commercial, and is in the copyleft list. Socket CLI is MIT.
- SF4: applied. The Nx postmortem and GHSA are cited as primary, GitGuardian for the count with its stake, and the root cause is added as CI/CD evidence.
- SF5, SF6: applied in part. The completion releases are cited. The prices stay Unverified with both figures named; the 10-Q and 10-K were not opened.
- SF7: applied. The 48% is marked Unverified in §5 and the verdict.
- SF8: applied. The Datadog rates are scoped to its customers' organisations.
- SF9: applied. The months are dropped. The rules licence is cited from its LICENSE file and the fork date from the Opengrep repository's creation.
- NtH1–NtH3: applied. Sonatype caveats added; garak, nuclei, ZAP and four low-value rows cut; identity dropped from the ranking.
- Re-review NtH4: applied. Dropped "Endor" from the §5 supply-chain evidence, since its §2 row was cut.
- Re-review NtH5: applied. Fit item 1 and the verdict now say "one pass, offline or through a read-only API".
