# Review — 05-dependencies-and-supply-chain.md
verdict: FAIL
Checks run 2026-12-21: 24 repository citations checked; 6 read-only `gh api` GET reads (default branch, Dependabot alerts, supply-chain runs, open PRs, automated-security-fixes, npm/cli releases v11.10.0 and v12.0.0) plus licence reads for 12 tool repositories; 13 web fetches, 4 web searches (standard).

## Must Fix

MF1. §7: "32 are pip, 7 npm" is wrong.
Evidence: `gh api 'repos/firu-daniel/devscene/dependabot/alerts?state=open&per_page=100' --paginate` gives 39 alerts: pip 31 (`filelock` 30, `opentelemetry-api` 1) and npm 8 (`cross-spawn` 2, `hono` 5, `qs` 1). The file's own table adds up to 31/8.
Change: write "31 are pip, 8 npm". The other figures hold: 2 high, 11 moderate, 26 low; 7 fixed on `dev` (alerts #40–#46, `563586c5`); 32 left.

MF2. D10's evidence is contradicted by the source on ChainDrop, and gap 2 overstates how ChainDrop got the token.
Evidence: https://www.stepsecurity.io/blog/chaindrop-npm-worm says the first wave was published "through npm's OIDC Trusted Publishing with valid SLSA provenance attestations", and the second wave attached "a self generated Sigstore and SLSA provenance bundle". The Microsoft quote the file uses ("no corresponding source-code commit…") is about tarballs, not about missing provenance. Microsoft says only "in targeted workflows, GitHub Actions OIDC publishing access"; no source checked says the token was taken from runner memory. The Orca report says that for TanStack only.
Change: drop ChainDrop as evidence for D10. Restate D10's evidence as token-published waves (Shai-Hulud 1 and 2), and note that both TanStack and ChainDrop defeat a provenance check. Consider lowering D10 to low. In gap 2 and §1 item 2, say "took OIDC publishing access" for ChainDrop, and cite StepSecurity for its valid provenance. That source is stronger than the vendor-only Orca citation for TanStack.

MF3. D1 flags npm 12 "with an empty … `allowScripts`" as high, but under npm 12 an empty or absent policy is the safe state.
Evidence: `gh api repos/npm/cli/releases/tags/v12.0.0` says "Dependency lifecycle scripts are now blocked by default unless allowed by the root package's `allowScripts` policy". So with an empty policy no scripts run.
Change: under npm ≥ 12, flag only a wildcard or over-broad `allowScripts`, or `ignore-scripts=false` with blanket approval. Under npm < 12, flag a missing `ignore-scripts`. As written, the check would fire high on the most locked-down configuration.

## Should Fix

SF1. The file is 5,145 words (`wc -w`), against a target of 2,000–4,000.
Change: cut about 1,300 words, as follows:
- Fold §2's table into the D-check table (each row already maps to D1–D8), keeping only the runtime-only row.
- Cut §4 to the rows the verdict uses (OSV-Scanner, npm audit, pip-audit/uv audit, Trivy, Syft/cdxgen, GuardDog, Socket, Dependabot, Renovate, plus dependency-review-action, SF5). Drop cdxgen/sbom-tool duplication, npq, vet, cosign, Scorecard and zizmor, which fork 03 owns.
- Cut §7's per-package table to one line of totals and one of the dev/main split.
- Delete "DevScene's own takeaways", which repeats §5 gaps 2–5 and §6.
- Shorten "Principles" to two sentences.

SF2. "A correction to the brief" corrects something the brief does not say, and it points to the wrong section.
Evidence: `_brief.md:44,48` says only "on the default branch". Nowhere does it call `dev` the default branch. Line 13 says "Section 6 separates the two", but the alerts are §7.
Change: recast it as a note ("the default branch is `main`, so the alerts describe `main` at `820a15fe`, not the trunk"), and point to §7.

SF3. Renovate: "wrapping or vendoring it would bring AGPL obligations", and "Do not wrap Renovate" overstate the case.
Evidence: `gh api repos/renovatebot/renovate` → `AGPL-3.0`. AGPL reaches code that links or vendors it, or a modified version offered over a network. Running an unmodified Renovate as a separate process from an Apache-2.0 package (`LICENSE`, `cli/package.json:5`) does not, and `_review_brief.md` §5 asks the fork to tell these apart.
Change: say that calling the binary is compatible and vendoring or linking is not. Keep the recommendation on grounds of need (only D2 reads Renovate's config, which is a file read), not licence.

SF4. Staged publishing is marked Unverified and cited to a blog, but a primary source exists.
Evidence: https://blog.github.com/changelog/2026-05-22-staged-publishing-and-new-install-time-controls-for-npm/ says "Staged publishing is now generally available on npm" (2026-05-22) and needs npm CLI 11.15.0 or later. It also adds `--allow-file`, `--allow-remote` and `--allow-directory` (default `all`). Stage-only tokens: https://github.blog/changelog/2026-09-18-stage-only-npm-tokens-for-safer-automation.
Change: mark the row Documented, cite the changelog, and add the 11.15.0 floor (relevant to `release-npm.yml:57-59`, which checks only ≥ 11.5.1). Use the `allow-*` flags in D4 for npm 11.15–11.x.

SF5. Coverage: GitHub's dependency review (`actions/dependency-review-action`) is missing. It is the free, widely used tool closest to D5 and D6 on a PR diff.
Evidence: `gh api repos/actions/dependency-review-action` → `MIT`, active (pushed 2026-12-17). https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/about-dependency-review: it flags vulnerable added or updated dependencies, including transitive ones in lockfiles, and has licence allow/deny lists. It is "available for all public repositories". It does not check malware, package age or invented names.
Change: add it to §4. In D6, state that it covers known-vulnerable new dependencies on GitHub PRs, so D6's own value is existence, age, typo distance and install scripts, offline from a diff and off GitHub.

SF6. §1 item 5, "A cooldown of a few days would have skipped every malicious version above", is an inference stated more widely than the incidents allow.
Evidence: the same table includes the trivy-action tag force-push (a mutable Actions tag, which no package-manager cooldown covers; Unit 42, https://unit42.paloaltonetworks.com/teampcp-supply-chain-attacks/) and xz images that persisted for over a year (Binarly).
Change: limit the claim to the registry-published versions (Shai-Hulud waves, LiteLLM, Telnyx, TanStack, ChainDrop). Name SHA or digest pinning (D8 and fork 03) as the defence for the other two.

## Nice to Have

NtH1. `postgres/Dockerfile:26`, `:41` and `:18-19` are correct lines, but the path is `docs-retrieval-service/postgres/Dockerfile`. Use the full path.

NtH2. §3 says `min-release-age` exists "since npm 11.10.0", but the cited docs page does not state a version. Cite `gh api repos/npm/cli/releases/tags/v11.10.0` (2026-02-11, "add min-release-age (#8965)").

NtH3. §1 puts CVE-2026-33634 in the LiteLLM/Telnyx row. The CVE is the Trivy ecosystem compromise (NVD https://nvd.nist.gov/vuln/detail/CVE-2026-33634; CISA KEV 2026-03-26), so attach it to Trivy.

NtH4. Licences. `npm/cli` and `SocketDev/socket-cli` both return `spdx_id: NOASSERTION`, so the stated method does not cover them. The files themselves read "The Artistic License 2.0" (npm) and "MIT License" (Socket). Drop the npm Unverified tag and say the `LICENSE` file was read. Also add harden-runner's licence (Apache-2.0), since §2 names it.

NtH5. §7 says "None … touches what the npm package ships at runtime", and the next bullet says adopters install `@modelcontextprotocol/sdk` (the source of `cross-spawn` and `hono`) at run time. Merge the two bullets so the first does not read as unqualified.

Verified as stated:
- Repository, `release-npm.yml`:
  - `release-npm.yml:62` is a bare `npm ci`.
  - Workflow `permissions` `id-token: write` / `contents: read` (lines 18–20), `package-manager-cache: false` (line 44), npm ≥ 11.5.1 check (lines 57–59), "no npm token exists anywhere" (lines 3–6).
- Repository, CLI and retrieval install:
  - `cli/src/retrieval/setup.ts:87-96`: `npm install --prefix … --no-audit --no-fund` with peer ranges; there is no `--ignore-scripts` and no lockfile anywhere in `setUpRuntime`.
  - Caret ranges and optional peers, no `dependencies` (`cli/package.json:19-32`); build line (`cli/package.json:14`).
  - `depInstall` = `npm ci` / `npm install` (`cli/src/detect/presets.ts:887`).
- Repository, lockfiles, sandbox residual and absences:
  - The lockfile's `hasInstallScript` packages are exactly `onnxruntime-node` and `protobufjs`. `cross-spawn` 7.0.6 and `@modelcontextprotocol/sdk` are flagged `dev`.
  - `uv.lock`: 488 `sha256` entries, 28 packages.
  - Residual 1.1, unsandboxed `depInstall`/`build`, is at `docs/sandbox-record.md:177`; `scripts/setup-worktree.sh:30-38` matches.
  - No `.npmrc`, no `exclude-newer` in any `pyproject.toml`, no `.github/dependabot.yml`.
- Repository, `supply-chain.yml`:
  - `npm ci --ignore-scripts` + `npm audit --audit-level=moderate` (lines 61–62), the two `uv audit --preview-features audit-command --frozen` runs (lines 76–78), `permissions: contents: read` (lines 41–42).
  - 4 checkouts, 4 `persist-credentials: false`.
- Repository, `docs/development.md` (lines 3092, 3136, 3140, 3147, 3151, 3158 quoted correctly):
  - "the default branch is `main`" at line 3092.
  - The full-tree audit, the email-is-the-alert design, no per-advisory ignore, alerts on, and "No `dependabot.yml` ships".
- Repository, scripts, Dockerfiles, templates and history:
  - `harness-run-lib.sh:7217` (`uv sync --frozen --all-packages --no-dev --no-editable`) and `:7313` (`uv run --frozen --no-sync --no-cache`).
  - `docs-retrieval-service/Dockerfile:11,13` are tag-pinned.
  - `check-rendered-workflows.mjs:191-192` and `ZIZMOR_VERSION = '1.30.1'`.
  - `pyproject.toml:1-5` excludes `docs-retrieval-service`.
  - The unpinned `npm install -g @anthropic-ai/claude-code` at `devscene-run.yml:801` / `devscene-control.yml:342`, with its rationale at lines 315–324.
  - `563586c5` is not in `origin/main` (`820a15fe`, 2026-11-30); on `main`, `hono` is 4.13.13, `qs` 6.16.0 and `opentelemetry-api` 1.45.1.
- GitHub API:
  - The default branch is `main`.
  - 58 scheduled supply-chain runs have failed since the last success (schedule, 2026-10-22T09:30Z), with no success between them.
  - 5 open Dependabot PRs: #582 and #538 against `main`; #367, #360 and #259 against `dev`, the oldest 2026-11-05.
  - automated-security-fixes `{"enabled":true,"paused":false}`.
- Web, npm:
  - npm 12.0.0 released 2026-07-08, with the lifecycle-script default and `allow-git`/`allow-remote` set to `none`.
  - Discussion #198547: "`strict-allow-scripts` is not the v12 default and won't be", and "the min-release-age must be configured per user/organization levels individually" (maintainer, 2026-07-09).
  - `min-release-age` default `null`, in days.
  - Trusted publishers: providers, no self-hosted runners, "disallow tokens", stage-only, and the Sep 03, 2026 default.
- Web, incidents and research:
  - TanStack (Orca): 2026-05-12, `pull_request_target` → cache poisoning → OIDC token from runner memory, "valid npm provenance attestations", 373 versions / 169 names / 2 PyPI packages.
  - ChainDrop (Microsoft and StepSecurity): 2026-08-04, 400+ and 444 packages, `preinstall` Bun payload, `.claude/settings.json` and `.claude/setup.mjs` written, "in under four hours".
  - TeamPCP (Unit 42): dates 03-19 to 03-27, 76 of 77 tags, LiteLLM 1.82.7/1.82.8 and `litellm_init.pth`, Telnyx.
  - arXiv 2406.10279: the figures and the USENIX Security 2025 venue.
- Web, package managers and Dependabot:
  - uv `exclude-newer` takes RFC 3339 times, friendly durations and ISO 8601 durations (`P7D`), default none, plus `exclude-newer-package`.
  - pnpm: `minimumReleaseAge` 1440 non-strict, `trustPolicy: no-downgrade`, `blockExoticSubdeps` true.
  - Dependabot `cooldown` applies to version updates only, with a default of 3 days.
- Licences: Renovate AGPL-3.0; OSV-Scanner Apache-2.0 (v2.8.0, 2026-12-17); GuardDog, npq and vet Apache-2.0; zizmor MIT; `slsa-verifier` archived.

## Re-review

verdict: PASS
Checks run 2026-12-21: each review-response line checked against the revised file (4 726 words, with the response included); 1 web search (standard), on npm 12 `allowScripts` entry formats.

Resolved as claimed:
- MF1. §6 now gives 31 pip (`filelock` 30, `opentelemetry-api` 1) and 8 npm (`cross-spawn` 2, `hono` 5, `qs` 1). This matches the alerts API read in round 1.
- MF2. §1 cites StepSecurity: ChainDrop's first wave carried valid provenance and its second wave carried self-generated provenance. It quotes Microsoft for "OIDC publishing access". Runner memory is now attributed to TanStack only (§1, gap 2). D10 is low severity, rests on Shai-Hulud 1 and 2, and states that TanStack and ChainDrop defeat it.
- MF3. Under npm ≥ 12, D1 passes an empty or absent `allowScripts`. It fails a wildcard, a name-only approval, or `ignore-scripts=false` with blanket approval. Under npm < 12 it fails a missing `ignore-scripts=true`.
- SF2. The default-branch item is now a note, and it points to §6, which is the alerts section after the renumbering.
- SF3. Renovate: calling the binary is stated as compatible with an Apache-2.0 package, and vendoring or linking as not. D2 reads Renovate's configuration as a file and never runs Renovate.
- SF4. Staged publishing is Documented from the 2026-05-22 changelog, with the 11.15.0 floor and stage-only tokens. The `allow-*` flags are added to §2 and D4.
- SF5. `actions/dependency-review-action` (MIT) is in §3, and D6 states the split between what it covers and what D6 adds.
- SF6. The cooldown claim is narrowed to registry-published versions. Pinning is named as the defence for the `trivy-action` tags and the xz images.
- NtH1–NtH5 are applied: the full postgres Dockerfile path, the v11.10.0 citation, the CVE attached to Trivy, licences read from the `LICENSE` files with harden-runner as Apache-2.0, and the two §6 bullets merged.

No new factual errors found in the revised material.

## Remaining (all Nice to Have)

NtH6. SF1 is applied in part. The body is still about 4 320 words, against the target of about 2 000 – 4 000.
Change: cut about 350 more words. The Open questions can go down from six to the four that only a measurement or the maintainer can settle, and §5's table rows can be shortened to one clause each.

NtH7. D1's "approves names without a version pin" rests on an npm behaviour the file does not cite.
Evidence: the npm 12 docs (https://docs.npmjs.com/cli/v12/commands/npm-install-scripts) say approvals write pinned `pkg@version` entries by default. Name-only entries come only from `allow-scripts-pin=false`.
Change: cite that page. Grade a name-only entry below a wildcard (medium), since the maintainer opted into it.

Counts: Must Fix 0, Should Fix 0, Nice to Have 2.
