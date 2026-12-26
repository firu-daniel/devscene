# Review — 02-demand-and-landscape.md
verdict: FAIL
Checks run 2026-12-21: 7 repository citations (all the fork has), 15 `gh api` GET reads (14 repositories and licence files, 1 paginated advisory query), 8 WebFetch, 6 WebSearch (standard).

## Must Fix

MF1. Claim: "No open tool in this list audits more than two parts" (§3 Reading), and "Scorecard comes closest and covers only repository health signals" (`## Where the package fits` item 1). This is the premise the fit rests on.
Evidence: the fork's own row says Trivy covers "dependencies, containers, IaC, secrets". By the brief's part table that is three parts: supply chain, server (containers and Dockerfiles) and cloud (IaC). Checkov, which is in the list, scans IaC, Dockerfiles and Kubernetes, GitHub Actions workflows, secrets and SCA. Its `github_configuration` framework also reads org and repo settings through the API (`CKV_GITHUB_4`–`CKV_GITHUB_18`: signed commits, force push, code-owner review; https://www.checkov.io/5.Policy%20Index/github_configuration.html, https://checkov.io/7.Scan%20Examples/Github.html). Prowler, also in the list, has a GitHub provider (branch protection, org MFA, default permissions; https://prowler.com/blog/introducing-prowler-github-provider, https://docs.prowler.com/user-guide/providers/github/getting-started-github) beside AWS, Azure, GCP and Kubernetes. Both are Apache-2.0 and free. Both join cloud with GitHub/CI, and Checkov also joins supply chain.
Change: correct the §3 reading and item 1. Name Checkov and Prowler as free multi-part tools that already read GitHub settings, and restate the gap as the narrower one the evidence still supports. No free tool joins *agent configuration* with *supply-chain policy* and *GitHub settings*. Update the verdict sentence "poor in an offline, neutral posture audit that joins parts" to match. Item 2's GitHub-settings bullet should also say that Checkov and Prowler overlap it, not only Scorecard and Allstar.

## Should Fix

SF1. Claim: the AI-agent niche is underserved, and "none audits agent permission settings across Claude Code, Cursor, Codex and Copilot in one pass" (§5, ranked first in `## Where the package fits`). The tool that changes this is missing.
Evidence: `gh api repos/affaan-m/agentshield` returns MIT, 1,545 stars, created 2026-02-11, last push 2026-10-18. Its README describes a "Permission Audit (17 rules)" covering `Bash(*)`, `--dangerously-skip-permissions`, agents with no `allowedTools`, hook injection and MCP risks. It also lists harness adapters for Claude Code, Codex, Gemini, VS Code and others, and gives credit for deny lists, sandbox settings and `PreToolUse` hooks. A search also turned up mcp-audit-scanner (Apache-2.0, offline by default), mcp-guard and codegate.
Change: add AgentShield, and the smaller MCP-config linters, to the §3 table and to §4 "AI agents, MCP". Restate the niche: the space is open and crowded with young single-maintainer tools, and Claude Code permission audits already exist. Lower the confidence in the verdict to match.

SF2. Claim: snyk/agent-scan "Calls a Snyk API for some checks (**Unverified**)", and §4 lists it as the free Apache-2.0 offer.
Evidence: `gh api repos/snyk/agent-scan/readme` says to "Sign up at Snyk and get an API token", that scans use the `2026-07-10` analysis API, and that "Free-tier users ... using a SNYK_TOKEN are subject to a daily usage limit". It also scans Claude, Cursor, GitHub Copilot, Windsurf, Gemini CLI and Amazon Q configurations.
Change: mark it Documented. In §4, say that it is account-bound and rate-limited like Aikido. That strengthens the "free, offline" argument, and it should also go in item 1.

SF3. Claim: AikidoSec/safe-chain licence "NOASSERTION ... **Unverified**", and Socket CLI "NOASSERTION".
Evidence: `gh api repos/AikidoSec/safe-chain/license` reads "offered under a commercial and under the AGPL license ... Buying such a license is mandatory as soon as you develop commercial activities". `gh api repos/SocketDev/socket-cli/license` reads "MIT License / Copyright (c) 2022 Socket Inc".
Change: state safe-chain as AGPL-3.0 or commercial, dual-licensed, and add it to the item 3 list of copyleft tools. State Socket CLI as MIT (the free tier still needs an account).

SF4. Claim: Nx s1ngularity, "GitGuardian counted 2,349 distinct secrets leaked", sourced to Snyk and Socket.
Evidence: neither cited page gives a count. Socket gives only ">1,000 victim accounts", and Snyk gives none. The 2,349 figure is GitGuardian's own (https://blog.gitguardian.com/the-nx-s1ngularity-attack-inside-the-credential-leak/), and secondary reports of it differ on the repository count (1,079 against 2,399). The primary reports are not cited: the Nx postmortem (https://nx.dev/blog/s1ngularity-postmortem) and GHSA-cxm3-wv7p-598c. The mechanism is correct: per Snyk, a `postinstall` `telemetry.js` passed `--dangerously-skip-permissions`, `--yolo` and `--trust-all-tools`, and per Socket the dates are 2025-08-26 22:32 UTC to 2025-08-27.
Change: cite GitGuardian's blog for the count and flag its stake (it sells secrets detection). Add the Nx advisory and postmortem as the primary report. Note that the root cause was a workflow injection that leaked an npm token. That makes the incident CI/CD evidence as well.

SF5. Claim: Palo Alto–Koi "closed 2026-04-14 ... Price **Unverified**", sourced only to the intent-to-acquire release.
Evidence: the cited page (2026-02-17) gives no closing date or price. Palo Alto's completion release (https://www.paloaltonetworks.com/company/press/2026/palo-alto-networks-completes-acquisition-of-koi-to-secure-the-agentic-endpoint) states 2026-04-14. A search summary attributes "total purchase consideration of $231 million" to the FY2026 10-Q (https://www.sec.gov/Archives/edgar/data/0001327567/000132756726000015/panw-20260430.htm), against a press estimate of about $400m (Calcalist). I did not open the 10-Q.
Change: cite the completion release for the date, and either take the price from the 10-Q or keep it Unverified and name the two figures.

SF6. Claim: Palo Alto–Protect AI "closed 2025-07-22", sourced to a pipelab blog.
Evidence: the date holds, but a primary source exists: https://www.paloaltonetworks.com/company/press/2025/palo-alto-networks-completes-acquisition-of-protect-ai. The price is not in it.
Change: replace the blog with the press release, and look for the price in the FY2025 10-K or keep it Unverified.

SF7. Claim: §5 ranks supply chain High/High partly on "DBIR third-party 30% → 48%".
Evidence: §1 marks the 48% as **Unverified** (read only at Help Net Security), but the §5 evidence column uses it unmarked. The verdict also calls supply-chain evidence "strong ... where government alerts, CVEs and measured telemetry agree".
Change: mark the 48% Unverified in §5, or read the DBIR PDF and make it Documented.

SF8. Claim: "71% never pin any"; "54% of JavaScript and 55% of Python organisations used a new library version less than a day after release" (§1, reused in item 2).
Evidence: Datadog's page holds the figures verbatim, but the population is Datadog customers. The pinning figures come from Datadog static-analysis and CI Visibility data, and the adoption and lag figures only from services using Datadog SCA. No sample size is given (https://www.datadoghq.com/state-of-devsecops/). Datadog sells SCA and CI security (the stake).
Change: write "of Datadog customers' organisations" where each figure is used, so it does not read as an industry rate.

SF9. Claim: Semgrep rules "moved to the restrictive 'Semgrep Rules License' in Dec 2024; Opengrep forked in Jan 2025", sourced to InfoQ.
Evidence: the InfoQ article (2025-02-26) gives neither date. `gh api repos/semgrep/semgrep-rules/license` confirms "Semgrep Rules License v1.0".
Change: cite a source that dates the change and the fork (Semgrep's announcement, opengrep.dev), or drop the months.

## Nice to Have

NtH1. Sonatype's 454,600: add a note that the IndonesianFoods campaign alone is "more than 150,000" in the text and 169,538 in the table. Also say that Sonatype counts what its own firewall blocks.
NtH2. The length is 4,046 words (`wc -w`), slightly over the 4,000 target. The §3 table could lose a few rows (garak, nuclei/zaproxy) that are not relevant to a posture package.
NtH3. §5 "Identity: High / High" is judged Out of scope in the same row. Drop it from the ranking, or rank it apart, so the verdict's ranking compares only the domains the package could cover.

Verified as stated: `README.md:3` ("autonomous software-delivery harness for Claude Code"); `ROADMAP.md:109` (security reviewer), `:149` (OS sandbox), `:153` (outbound HTTP listener) and `:173` (threat model); `LICENSE:1-2` (Apache 2.0). Sonatype: 454,600, 1.233 million, over 99% on npm, 169,538. Datadog: 4% / 71% / 2%, 1.6%, 54% / 55%, 278 days. Snyk–Invariant: 2025-06-24, undisclosed, and `invariantlabs-ai/mcp-scan` resolves to `snyk/agent-scan`. Palo Alto–Koi announced 2026-02-17 and completed 2026-04-14. Palo Alto–Protect AI completed 2025-07-22. GitHub advisories for `@anthropic-ai/claude-code`: 30 in total (13 from 2025, 17 from 2026), including GHSA-4fgq-fpq9-mr3g (2025-10-03, commands before the trust dialog), GHSA-mmgp-wc2j-qcv7 (2026-03-19, trust-dialog bypass through repo-controlled settings) and GHSA-ff64-7w26-62rf (2026-02-06, sandbox escape through `settings.json`). The Nx mechanism and dates. Licences from `gh api`: trufflehog AGPL-3.0, Steampipe AGPL-3.0, Renovate AGPL-3.0, hadolint GPL-3.0, Semgrep LGPL-2.1, Opengrep LGPL-2.1, zizmor MIT, gitleaks MIT, ScoutSuite GPL-2.0 (last push 2025-09-23), tfsec MIT (last push 2026-03-25), legitify Apache-2.0 (last push 2026-08-31); the star counts match. CSA 2026: IAM first, misconfiguration from first to fifth, third-party resources third (the release says "more than 500" respondents). The fixed opening and the three closing sections are present. The settled framing is not reopened.

## Re-review
verdict: PASS
Checks run 2026-12-21: the revised file read in full against each finding; 2 `gh api` GET reads (Opengrep's `created_at`, and Prowler's check directories); 2 WebFetch (the Nx postmortem, Prowler's GitHub getting-started page).

Resolved:
- **MF1.** §3 Reading, the §4 note, fit item 1 and the verdict now name Checkov (`github_configuration`) and Prowler (GitHub provider) as free multi-part tools, and restate the gap as agent and MCP configuration, dependency policy and GitHub settings together. The new Prowler ids exist: `repository_default_branch_protection_enabled` and `organization_members_mfa_required` (`gh api repos/prowler-cloud/prowler/contents/prowler/providers/github/services/...`). So do the secret-scanning and Dependabot checks and the fine-grained token with read-level scopes (Prowler docs). The rebuilt fit holds on the evidence. It ranks supply-chain policy first, names AgentShield as the agent-audit competitor, and limits GitHub-settings work to what Checkov, Prowler, Scorecard and Allstar do not cover.
- **SF1–SF4, SF7–SF9.** Resolved as the response claims:
  - AgentShield is added. The agent-scan token requirement and daily limit are Documented. safe-chain is AGPL-3.0 or commercial, and Socket CLI is MIT.
  - The Nx row now cites the postmortem as primary. Its mechanism (`pull_request_target` echoing the PR title, a read/write default token, `workflow_dispatch` on `publish.yml`, then the `NPM_TOKEN` exfiltrated) matches https://nx.dev/blog/s1ngularity-postmortem. The 2,349 count is cited to GitGuardian, with its stake.
  - The 48% is marked Unverified in §5. The Datadog rates are scoped to its customers. The Semgrep and Opengrep months are dropped, and Opengrep's `created_at` is 2024-12-14 as stated.
- **SF5, SF6.** Applied in part, which is acceptable. The completion releases are cited, and the prices stay Unverified with both figures named.
- **NtH1–NtH3.** Applied.

## Nice to Have (re-review)

NtH4. Claim: §5 supply-chain evidence includes "Endor rounds". The Endor Labs row was cut from §2, so the claim now points at nothing.
Change: restore the row, or drop "Endor" from §5.

NtH5. Claim: fit item 1 and the verdict say "one offline pass" over agent configuration, dependency policy *and GitHub settings*. GitHub settings need a read-only API token, so that pass is not offline.
Change: write "one pass, offline or through a read-only API".
