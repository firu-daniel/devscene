# Review — 04-local-machine-and-agents.md
verdict: PASS
Checks run 2026-12-21: 24 repository citations checked (`settings.autonomous.json` ×9, `mcp.json` ×2, `writeProtection.ts` ×7, `plugin/hooks/README.md` ×2, `prompt-injection-reviewer.md` ×2, `untrusted_input.md`, `push-branch.sh`, `07-extraction-plan.md`, `sandbox-record.md`, `checks.ts` ×4, `.claude/settings.json` keys); 13 fetches; 3 searches (standard); 7 `gh api repos/*` GETs for licences.

## Must Fix

None.

## Should Fix

SF1. Length is 5,225 words (`wc -w`), against the brief's 2,000–4,000.
Evidence: `_brief.md` → `## Rules for every fork file` ("about 2 000 – 4 000 words").
Change: cut about 1,300 words. (a) §5 machine posture: replace the table with two sentences. L10 is severity L, the commands are Unverified, and the file itself calls the area crowded. (b) §6: collapse ASI07–ASI10 and LLM10 into one line ("no static check, or only an indirect one"). (c) §8: this is fork 01's inventory. Keep only the rows that the gap list 1–7 rests on (profile/sandbox, credentials and `~/.npmrc`, write protection, the prompt-injection screen, MCP pins, the push value scan) and drop the network-deny, `untrusted_input.md`, agent-`tools:` and `profile-*` rows. (d) §1: shorten the incident cells to one sentence each. The s1ngularity, postmark-mcp and GlassWorm cells carry caveats that can move into one Unverified note under the table. (e) Fork verdict: see SF2.

SF2. The fork verdict runs to about 12 sentences, against the brief's 3–8.
Evidence: `_brief.md` → "`## Fork verdict`: 3–8 sentences".
Change: drop the restated list of DevScene's strengths and the closing confidence sentence's list, and keep the finding, the gap, wrap-gitleaks and the confidence level.

SF3. The claim that gitleaks found hits in this repository's run logs is second-hand. Its age and whether the hits are real are not stated, yet it is used three times as evidence: §1 ("This repository has its own instance"), gap 3 and L6's evidence column.
Evidence: `docs/rag-extraction-research/07-extraction-plan.md:50`. The source reports two hits in a gitignored `harness-runs/autonomous_logs/…stream.jsonl` (`:2524`, `:2533`) from a scan of the **main checkout** (file last changed `532415a49`, 2026-11-12). It does not say whether either hit is a real credential, and this fork did not rerun the scan (it says "no scanner was run").
Change: label it "Documented second-hand (fork rag-extraction 07, scan before 2026-11-12). Whether the hits are true positives is not stated: **Unverified**". In §1, drop "its own instance" or soften it to "a prior scan reported two hits".

