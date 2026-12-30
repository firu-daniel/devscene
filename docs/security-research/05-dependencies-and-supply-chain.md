# Security package research — Dependencies and the supply chain

**Who reads this:** the maintainer, deciding what GuardScene (`guardscene`) holds for dependencies and the supply chain, and the synthesis that follows the forks. **It owns:** the threats to the packages a project installs and publishes (npm, PyPI, container images), the defences that registries and package managers offer in late 2026, the tools and their licences, what DevScene's own repository does and ships to adopters, and the 39 Dependabot alerts. **It does not own:** GitHub settings and the Actions supply chain (action pinning, `pull_request_target`, cache poisoning as a workflow defect), which is fork 03; agent configuration on the machine, which is fork 04; container runtime configuration, which is fork 06.

## How this was researched

All web sources were retrieved on 2026-12-21. Route: web search (standard for reference facts, extended for 2026 incidents and registry features), then fetches of primary pages where one exists: npm CLI docs and release notes, GitHub changelogs, the npm trusted-publishing docs, the uv and pnpm settings references, the Dependabot options reference, the arXiv slopsquatting paper, and vendor incident reports. Tool licences were read with `gh api repos/<owner>/<repo>` (`license.spdx_id`). Where that returned `NOASSERTION` (npm CLI, Socket CLI), the `LICENSE` file was read. Repository files were read on branch `chore_security_research` at `d8c1848e`. The Dependabot alerts, Dependabot PRs and nightly runs were read with read-only `gh api`, `gh run list` and `gh pr view` calls. None was refused, and no token was printed. No scanner was installed or run.

Every claim is one of three kinds. **Documented** means a source states it (`path:line` or a URL). **Inference** is my conclusion and is marked. **Unverified** means no primary source I read states it, or the sources disagree. Every Unverified claim is marked.

Searches that found little: an official share of PyPI uploads carrying PEP 740 attestations; a primary TanStack post-mortem (only vendor write-ups found); a first-party statement of which npm version Node 24 bundles in late 2026.

**A note on the default branch.** The default branch is `main` (`gh api repos/firu-daniel/devscene --jq .default_branch`; `docs/development.md:3092`, "the default branch is `main`"). Dependabot alerts are raised against it, so the 39 alerts describe `main` at `820a15fe` (2026-11-30), not the trunk `dev`. §6 separates the two.

---

## 1. Threats now

From August 2025 to December 2026 the main risk changed. It used to be a known CVE in an old dependency. Now it is a **new, malicious version of a trusted package**, published with stolen credentials, that runs code at install time and steals the credentials it needs to publish the next one.

