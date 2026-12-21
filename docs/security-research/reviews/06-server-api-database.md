# Review — 06-server-api-database.md
verdict: PASS
Checks run 2026-12-21: 14 repository citations checked; 10 fetches (8 answered; NVD returned an empty shell, BleepingComputer returned 403); 8 web searches; 19 `gh api` GET calls (licences, archive flags, Splinter lint names, the Opengrep rules and CodeQL licence texts, the Dockle release).

## Must Fix

None.

## Should Fix

SF1. CVE-2025-48757 is given as plain Documented, but the record is marked DISPUTED.
Evidence: a search of the NVD record and its mirrors (https://nvd.nist.gov/vuln/detail/CVE-2025-48757, https://security-tracker.debian.org/tracker/CVE-2025-48757) shows the tags "Disputed" and "Exclusively Hosted Service". A dispute note added on 2025-08-21 says the supplier holds each customer responsible for its own data. The NVD text does not name Supabase; the Supabase link comes from the researcher (Matt Palmer) and from PT Security.
Change: in the §1 row and in the verdict, say "disputed by Lovable on responsibility, not on the facts". Cite the researcher's own write-up as the primary source. Mark the Supabase attribution as coming from that write-up. The dispute supports the static check (the adopter owns RLS), so say that too.

SF2. KICS covers Docker Compose and OpenAPI, but the file marks both *Unverified* and treats Compose as an own-only check with no bundling tool.
Evidence: https://docs.kics.io/latest/platforms/ says "KICS supports scanning DockerCompose files with `.yaml` extension" and "KICS supports scanning Swagger 2.0 and OpenAPI 3.0 specs". `gh api repos/Checkmarx/kics` gives Apache-2.0, last pushed 2026-12-15. Checkov also has an `openapi` and a `dockerfile` framework (`gh api repos/bridgecrewio/checkov/contents/checkov` lists `openapi`, `dockerfile`; Apache-2.0).
Change: in §5, mark KICS Compose and OpenAPI as Documented. In §3 and in the package table, weigh "wrap KICS" against "own" for the Compose rows (`privileged`, socket mount, host network, published ports) and for the OpenAPI `security` rows. Narrow the §3 and verdict "no tool bundles them" claim to the datastore config files, migrations and Firebase rules, which KICS does not read.

SF3. The §3 claim that there is "no maintained OSS linter" for nginx is wrong.
Evidence: `gh api repos/dvershinin/gixy` describes it as "NGINX configuration static analyzer". Its LICENSE is MPL-2.0, it was last pushed 2026-12-17 and it has 1,197 stars. It is the maintained fork of `yandex/gixy` (8,546 stars, last push 2024-07-28).
Change: add gixy (the dvershinin fork, MPL-2.0) to §5 as a wrap candidate for the nginx row, or explain why GuardScene would own the check anyway. Drop the *Unverified* "none found".

SF4. `opengrep/opengrep-rules` is archived. The file gives only "last push 2025-11-28".
Evidence: `gh api repos/opengrep/opengrep-rules --jq .archived` returns `true`. Its LICENSE is the "Commons Clause" License Condition v1.0 over LGPL 2.1, which the file states correctly.
Change: say "archived" in the §5 row. It strengthens "do not depend on it".

SF5. The verdict says the Opengrep rule snapshot cannot "back a hosted mode". Commons Clause bars only *selling* a service.
Evidence: the opengrep-rules LICENSE defines "Sell" as providing it "for a fee or other consideration (including … fees for hosting …)". A free, maintainer-hosted mode, which the suite's framing allows, is not barred. The §5 row already says "a paid hosted mode", correctly. The Semgrep Rules License does bar every hosted mode ("make them available to others as a service", https://semgrep.dev/legal/rules-license).
Change: in the verdict and in the §5 inference, split the two. Semgrep's rules bar any hosted use. Opengrep's rules bar paid hosting and are stale and archived anyway.

SF6. The §4 guard exempts all RFC 1918 addresses from proof of control. That is too broad.
Evidence: §4 item 3 reads "Loopback, RFC 1918 addresses and `*.localhost` need no proof". A developer on an office, VPN or cloud VPC network can reach private addresses that other people own. A committed hostname can also resolve to a private address (DNS rebinding), which sidesteps the TXT check.
Change: exempt loopback and `*.localhost` only. Treat RFC 1918 as needing an explicit committed entry, at the least. Resolve the hostname once and pin that address for the run, so DNS rebinding cannot move the target.

SF7. The file is too long: 5,029 words (`wc -w`). The brief asks for about 2,000 – 4,000.
Change: trim §6's seam table, which repeats the package table's "DevScene use" column. Shorten the §4 legal paragraph to the article numbers and one quote each.

SF8. The US CFAA policy sentence sits inside a paragraph labelled "Documented, the law", but its source is secondary and the policy text was not fetched.
Change: mark that sentence *Unverified (secondary)*, or fetch the DOJ policy text (Justice Manual 9-48.000) and cite it.

## Nice to Have

NtH1. Escape: the file says the 400+ secrets were "mostly in frontend bundles". The page does not give a share. It says Supabase service keys were "often trivially retrievable from frontend bundles" and that anon JWTs were exposed in Lovable bundles (https://escape.tech/blog/methodology-how-we-discovered-vulnerabilities-apps-built-with-vibe-coding/). Change "mostly" to "often, per Escape".

NtH2. McHire: cite Ian Carroll's own write-up (https://ian.sh/mcdonalds) as the primary source. Add Paradox's position that most of the 64 million records were test data, with at least five real applicants confirmed (https://krebsonsecurity.com/2025/07/poor-passwords-tattle-on-ai-hiring-bot-maker-paradox-ai/ and the coverage around it). Also name the second flaw, an IDOR on sequential applicant IDs (API1 / BOLA), which the row leaves out.

NtH3. Tea: the cited Simon Willison post quotes Tea's own official statement (about 72,000 images: 13,000 selfies and IDs, 59,000 from posts, comments and DMs). The count is the company's own statement, not secondary-only. The "Firebase" attribution started with a 4chan post; Tea calls it a "legacy storage system". Relabel the count as Documented (vendor statement), and mark "Firebase" as reported. The second exposure (about 1.1 million DMs, 2025-07-28) was broken by 404 Media.

NtH4. MongoBleed: add that CISA added CVE-2025-14847 to KEV on 2025-12-29, and that Atlas was patched by MongoDB. That makes self-managed instances, the ones a config audit can see, the exposure that matters.

NtH5. SSRF folded into A01:2025: OWASP's own page exists (https://owasp.org/Top10/2025/A01_2025-Broken_Access_Control/; the Japanese edition lists CWE-918). Cite it in place of The Register.

NtH6. `endOfRunChecks` seam: add that only a task run the run driver finishes applies them, with `execution.scriptDrivenPlanning` on. A user-review fix run and an engine-finished run do not (`docs/config.md:181`). That limits how good a "long-term seam" it is.

NtH7. CodeQL terms: also permit academic research (`github/codeql-cli-binaries` LICENSE.md, line 31). This does not change the conclusion.

Verified as stated:
- **Repository citations, all as stated:**
  - `docs/config.md:13` (config value, "reviewable as a diff")
  - `docs/config.md:139-140` (`commands.typecheck` / `commands.test` required)
  - `docs/config.md:159` (`deploy.command`)
  - `docs/config.md:165` (`sandbox.allowedDomains`)
  - `docs/config.md:169` (`endOfRunChecks` `{ name, check, fix, helpers }`)
  - `docs/config.md:181` ("outside the sandbox", main checkout's scripts)
  - `docs/config.md:211` (a fix "is deterministic and dispatches no agent"). The reading that a failing no-op fix parks the run matches the park conditions that follow.
  - `cli/src/config/model.ts:72-84` (`HarnessCommands`: typecheck, test, build, devServer, depInstall; there is no `security` key)
  - `cli/src/config/model.ts:101-102` (`credentialsPath`)
  - `cli/src/config/model.ts:188` (`HarnessEndOfRunCheck`)
  - `cli/src/doctor/checks.ts:1104` (`id: 'git'`) and `:6801` (`id: 'job-surfaces'`)
  - `plugin/agents/skeptic-reviewer.md:134` ("Security gating" … Must Fix)
  - `cli/package.json:5` and `LICENSE` (Apache-2.0)
- **DeepSeek:** ClickHouse on ports 8123 and 9000, no authentication, published 2025-01-29 by Wiz.
- **Semgrep Rules License v1.0:** both quotes verbatim.
- **Engine and tool licences (`gh api`):** Semgrep and Opengrep engines LGPL-2.1. Opengrep rules: Commons Clause on LGPL 2.1. CodeQL "Open Source Codebase" restriction. Hadolint GPL-3.0. testssl.sh GPL-2.0. Dockle Apache-2.0 (LICENSE file), latest release v0.4.15 on 2025-01-06. Splinter PostgreSQL. MDN Observatory MPL-2.0. ZAP Apache-2.0, and "ZAP by Checkmarx" naming confirmed. Nuclei templates MIT.
- **Splinter lint names:** `0013_rls_disabled_in_public`, `0024_rls_policy_always_true`, `0025_public_bucket_allows_listing`.
- **Escape:** 5,600 apps collected, about 1,400 tested, 34,232 findings, about 2,000 high-impact, 400+ secrets, 175 PII exposures, passive mode, published 2025-10-29.
- **MongoBleed:** CVE-2025-14847 is an unauthenticated memory disclosure, exploited in December 2025. Exposure estimates range from 87k to 200k+, so labelling the counts Unverified is right.
- **EU Directive 2013/40/EU:** Art. 2(d), 3, 4 and 7, and Recitals 16 and 17, all quoted accurately.
- **AWS penetration-testing policy:** "without prior approval" for permitted services. DoS, port flooding, request flooding, DNS zone walking and subdomain takeover are all prohibited.
- **Trivy:** its misconfiguration page does not name Compose.
- **Framing:** no reopened decision. GuardScene names no DevScene concept. `commands.security` is flagged as DevScene-side work, not this branch's. Active checks are kept out of unattended runs.
- **Brief shape:** the fixed opening and the three closing sections are present, and each package row is marked own or wrap.