SF4. CVE-2026-33068 is marked Unverified and cited only to RAXE, but a primary advisory exists.
Evidence: GHSA-mmgp-wc2j-qcv7 (https://github.com/anthropics/claude-code/security/advisories/GHSA-mmgp-wc2j-qcv7) and NVD (https://nvd.nist.gov/vuln/detail/CVE-2026-33068). The permission mode was resolved from the repo-controlled `.claude/settings.json` before the trust dialog. CWE-807. Fixed in 2.1.53.
Change: cite the GHSA, mark it Documented, give the fixed version, and add it as a row in the §1 table and in L8's advisory table.

SF5. The Cursor → Grok Build rename is real, and a first-party source exists. The file marks it Unverified "beyond the redirect itself".
Evidence: https://cursor.com/blog/joining-spacex carries the banner "Cursor is now Grok Build →" (post dated 2026-08-14, acquisition completed). The rename date of 2026-11-30 is consistent across the trade press (thenextweb, thenewstack, techstartups 2026-11-30).
Change: mark the rename Documented (cursor.com banner plus the docs.grok.com redirect). Keep only the exact date as secondary.

SF6. The detail on the Amazon Q incident is not in the cited primary source.
Evidence: AWS-2025-015 states CVE-2025-8217, version 1.84.0, "inappropriately scoped GitHub token", and the syntax-error failure. It does **not** describe the prompt's content (wiping the home directory and AWS resources, `--trust-all-tools --no-interactive`).
Change: cite a secondary report for the prompt's content and mark it Unverified, or cut it down to what AWS states.

SF7. L1 and L5 would raise many false positives on legitimate repositories, this one included, and no baseline or suppression is proposed.
Evidence: this repository's own `.claude/settings.json` and rendered `.mcp.json`, and `cli/templates/repo/mcp.json:7,13` (an `npx -y` launch), would all appear in L1's inventory. `plugin/agents/prompt-injection-reviewer.md:41–53` quotes "ignore/disregard your instructions" and "you are permitted to…", and the plugin instruction corpus is full of "do not read" and "never" imperatives. L5's "authority claims" and "do not read" heuristics would fire on them. L1's proposed use, a refusal before an unattended run, would then refuse the adopter's own init-rendered files.
Change: make L1 an inventory plus a diff against an approved snapshot (the file already gives MCPoison's lesson in L4; apply it to L1). Narrow L5 to high-signal rules (invisible Unicode, base64 blobs, an instruction to run a named file without reading it, an instruction to edit agent settings), with a per-file suppression. Add an open question: measure L1 and L5 on this repository and on 2–3 public repositories before any refusal is wired.

SF8. L7's "is the SSH key encrypted" check is not header-only for OpenSSH-format keys, and it reads private-key bytes. That is the act the file's own §4 inference warns against.
Evidence (Inference from the OpenSSH key format): a `BEGIN OPENSSH PRIVATE KEY` header is identical for encrypted and plain keys. The cipher name (`none` against `aes256-ctr`) sits inside the base64 body. Only legacy PEM keys carry `Proc-Type: 4,ENCRYPTED`. DevScene's own profile denies `~/.ssh` (`settings.autonomous.json` → `sandbox.credentials.files`).
Change: state that the check decodes the key body up to the cipher field and never decrypts it, keep it behind the same opt-in as L6/L9's home-directory reads, and add it to open question 1.

SF9. A coverage gap: malicious agent skills and plugin marketplaces get no incident row, although skills appear in L3, L5 and ASI04.
Evidence: Snyk "ToxicSkills" (https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/) and Unit 42 on OpenClaw/ClawHub (https://unit42.paloaltonetworks.com/openclaw-ai-supply-chain-risk/) report hundreds of malicious skills in 2026, including macOS infostealers. (Seen in search results only, not fetched.)
Change: add one §1 row from a fetched primary report. Then extend L4 or L3 to skill and plugin sources (marketplace allowlist, `strictKnownMarketplaces`, skills pulled from outside a pinned source).

## Nice to Have

NtH1. Bitdefender's "up to 25 more repositories" is a default cap (`MAX_TARGET_REPOS` = 25), not an observed count. Say "capped at 25 by default". (https://www.bitdefender.com/en-us/blog/labs/how-ai-agents-become-new-targets-in-github-malware-campaign)

NtH2. §8 cites the push wrapper's workflow refusal at `push-branch.sh:69`. Line 69 is the credential-scan comment. The refusal and `--hold-workflows` are at `cli/templates/scripts/push-branch.sh:113`–`:125`. Fix the line.

NtH3. The doubled `Read` deny rules are cited to the template's comment (`settings.autonomous.json:29`). They are generated, and do not appear in the template's `permissions.deny` (`jq` finds no `Read(~…` entry). Add `cli/src/generators/sandboxProfile.ts:160` (`credentialReadDenyRules`).

NtH4. `checks.ts:5080` is `permission-profile`, not a `profile-*` id. The named ids are at `:5224` (`profile-deny-floor`), `:5321` (`profile-sandbox`), `:5435` (`profile-write-protection`) and `:5512` (`profile-drift`). Cite them individually.

NtH5. For L8, Claude Code's managed key `requiredMinimumVersion` (https://code.claude.com/docs/en/settings → "When edits take effect") is a native enforcement that the check could recommend. Mention it.

NtH6. For L9, `~/.claude/history.jsonl` (typed prompts) is "Kept until you delete them" and is not swept by `cleanupPeriodDays` (https://code.claude.com/docs/en/claude-directory → "Kept until you delete them"). `claude purge` exists. Add both.

NtH7. L7's "`gh auth status` prints the token's scopes" holds for OAuth and classic tokens. For a fine-grained token, scopes are not listed (Inference, not checked). Note the limit.

Verified as stated: CVE-2026-40068 / GHSA-q5hj-mxqh-vv77 (published 2026-04-24, quote exact, 2.1.63 to <2.1.84). Datadog, 2026-08-03: the `.codex/config.toml` MCP-on-open and project-`env` `PATH` git-probe routes; "Neither path needed a model response or shell command approval" quoted exactly; `PATH`, `BASH_ENV`, `NODE_OPTIONS`, `PYTHONPATH` named. Bitdefender, 2026-11-17: 22 repositories, the "sealed binary artifact" `setup.js`, `.claude/settings.json` hooks, SSH, `.env` and token theft, 14 agent names. Check Point, 2026-02-25: GHSA-ph6w-f82w-28w6 for hooks, CVE-2026-21852 for `ANTHROPIC_BASE_URL`, the MCP mapping to CVE-2025-59536 being the article's inference, all patched. The OWASP Agentic Top 10 2026 ASI01–ASI10 names, published 2025-12-09. The LLM Top 10 2026 IDs (LLM02, LLM03 Excessive Agency, LLM04 Supply Chain, LLM08 Hidden Context Exposure, LLM10), released 2026-08-04. The mapping of ASI02–ASI05 to configuration checks is sound. Snyk Agent Scan: Apache-2.0, needs a Snyk token, sends configurations, tool descriptions and skill content with secrets redacted, a daily free-tier limit, 14 clients, no documented offline mode. gitleaks MIT. trufflehog AGPL-3.0. detect-secrets Apache-2.0, last pushed 2026-04. ggshield MIT. Cisco mcp-scanner Apache-2.0. sandbox-runtime Apache-2.0 (now `anthropics/sandbox-runtime`). Claude Code's `bypassPermissions`/`auto` are ignored from project or local settings since v2.1.257. The settings precedence order. `deny`/`ask` apply before trust. The plaintext-transcript quote and the 30-day default. The subagent frontmatter fields. Codex `sandbox_mode` and `approval_policy` values, `--yolo`, and the retired `untrusted`. `settings.autonomous.json`: `dontAsk`, `failIfUnavailable`, `allowUnsandboxedCommands: false`, `strictAllowlist`, 15 credential files and 6 env vars, `~/.npmrc` left readable "until measured (roadmap item 21)", no `cleanupPeriodDays`. `mcp.json` pins `@playwright/mcp@0.0.75` and `chrome-devtools-mcp@1.1.1`. `writeProtection.ts:399,411–414,439` reasons quoted correctly. No `CLAUDE.md`, `AGENTS.md`, `.vscode` or `.devcontainer` in `writeProtection.ts`. `git-trust-file-guard.sh` paths and every-session scope. The prompt-injection screen has 13 checks, including `secret-access`, `harness-weakening`, `hidden-instruction` and `supply-chain`. `untrusted_input.md:13–17`. `sandbox-record.md:70` "cosmetic". `plugin-cli-version` at `checks.ts:6047`. `.claude/settings.json` keys as stated, and no `settings.local.json`. Every plugin agent declares `tools:`. The fixed opening and the three closing sections are present. Each check is marked own or wrap. No check names a DevScene concept. The AGPL tool is wrapped as a binary only. No decision in `## Framing` is reopened.