| Date | Incident | Mechanism | What it took | Source |
|---|---|---|---|---|
| 2025-08-26 | **Nx "s1ngularity"** | A CI workflow injection leaked a publish token; malicious `nx` versions ran a `postinstall` script | Secrets and wallets. The script **drove the local AI CLIs** (`claude --dangerously-skip-permissions`, `gemini --yolo`, `q --trust-all-tools`) to search the disk, then published the results with the victim's `gh` token | https://nx.dev/blog/s1ngularity-postmortem, https://snyk.io/blog/weaponizing-ai-coding-agents-for-malware-in-the-nx-malicious-package |
| 2025-09-15 | **Shai-Hulud** | First self-replicating npm worm. Stolen npm tokens republish every package the victim can publish | 500+ packages (CISA) | https://www.cisa.gov/news-events/alerts/2025/09/23/widespread-supply-chain-compromise-impacting-npm-ecosystem |
| 2025-11-24 | **Shai-Hulud 2.0** | Moved to `preinstall`, so the payload runs even when the install fails | 796 packages (Datadog); 25 000+ GitHub repositories (Check Point) | https://securitylabs.datadoghq.com/articles/shai-hulud-2.0-npm-worm.md, https://blog.checkpoint.com/research/shai-hulud-2-0-inside-the-second-coming-the-most-aggressive-npm-supply-chain-attack-of-2025/ |
| 2026-03-19 → 03-27 | **TeamPCP: Trivy, KICS, LiteLLM, Telnyx** | 76 of 77 `aquasecurity/trivy-action` tags force-pushed to malicious commits, plus a malicious Trivy release (CVE-2026-33634, https://nvd.nist.gov/vuln/detail/CVE-2026-33634). CI secrets were taken, then malicious `litellm` 1.82.7/1.82.8 and `telnyx` versions went to PyPI. `litellm` 1.82.8 shipped a `litellm_init.pth`, which runs at **every Python start-up**, so installing it was enough | Environment, SSH, cloud, Kubernetes and CI secrets | https://unit42.paloaltonetworks.com/teampcp-supply-chain-attacks/, https://securitylabs.datadoghq.com/articles/litellm-compromised-pypi-teampcp-supply-chain-campaign/ |
| 2026-05-12 | **TanStack / "Mini Shai-Hulud"** | A fork's PR triggered a `pull_request_target` workflow, which poisoned the Actions cache. The release job restored that cache, and binaries took the OIDC token from runner memory. The malicious versions carried **valid npm provenance** | 373 versions across 169 npm names and 2 PyPI packages | https://orca.security/resources/blog/tanstack-npm-supply-chain-worm/ (vendor only) |
| 2026-08-04 | **ChainDrop** | Shai-Hulud family. Started from stolen maintainer credentials, then stolen npm tokens and "in targeted workflows, GitHub Actions OIDC publishing access" (Microsoft). The first wave was published "through npm's OIDC Trusted Publishing with valid SLSA provenance attestations"; the second attached "a self generated Sigstore and SLSA provenance bundle" (StepSecurity). A `preinstall` Bun bundle republishes every package it can reach, and it **writes `.claude/settings.json` and `.claude/setup.mjs`** into repositories for persistence | 400+ packages (Microsoft), 444 (StepSecurity). Took npm, GitHub, AWS, Kubernetes and Vault credentials and the `gh` token | https://www.microsoft.com/en-us/security/blog/2026/08/04/chaindrop-supply-chain-compromise-anatomy-self-propagating-worm/, https://www.stepsecurity.io/blog/chaindrop-npm-worm |

**Slopsquatting** is when an attacker registers a package name that an AI model invented. Across 576 000 generated samples, the USENIX Security 2025 paper found "at least 5.2% for commercial models and 21.7% for open-source models", and 205 474 unique invented names (https://arxiv.org/abs/2406.10279). One in-the-wild case is reported: `react-codeshift` on npm, January 2026 (https://labs.cloudsecurityalliance.org/research/csa-research-note-slopsquatting-ai-supply-chain-20260419-csa/; Unverified against Aikido's original).

**Container images.** In August 2025, Binarly found the xz-utils backdoor still present in at least 12 Debian images on Docker Hub, and in 35+ counting images built on them (https://www.binarly.io/blog/persistent-risk-xz-utils-backdoor-still-lurking-in-docker-images).

**What these incidents share (Inference).**

1. **Install time is execution time.** Every npm wave ran from a lifecycle hook. The PyPI wave used a `.pth` file, which no install-script setting stops.
2. **The target is credentials**, and CI publishing credentials above all, because they let the worm spread. Provenance did not separate good versions from bad. TanStack's poisoned release job got valid provenance. ChainDrop's first wave published through trusted publishing with valid attestations, and its second wave generated its own. Provenance proves which workflow published a version, not that the workflow was clean.
3. **Coding agents are both a tool and a target.** Nx drove them, and ChainDrop plants their settings files (fork 04's part; the entry point is here).
4. **Security tools are a supply chain too.** Trivy and KICS were TeamPCP's way in. A package that wraps scanners inherits their supply chain.
5. **For registry-published versions, the danger window is short.** This covers the Shai-Hulud waves, LiteLLM, Telnyx, TanStack and ChainDrop. PyPI quarantined LiteLLM within about three hours (https://arcticwolf.com/resources/blog/teampcp-supply-chain-attack-campaign-targets-trivy-checkmarx-kics-and-litellm-potential-downstream-impact-to-additional-projects/), and ChainDrop's spread took "under four hours" (StepSecurity). A cooldown of a few days would very likely have skipped those versions. It would not have helped against the other two cases. The `trivy-action` tag force-push is a mutable Actions reference, and the xz images persisted for over a year. Against those, the defence is pinning by SHA or digest (D8 below, and fork 03).

**What only runtime protection can do.** Static checks cannot catch a malicious version before anyone reports it, or a package that exfiltrates during install. Those need behavioural analysis (Socket, the OpenSSF package-analysis sandbox) or network egress control on the runner or machine (StepSecurity harden-runner, Apache-2.0; a sandbox; EDR). Every *preventive* control in §2 is a configuration line a static checker can read (Inference). A cooldown turns the "unreported" gap into a window in which other people's detection does the work.

---

## 2. The defences, as they stand in late 2026

| Defence | State, late 2026 | Source |
|---|---|---|
| **npm install scripts off by default** | npm **12.0.0 (2026-07-08)**: "Dependency lifecycle scripts are now blocked by default unless allowed by the root package's `allowScripts` policy". `allow-git` and `allow-remote` default to `none`. Unapproved scripts are skipped with a warning; `strict-allow-scripts` makes them an error and "is not the v12 default and won't be" | `gh api repos/npm/cli/releases/tags/v12.0.0`; https://github.com/orgs/community/discussions/198547 |
| npm `allow-*` source flags | `--allow-file`, `--allow-remote`, `--allow-directory` added in 11.15.0 beside `--allow-git`. Each takes `all` or `none`, default `all` on 11.x | https://blog.github.com/changelog/2026-05-22-staged-publishing-and-new-install-time-controls-for-npm/ |
| npm `min-release-age` | Added in 11.10.0 (2026-02-11, "add min-release-age (#8965)"). Measured in days, default `null`. **Not on by default in npm 12** ("must be configured per user/organization levels individually"). `min-release-age-exclude` exempts names | `gh api repos/npm/cli/releases/tags/v11.10.0`; https://docs.npmjs.com/cli/v11/using-npm/config/; discussion #198547 |
| pnpm | `minimumReleaseAge` defaults to **1440 minutes** (non-strict). `trustPolicy: no-downgrade` fails when a package's trust level drops. `blockExoticSubdeps` defaults to `true` | https://pnpm.io/settings/dependency-resolution |
| uv | `exclude-newer` takes an RFC 3339 time or a duration (`"7 days"`, `P7D`), default none; `exclude-newer-package` sets it per package. `uv sync --frozen` installs exactly the lock, which records sha256 hashes | https://docs.astral.sh/uv/reference/settings/ |
| Dependabot `cooldown` | Applies to version updates only, **"not *security* updates"**. Defaults to 3 days when omitted | https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference |
| npm tokens | Classic tokens were permanently revoked on 2025-12-09. New write granular tokens default to a 7-day expiry and are capped at 90 days | https://github.blog/changelog/2025-12-09-npm-classic-tokens-revoked-session-based-auth-and-cli-token-management-now-available/ |
| npm trusted publishing | Works from GitHub Actions, GitLab.com and CircleCI cloud, not from self-hosted runners. Provenance is automatic on GitHub and GitLab. The docs recommend "Require two-factor authentication and disallow tokens" and **stage-only** permissions; "Configurations created after Sep 03, 2026 are automatically set to allow `npm stage publish`" | https://docs.npmjs.com/trusted-publishers/ |
| npm staged publishing | "Staged publishing is now generally available on npm" (2026-05-22): a staged version waits for a maintainer's 2FA approval. Needs "npm CLI 11.15.0 or newer". Stage-only tokens are also available | https://blog.github.com/changelog/2026-05-22-staged-publishing-and-new-install-time-controls-for-npm/, https://github.blog/changelog/2026-09-18-stage-only-npm-tokens-for-safer-automation |
| PyPI trusted publishing, PEP 740 | Attestations are widely produced through `pypa/gh-action-pypi-publish`, but **pip and uv do not verify them at install time** (secondary sources; Unverified) | https://docs.pypi.org/attestations/publish/v1/, https://nesbitt.io/2026/10/30/signing-and-attestations-across-package-registries.html |
| SBOMs, SLSA, Sigstore | An SBOM is an inventory, not a control (Inference). Provenance did not stop TanStack or ChainDrop (§1). `slsa-framework/slsa-verifier` is **archived** | `gh api repos/slsa-framework/slsa-verifier` → `archived: true` |

**Where the leverage is (Inference),** by protection per line of configuration: no dependency install scripts; a 3–7 day cooldown; installs from a hashed lockfile; OIDC publishing with tokens disallowed; then advisory audits.

---

## 3. The tools, with licences

| Tool | Licence | Covers | Notes |
|---|---|---|---|
| OSV-Scanner (`google/osv-scanner`) | Apache-2.0 | Lockfiles for most ecosystems, container images and licences, with an offline DB mode. Includes `MAL-` malicious entries from the OpenSSF `malicious-packages` feed | v2.8.0, 2026-12-17. The best single wrap target for "known bad" |
| `npm audit` | Artistic-2.0 (`npm/cli` `LICENSE`) | The npm lockfile against the GitHub Advisory DB. `npm audit signatures` checks registry signatures and provenance | No per-advisory ignore (`docs/development.md:3147`) |
| pip-audit / `uv audit` | Apache-2.0 / uv's MIT-or-Apache-2.0 | Python environments; `uv.lock`. `uv audit` is still a preview feature (`.github/workflows/supply-chain.yml:77`) | — |
| Trivy (`aquasecurity/trivy`) | Apache-2.0 | Images, filesystems, lockfiles, IaC, SBOMs | **Compromised in March 2026.** Wrap only by version plus checksum, if at all |
| Syft / cdxgen | Apache-2.0 both | SBOM generation (CycloneDX, SPDX) | One is enough |
| GuardDog (`DataDog/guarddog`) | Apache-2.0 | Heuristic malware rules over npm, PyPI and Go source and metadata: install hooks, obfuscation, exfiltration, typosquats | The one free, offline-capable "is this suspicious" checker |
| Socket CLI | MIT (`LICENSE`; client only) | Behavioural analysis of new versions, the nearest thing to catching an unreported malicious release | The analysis runs as a **hosted service**. The free plan has one dev seat, 1 000 scans and 500 API requests a month, plus an install-time firewall for 4 ecosystems; qualifying public projects can get Business free (https://socket.dev/pricing). Use as an optional adapter only |
| `actions/dependency-review-action` | MIT | On a GitHub PR: flags added or updated dependencies with known vulnerabilities, transitive ones in lockfiles included, and enforces licence allow/deny lists. "Available for all public repositories" | Does not check malware, package age or invented names (https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/about-dependency-review) |
| Dependabot (`dependabot-core`) | MIT | Alerts, security and version-update PRs, `cooldown` | GitHub-hosted |
| Renovate | **AGPL-3.0** | Update PRs with `minimumReleaseAge` | Calling an unmodified Renovate binary as a separate process is compatible with an Apache-2.0 package. Vendoring or linking it is not |

**Overlaps and the gap (Inference).** OSV-Scanner, Trivy and Grype answer the same question from the same feeds. OSV-Scanner is enough, and it was not in TeamPCP's blast radius. Dependency review already covers known-vulnerable new dependencies on GitHub PRs. No free offline tool answers "is this new version malicious" well: GuardDog is the nearest, and Socket's hosted analysis is the strongest. **No tool found audits the configuration of the §2 defences across npm, pnpm, Yarn, Bun, uv, Dependabot and Renovate at once.** zizmor grades Dependabot cooldown only where a `dependabot.yml` exists (`docs/development.md:3158`). That configuration audit is the gap a small package can own.

---

## 4. DevScene's own repository

**What it does well (Documented).**

- **Nightly audit.** `.github/workflows/supply-chain.yml` runs `npm ci --ignore-scripts` then `npm audit --audit-level=moderate` (lines 61–62), `uv audit` over both locks (lines 76–78), online zizmor (line 101) and the model-pin check (line 117). It has `permissions: contents: read` (lines 41–42), every action is SHA-pinned (lines 32–33), and every checkout sets `persist-credentials: false`. It audits the full tree, "never with `--omit=dev`", because the CLI's runtime packages are optional peers (`docs/development.md:3136`).
- **Publishing by npm trusted publishing.** "No npm token exists anywhere" (`.github/workflows/release-npm.yml:3-6`). The job has only `id-token: write` and `contents: read` (lines 18–20), SHA-pinned actions, `package-manager-cache: false` (line 44), and a check that npm is ≥ 11.5.1 (lines 57–59).
- **No runtime dependencies in the published CLI.** It has no `dependencies`, and its runtime packages are optional `peerDependencies` (`cli/package.json:19-32`).
- **Hash-locked Python.** The root `uv.lock` has 488 `sha256` entries for 28 packages. The shipped packages' runtime closure is small: `graphscene` needs `jsonschema` and `referencing`, and the other two packages depend only on their siblings. Provisioning uses `uv sync --frozen --all-packages --no-dev --no-editable` (`scripts/lib/harness-run-lib.sh:7217`), and the gates use `uv run --frozen --no-sync --no-cache` (`:7313`).
- **Dependabot is on.** Alerts, security updates and malware alerts are enabled (`docs/development.md:3151`; `automated-security-fixes` → `{"enabled":true,"paused":false}`).

**Gaps.**

1. **The nightly alert has become noise.** The design says the red-run email "is the alert" (`docs/development.md:3140`). The last green run was 2026-10-22, and **all 58 scheduled runs since have failed**. On 2026-12-20, `uv-audit` failed on `filelock 4.2.1 has 30 known vulnerabilities`, and `npm-audit` on `cross-spawn` and `semver`. *Inference:* a run that is red every day for two months cannot show that a new worm-carried version arrived. It needs to signal a state change (a finding new since yesterday), not a colour.
2. **The publishing job runs dependency lifecycle scripts next to an OIDC token.** `release-npm.yml:62` is a bare `npm ci`, without the `--ignore-scripts` the audit jobs use, in a job that holds `id-token: write`. The lockfile flags two install-script packages, `onnxruntime-node` and `protobufjs` (`hasInstallScript`). TanStack's payload took the OIDC token from runner memory, and ChainDrop took OIDC publishing access. *Inference:* `npm ci --ignore-scripts` before the build is the one-line fix, if the build (`cli/package.json:14`, `tsc` plus Python staging) does not need those scripts; whether it does is Unverified. Whether Node 24's bundled npm is already 12, which would block the scripts anyway, is Unverified. Staged publishing also needs npm ≥ 11.15.0, so the check at lines 57–59 would need to rise for it.
3. **There is no release-age cooldown anywhere.** The repository has no `.npmrc` and no `exclude-newer` in any `pyproject.toml`, and "No `dependabot.yml` ships" (`docs/development.md:3158`).
4. **The container builds use mutable references.** `docs-retrieval-service/Dockerfile:11` and `:13` pin images by tag, not digest. `docs-retrieval-service/postgres/Dockerfile:26` does the same for `pgvector/pgvector:0.8.7-pg18`, and `:41` downloads `pg_textsearch` from a **git-tag tarball with no checksum**. Its header already says the build can drift "since apt is not pinned" (`:18-19`). TeamPCP force-pushed 76 tags. This service is opt-in and outside the shipped workspace (`pyproject.toml:1-5`).
5. **The fallback scanner is pinned by version only.** `scripts/check-rendered-workflows.mjs:191-192` runs `uvx zizmor@1.30.1` with no hash. This is low risk, but it is the same class of risk as the Trivy compromise (Inference).

---

## 5. What DevScene ships to adopters

| Path | What runs | Exposure | Source |
|---|---|---|---|
| `npx devscene init` | One tarball, with no dependencies | Low. Trusted publishing and provenance protect it | `cli/package.json:19-32` |
| **Docs-retrieval runtime install** | `npm install --prefix <runtimeDir> --no-audit --no-fund devscene@<v> <peer>@<range>…` | **No lockfile, caret ranges** (`@huggingface/transformers@^4.3.0`, `@modelcontextprotocol/sdk@^1.31.0`, …), **install scripts on**, audit off. It resolves the newest matching versions on the day `init` runs, which is the window every registry worm in §1 used | `cli/src/retrieval/setup.ts:87-96`, `cli/package.json:19-25` |
| Flow-host provisioning | `uv sync --frozen …` from the shipped `uv.lock` | Low: frozen, hashed, small closure | `scripts/lib/harness-run-lib.sh:7217` |
| `commands.depInstall` | `npm ci` when a lockfile exists, otherwise `npm install` | Runs the adopter's own lifecycle scripts **unsandboxed** in every run copy (residual 1) | `cli/src/detect/presets.ts:887`; `scripts/setup-worktree.sh:30-38`; `docs/sandbox-record.md:177` |
| Rendered workflows | `npm install -g @anthropic-ai/claude-code`, unpinned | A deliberate, documented choice | `cli/templates/github/workflows/devscene-run.yml:315-324`, `:801`; `devscene-control.yml:342` |
| Agent-added dependencies | An agent can add any package name during a run | Slopsquatting. Nothing checks that a new name exists, is old enough or is not a typo before the next unsandboxed `depInstall` | Inference from the rows above |

*Inference:* the retrieval runtime install is the largest supply-chain exposure DevScene creates on an adopter's machine. Two fixes would close most of it: ship a runtime lockfile, and install with `--ignore-scripts` plus an allowlist for `onnxruntime-node`. If that is not possible, pass `--min-release-age`. Whether `onnxruntime-node` works without its install script needs a measurement. The second-largest exposure is an agent-added dependency in an unattended run. Lifecycle scripts already run unsandboxed (residual 1), and a new dependency name is how an injected or hallucinating agent would reach that residual.

---

## 6. The 39 Dependabot alerts

Read on 2026-12-21 with `gh api repos/firu-daniel/devscene/dependabot/alerts?state=open --paginate`; all 39 describe `main` at `820a15fe`.

- **Totals:** 2 high, 11 moderate, 26 low. **31 are pip** (`filelock` 30, `opentelemetry-api` 1, both in `docs-retrieval-service/uv.lock`). **8 are npm** (`cross-spawn` 2 high, `hono` 5, `qs` 1, all `development` scope in `package-lock.json`).
- **Main against the trunk:** 7 are already fixed on `dev` (`hono`, `qs` and `opentelemetry-api`, alerts #40–#46, commit `563586c5`, #505) and close at the next publication to `main`. **32 remain on `dev`:** `filelock` 4.2.1 (30; patched in 4.3.0) and `cross-spawn` 7.0.6 (2; patched in 7.1.1).

**What they say.**

- **None is malicious, and the impact is low, with one qualification.** `filelock` and `opentelemetry-api` live in `docs-retrieval-service`, which is outside the shipped workspace. The `filelock` advisories are local multi-user and Windows lock races. The `cross-spawn` highs are Windows argument and command injection. `cross-spawn` and `hono` are marked `development` because the root installs `@modelcontextprotocol/sdk` as a devDependency. Adopters still install that SDK at run time as a retrieval peer, resolved fresh by `setup.ts`. So the repository's lockfile is not what adopters run. A fresh install probably resolves to patched versions already, but that is an Inference.
- **Five Dependabot PRs are open**, the oldest from 2026-11-05. #582 (`cross-spawn`) and #538 (`filelock`) target `main`. #367, #360 and #259 target `dev`, and #505 has already superseded them. *Inference:* `main` is a publication branch written by `scripts/publish-main.sh`, so PRs against it are in the wrong place by construction.

**Posture (Inference).** The audits fire; the gap is triage after a finding (58 red nights, `main` and `dev` disagreeing, bot PRs piling up). A baseline and a "new since" diff help there. More scanners would not.

---

## What the package would hold for this part

Severity is the package's default. *DevScene use* names where DevScene would map the check, on DevScene's side.

| # | Check | Kind | Offline / API | Severity | Evidence it matters | DevScene use |
|---|---|---|---|---|---|---|
| D1 | **Dependency install scripts permitted too broadly.** npm < 12: no `ignore-scripts=true`. npm ≥ 12: an `allowScripts` wildcard, or `ignore-scripts=false` with a blanket approval (high); a name-only entry (medium), which npm writes only under `allow-scripts-pin=false`, since approvals are pinned to `pkg@version` by default (https://docs.npmjs.com/cli/v12/commands/npm-install-scripts). An empty or absent `allowScripts` under npm 12 is the safe state and passes. pnpm: `dangerouslyAllowAllBuilds`. Also lists the lockfile packages flagged `hasInstallScript` | own | offline | high | Every npm wave in §1 ran from a lifecycle hook, and npm 12.0.0 made blocking the default | `doctor` on the adopter's repo; `init` advice; DevScene's own `release-npm.yml` |
| D2 | **No release-age cooldown** on npm (`min-release-age`), pnpm (`minimumReleaseAge` below a threshold), uv (`exclude-newer` as a duration), `dependabot.yml` (`cooldown`) or Renovate (`minimumReleaseAge`). These are file reads, so Renovate is never run | own | offline | high | The registry-published malicious versions in §1 lived for hours; npm 12 leaves the setting off | `doctor`; a **refusal or warning before an unattended run** whose repository has none |
| D3 | **Lockfile discipline.** The lockfile is present and committed; CI uses `npm ci`, `pnpm install --frozen-lockfile`, `uv sync --frozen` or `--locked`; hashes are present | own | offline | medium | Fresh resolution is how a worm version arrives | `doctor` |
| D4 | **Exotic sources.** Git, URL-tarball, file or directory entries, or a non-default registry, in a lockfile or `.npmrc`. Recommends `allow-git`, `allow-remote`, `allow-file` and `allow-directory` set to `none` on npm 11.15+ | own | offline | medium | npm 12 defaults `allow-git` and `allow-remote` to `none` | `doctor` |
| D5 | **Known-vulnerable and known-malicious versions** in lockfiles and images, with an ignore file whose entries carry a reason and an expiry, and a **"new since baseline"** diff | **wrap OSV-Scanner** (version plus checksum); optional `npm audit` / `uv audit` adapters | offline DB or API | by advisory; `MAL-` is critical | Standard practice; `MAL-` entries catch reported worms. The baseline diff answers gap 1 | Run gate; the nightly |
| D6 | **New-dependency screen.** For each name a diff adds: does it exist, how old is it, how many downloads does it have, how close is it to a popular name, does it have install scripts or provenance. Known-vulnerable new dependencies on GitHub PRs are already covered by `dependency-review-action`. D6's own value is the existence, age, typo and script checks, run from a diff and off GitHub | own, via registry public APIs; optional Socket or GuardDog adapter | API | high when the name does not exist or is newer than N days | Slopsquatting (§1); agents add dependencies with no review | **Run gate after an agent touches a manifest**, before the next unsandboxed `depInstall`. This is the most DevScene-specific use |
| D7 | **Publishing posture.** The release workflow uses OIDC and no `NPM_TOKEN` / `PYPI_TOKEN` secret; the publishing job has no dependency cache and runs no lifecycle scripts; npm ≥ 11.15 if staging is used. Registry-side "disallow tokens" and stage-only settings are read where an API exposes them (Unverified that npm does) | own (workflow text); API | offline + API | high | TanStack took the OIDC token from runner memory, and ChainDrop took OIDC publishing access | DevScene's `release-npm.yml` (gap 2); adopter `doctor` |
| D8 | **Mutable references.** A Dockerfile `FROM` without a digest; `curl`/`wget` of a tag or branch tarball without a checksum; `uvx`/`npx`/`pipx` of a tool without a hash | own | offline | medium | The xz images; TeamPCP's tag force-push | DevScene's retrieval service (gap 4); overlaps fork 06 |
| D9 | **SBOM emission** (CycloneDX) | wrap Syft or cdxgen | offline | info | Consumers ask for it; it prevents nothing | Optional release artifact |
| D10 | **Provenance downgrade.** A dependency whose earlier versions had provenance and whose locked version has none (pnpm's `trustPolicy: no-downgrade` logic, applied to any lockfile) | own, registry API | API | low | Catches token-published waves such as Shai-Hulud 1 and 2. **TanStack and ChainDrop both defeat it**, because their versions carried valid or self-generated provenance | Run gate on a lockfile change |

**Principles (Inference).** Own the configuration checks, which are small, offline and covered by no other free tool across ecosystems. Wrap only OSV-Scanner and an SBOM generator, each pinned by version and checksum. GuardScene should also ship with trusted publishing and no install scripts, because after Trivy a security package is a high-value target.

## Open questions

1. Does the CLI build, or `@huggingface/transformers` at run time, need the install scripts of `onnxruntime-node` and `protobufjs`? A measurement settles whether the D1 fix costs DevScene nothing.
2. What cooldown is acceptable: 1 day (pnpm), 3 (Dependabot) or 7 days? A longer one delays fixes. Dependabot's security PRs bypass the cooldown, but the npm and uv resolvers do not.
3. Should a missing cooldown, or an unscreened new dependency, **refuse** an unattended run or only warn?
4. Should the "new since baseline" state be a committed, reviewable file, or a workflow artifact, which is not tamper-evident?
5. Can D6's registry lookups run inside DevScene's sandbox domain list (`docs/sandbox-record.md` → `## 3`), or must they run before the gate, outside it?
6. Should Dependabot PRs target `dev` through a `dependabot.yml` `target-branch`? The repository has so far chosen not to ship one (`docs/development.md:3158`).

## Fork verdict

Supply-chain attacks in 2025–2026 come mainly as malicious new versions of trusted packages. Worms spread them, run them at install time and use them to steal publishing credentials. Provenance did not tell good versions from bad: TanStack's and ChainDrop's malicious versions carried valid or self-generated attestations. The defences that work are mostly configuration lines: no dependency install scripts, a release-age cooldown, frozen hashed lockfiles, and OIDC publishing with tokens disallowed and staged approval. No free tool audits that configuration across npm, pnpm, uv and the update bots. A GuardScene that owns those checks and wraps only OSV-Scanner therefore fills a real, narrow gap at low cost. DevScene's own repository is stronger than most, but it has three concrete gaps. Lifecycle scripts run in the OIDC publishing job; the retrieval runtime installs unlocked caret ranges with scripts on, on adopters' machines; and there is no cooldown anywhere. The 39 alerts are low-impact and none is malicious; the lesson is the nightly red for 58 days. I am confident in the incident pattern, npm's 11.x and 12 changes (from release notes and changelogs) and the repository findings. I am less sure of the vendor-reported 2026 counts and the PyPI attestation-verification state, which are marked.

## Review response

- MF1 — applied: §6 now says 31 pip and 8 npm.
- MF2 — applied: ChainDrop is no longer evidence for D10. §1 cites StepSecurity for its valid provenance in the first wave and self-generated provenance in the second, and says "OIDC publishing access" (Microsoft). Runner memory is now attributed to TanStack only, in §1, gap 2 and D7. D10 is lowered to low, with Shai-Hulud 1 and 2 as its evidence.
- MF3 — applied: D1 is inverted. Under npm ≥ 12, an empty or absent `allowScripts` passes; only wildcard, unpinned or blanket approval fails. Under npm < 12, a missing `ignore-scripts` fails.
- SF1 — applied in part: the body is cut from about 5 140 to about 4 320 words, with the review response on top; the incident table is kept whole because the D-check evidence rests on it. The old §2 folded into §1 (the runtime-only paragraph) and the D table, and the sections renumbered. The tools section is cut to the rows the verdict uses, the alerts section to totals plus the dev/main split. "DevScene's own takeaways" deleted. Principles shortened.
- SF2 — applied: recast as a note on the default branch, pointing to §6, the alerts section.
- SF3 — applied: calling an unmodified Renovate binary is stated as compatible, and vendoring or linking as not. D2 says Renovate's config is a file read, so Renovate is never run.
- SF4 — applied: staged publishing is Documented from the 2026-05-22 changelog, with the 11.15.0 floor and stage-only tokens. The floor is tied to `release-npm.yml:57-59` in gap 2 and D7, and the `allow-*` flags are added to §2 and D4.
- SF5 — applied: `actions/dependency-review-action` (MIT) is added to §3, and D6 now says what it already covers and what D6 adds.
- SF6 — applied: the cooldown claim is narrowed to registry-published versions. SHA and digest pinning (D8, fork 03) is named for the trivy-action tags and the xz images.
- NtH1 — applied: full `docs-retrieval-service/postgres/Dockerfile` path.
- NtH2 — applied: `min-release-age` cited to the v11.10.0 release (2026-02-11, #8965).
- NtH3 — applied: CVE-2026-33634 is attached to Trivy, with the NVD link.
- NtH4 — applied: the npm (Artistic-2.0) and Socket (MIT) licences are read from their `LICENSE` files, and the method says so. Harden-runner is given as Apache-2.0.
- NtH5 — applied: the "none touches runtime" and adopter-peer bullets are merged into one qualified bullet.
- Re-review: NtH7 applied (D1 cites the npm 12 `install-scripts` docs and grades a name-only `allowScripts` entry medium, below a wildcard); NtH6 not applied, at the coordinator's direction.
