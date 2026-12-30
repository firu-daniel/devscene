# Security package research — Server, API and database

**Who reads this:** the maintainer deciding what GuardScene covers beyond GitHub and the developer's machine, and the author of the synthesis. **It owns:** the runtime application part: web servers, API endpoints, auth, TLS and headers, databases, and the containers the application ships in. It covers the threats, what a neutral package can check statically, what it can check actively against a target the adopter owns, what only runtime protection can do, the tools and their licences, and the legal and ethical guard on active checks. **It does not own:** GitHub and CI (fork 03), coding-agent configuration and secrets on the developer's disk (fork 04), dependency and image *vulnerability* scanning (fork 05; this fork covers image *configuration* only), cloud IAM, buckets and IaC (fork 07).

## How this was researched

All sources were retrieved on 2026-12-21. The route was web search, then a fetch of the primary page where one exists: OWASP's own Top 10 pages, vendor advisories, the research team's own write-up, the law's text, and each tool's repository. Licences, archive flags and the latest release dates come from `gh api repos/<owner>/<repo>` GET calls made that day. Where the API reported `NOASSERTION`, the LICENSE file was read. On the DevScene side, this fork read only what the brief names: `docs/config.md`, `cli/src/config/model.ts`, the `doctor` check ids in `cli/src/doctor/checks.ts`, and the reviewer agents' prompts. No scanner was installed or run.

There are three kinds of statement. **Documented** means a source states it, cited by URL or `path:line`. **Inference** means this fork's own conclusion. **Unverified** means no primary source I checked states it, or only a secondary source does. Each Unverified claim is marked.

Three searches found nothing usable: a primary copy of the "UpGuard 16k exposed Supabase databases" report; a primary report for the November 2026 Lovable/Handelsblatt audit; and any self-run DAST tool that refuses to scan until ownership is verified. Only hosted services do that.

## 1. The threats that matter now

**Documented.** The OWASP Top 10:2025 (https://top10.owasp.org/2025) is:

- A01 Broken Access Control
- A02 Security Misconfiguration
- A03 Software Supply Chain Failures
- A04 Cryptographic Failures
- A05 Injection
- A06 Insecure Design
- A07 Authentication Failures
- A08 Software or Data Integrity Failures
- A09 Security Logging and Alerting Failures
- A10 Mishandling of Exceptional Conditions

SSRF (CWE-918) is now part of A01 (https://owasp.org/Top10/2025/A01_2025-Broken_Access_Control/).

The OWASP API Security Top 10 is still the 2023 edition (https://api-security.owasp.org/editions/2023/en/0x11-t10):

- API1 Broken Object Level Authorization (BOLA)
- API2 Broken Authentication
- API3 Broken Object Property Level Authorization
- API4 Unrestricted Resource Consumption
- API5 Broken Function Level Authorization
- API6 Unrestricted Access to Sensitive Business Flows
- API7 SSRF
- API8 Security Misconfiguration
- API9 Improper Inventory Management
- API10 Unsafe Consumption of APIs

**Inference.** Both lists put authorisation first and misconfiguration second. A static tool sees the configuration half well. It sees the authorisation half only where the rule is written down: a row-level security policy, a storage rule, an OpenAPI `security` block.

| Date | Incident | Cause | Source |
|---|---|---|---|
| 2025-01-29 | DeepSeek ClickHouse open on ports 8123 and 9000, with chat logs and API secrets | Database exposed with no authentication; found by scanning beyond ports 80 and 443 | https://www.wiz.io/blog/wiz-research-uncovers-exposed-deepseek-database-leak (Documented) |
| 2025-03-21 | Next.js middleware authorisation bypass, CVE-2025-29927 | Framework flaw | GHSA-f82v-jwr5-mffw (Documented) |
| 2025-05 | Lovable-generated sites: insufficient RLS lets unauthenticated users read and write tables, CVE-2025-48757 | Generated schema with missing or permissive RLS | NVD record, tagged **Disputed** and "Exclusively Hosted Service". The vendor's note says each customer is responsible for its own data, which is a dispute over responsibility, not over the facts (https://nvd.nist.gov/vuln/detail/CVE-2025-48757, as read by the review). The Supabase attribution and the "170+ apps" figure come from the researcher, Matt Palmer, and from secondary posts (*Unverified*; his write-up was not fetched) |
| 2025-06-30 | McHire (Paradox.ai): the restaurant-owner admin interface accepted `123456:123456`. A second flaw, an IDOR on `PUT /api/lead/cem-xhr` where changing `lead_id` returned other applicants' data, exposed "more than 64 million" records | Test account left in production; API1/BOLA | https://ian.sh/mcdonalds (Documented). Paradox says most records were test data (https://krebsonsecurity.com/2025/07/poor-passwords-tattle-on-ai-hiring-bot-maker-paradox-ai/; *Unverified*, not fetched) |
| 2025-07-25 | Tea app: about 72,000 images (13,000 selfies and IDs, 59,000 from posts, comments and DMs) in a "legacy storage system". A second store with about 1.1 million DMs followed on 2025-07-28, reported by 404 Media | Storage with no auth | The counts are Tea's own statement (https://simonwillison.net/2025/Jul/26/official-statement-from-tea/). That the store was Firebase is *reported* (it started with a 4chan post) |
| 2025-10-29 | Escape's survey of vibe-coded apps: 5,600 collected, about 1,400 tested; 34,232 findings, about 2,000 high-impact, 400+ secrets, 175 PII exposures; passive scans only | Many classes; Supabase service keys "often trivially retrievable from frontend bundles" | https://escape.tech/blog/methodology-how-we-discovered-vulnerabilities-apps-built-with-vibe-coding/ (Documented) |
| 2025-12-03 | React Server Components RCE, CVE-2025-55182 | Framework deserialisation flaw | GHSA-fv66-9v8q-g76r (Documented); added to CISA KEV on 2025-12-05 per Rapid7 (secondary) |
| 2025-12 | MongoBleed, CVE-2025-14847: unauthenticated memory disclosure; added to CISA KEV on 2025-12-29; MongoDB patched Atlas itself | Version flaw on self-managed instances exposed to the internet | https://www.bleepingcomputer.com/news/security/exploited-mongobleed-flaw-leaks-mongodb-secrets-87k-servers-exposed/ (secondary). Exposure counts are *Unverified*: they range from 87k to 213k depending on the scanner |
| 2026 | Further Lovable/Supabase scans, for example 24,664 of 34,545 Supabase-backed projects serving rows without login | Missing RLS | *Unverified*: secondary coverage only (https://ayacoda.ai/news/2026-12-11-lovable-supabase-data-exposure-rls-vibe-) |

*Unverified (vendor benchmark, read through summaries):* Veracode's 2025 GenAI Code Security Report found that generated code failed security tests in 45 % of its 80 tasks (https://www.veracode.com/resources/2025-genai-code-security-report/).

**Inference.** Two patterns repeat:

- **Exposure.** A self-managed datastore, a bucket or an admin login is reachable from the internet with no authentication or a default one (DeepSeek, Tea, McHire, MongoBleed).
- **Missing authorisation in a generated backend.** Lovable, the Escape findings and McHire's IDOR.

Both leave traces in a repository: a `bind 0.0.0.0` line, a published port, a migration that creates a table without `ENABLE ROW LEVEL SECURITY`, a `service_role` key in frontend code. The Lovable dispute itself argues for an adopter-side check: if the platform holds the customer responsible for RLS, the customer needs a way to verify it. The framework CVEs belong to fork 05's dependency scanning.

## 2. Three reaches: static, active, runtime

| Reach | Needs | Sees | Cannot see | Risk |
|---|---|---|---|---|
| **Static** | The checkout | Config, Dockerfiles, Compose, OpenAPI, DB config, migrations, source patterns, committed secrets | What is actually deployed; config held outside the repository; logic bugs with no pattern | None to third parties |
| **Active, light** | A verified target | TLS, headers, cookie flags, ports that answer, exposed paths, passive DAST | Authorisation across users (BOLA needs two accounts) | Legal exposure if the target is not the adopter's; load on the target |
| **Active, intrusive** | A dedicated test environment | Injection, some auth flaws | — | Can damage data. ZAP calls an active scan "a real attack on those targets" (https://www.zaproxy.org/getting-started/) |
| **Runtime** (WAF, RASP, EDR, rate limiting) | A process in the request path | Live attacks and abuse | — | Out of reach for a CLI package |

**Inference.** GuardScene should own static checks and light active checks, and wrap at most a passive DAST baseline. Intrusive DAST belongs to tools the adopter runs on purpose, and runtime protection belongs to products. sqlmap is out of scope (brief), and so is any check that sends attack payloads by default.

## 3. What is checkable statically

| Check | File(s) | Own or wrap | Evidence |
|---|---|---|---|
| Datastore listens on all interfaces | `postgresql.conf` `listen_addresses='*'`, `mongod.conf` `bindIp: 0.0.0.0`, `redis.conf` `bind 0.0.0.0` / `protected-mode no`, ClickHouse `listen_host` | Own | DeepSeek, MongoBleed |
| Datastore with auth off | `pg_hba.conf` `trust`, Mongo without `security.authorization: enabled`, Redis with no `requirepass`/ACL, `xpack.security.enabled: false` | Own | DeepSeek |
| Compose: DB or admin port published on all interfaces (`"5432:5432"` rather than `127.0.0.1:5432:5432`), `privileged: true`, `network_mode: host`, Docker socket mount | `docker-compose*.yml` | Wrap KICS for the generic rows; own the *datastore-port* rule, which needs to know which images are datastores | KICS "supports scanning DockerCompose files" (https://docs.kics.io/latest/platforms/). Docker: published-port traffic "gets diverted before it goes through the ufw firewall settings" (https://docs.docker.com/engine/network/packet-filtering-firewalls/) |
| Dockerfile: no `USER` (runs as root), secrets in `ENV`/`ARG`, `ADD <url>`, `latest` | `Dockerfile` | Wrap Trivy config, Hadolint or KICS | CIS image checkpoints, as Dockle lists them |
| Committed secrets and connection strings, including frontend bundles | `.env`, config, `DATABASE_URL=postgres://user:pass@`, `service_role` JWTs | Wrap gitleaks (fork 04); own the frontend-bundle rule | Escape |
| Postgres/Supabase RLS | `supabase/migrations/*.sql`: a table in an exposed schema without `ENABLE ROW LEVEL SECURITY`; policy `USING (true)`; `service_role` used in client code | Own over migration files; Splinter checks the same thing on a *live* DB | CVE-2025-48757; Splinter's `0013_rls_disabled_in_public`, `0024_rls_policy_always_true` and `0025_public_bucket_allows_listing` (PostgreSQL licence) |
| Firebase rules | `firestore.rules`, `storage.rules`: `allow read, write: if true;` | Own | Tea (reported Firebase) |
| Framework debug and unsafe defaults | Django `DEBUG = True` / `ALLOWED_HOSTS = ['*']`, Flask `debug=True`, Spring Actuator `exposure.include=*`, CORS `*` with credentials, cookies without `Secure`/`HttpOnly`/`SameSite` | Own rules on an LGPL engine; Bandit for Python | A02/A07 |
| nginx config: `autoindex on`, old `ssl_protocols`, no HSTS, alias traversal, `$host` misuse | `nginx.conf` | Wrap gixy (MPL-2.0, maintained fork); own only the TLS-protocol rows if gixy lacks them | `dvershinin/gixy`, "NGINX configuration static analyzer" |
| OpenAPI: operations with no `security`, `security: []` on write operations, `http` servers, no size limits | `openapi.yaml` | Wrap KICS (OpenAPI 3.0 and Swagger 2.0) or Spectral/vacuum; Checkov also has an `openapi` framework | API2/API4/API8 |
| SAST: injection, SSRF sinks, path traversal | Source | Wrap Semgrep CE or Opengrep with GuardScene's **own rule pack** | Semgrep CE "can't track data beyond a single function or file" (https://docs.semgrep.dev/semgrep-pro-vs-oss) |

**Inference.** KICS, Trivy and Checkov already cover Dockerfile, Compose, OpenAPI and IaC. GuardScene should wrap one of them rather than rewrite those rules. The real gap is narrower: **datastore configuration files, SQL migrations and Firebase/Firestore rules**. None of those three tools reads them, and no free offline tool I found reads them together to say "this database would be open if deployed as written". *Unverified:* that no such tool exists; the search was not exhaustive. These checks are tied to particular products, which a neutral package can carry as plug-in checks behind a file detector.

## 4. Active checks, and the legal and ethical guard

| Check | Tool | Sends | Value |
|---|---|---|---|
| TLS versions, certificate expiry and chain | Own (standard library); testssl.sh (GPL-2.0) optional | Handshakes | Medium |
| Security headers, cookie flags | Own | One GET per URL | Medium; cheap |
| Datastore ports answering (5432, 6379, 27017, 9200, 8123, 9000) | Own TCP connect to a fixed list | A connect | High: the DeepSeek and MongoBleed class |
| Exposed paths (`/.env`, `/.git/config`, `/actuator`, `/admin`, Supabase REST with the anon key) | Own short list; Nuclei `exposures` templates (MIT) optional | GETs | High |
| Passive DAST baseline | ZAP baseline (Apache-2.0) | Spider plus passive rules, "considered safe" (ZAP getting-started) | Medium; heavy |

**Documented, the law.**
- **EU, Directive 2013/40/EU** (https://www.legislation.gov.uk/eudr/2013/40/data.xht):
  - Art. 3 makes access "without right" an offence where it is committed "by infringing a security measure".
  - Art. 4 covers "seriously hindering or interrupting the functioning of an information system".
  - Art. 2(d) defines "without right" as conduct "not authorised by the owner or by another right holder".
  - Art. 7 makes tools an offence only "with the intention that it be used to commit" those offences.
  - Recital 16 avoids criminalising tools made "for legitimate purposes, such as to test the reliability of information technology products".
- **US.** The Justice Manual tells prosecutors to "decline prosecution if available evidence shows the defendant's conduct consisted of, and the defendant intended, good-faith security research" (https://www.justice.gov/jm/jm-9-48000-computer-fraud). *Unverified (secondary):* that this policy does not bind state prosecutors or civil suits.
- **AWS** allows tests of the customer's own resources on permitted services "without prior approval". It prohibits DoS, port and request flooding, DNS zone walking and subdomain takeover (https://aws.amazon.com/security/penetration-testing/).
- **Hosted scanners** verify ownership with a scanner-issued token in a DNS TXT record or a web-root file before scanning (https://docs.snyk.io/scan-fix-and-prevent/scan-with-snyk/snyk-api-web/configure-targets/verify-domain-ownership). The IETF draft recommends a unique, time-bound TXT token (https://datatracker.ietf.org/doc/draft-ietf-dnsop-domain-verification-techniques/).

**Inference, the guard GuardScene should enforce.** The aim is that the default path cannot be pointed at someone else's host.

1. **Static by default; active only by opt-in.** A URL on the command line alone is never enough.
2. **A committed target list.** It is a file in the repository naming each host or URL with an owner statement, reviewable as a diff, the kind of value `docs/config.md:13` calls a config value.
3. **Proof of control.** Every target needs proof except loopback (`127.0.0.0/8`, `::1`) and `*.localhost`. Proof is a DNS TXT record (`guardscene-verify=<token>`) or a `/.well-known/guardscene-verify` file. A private RFC 1918 address is **not** exempt: on an office, VPN or cloud network it may belong to someone else. It needs its own committed entry and a typed confirmation.
4. **Pinned resolution.** GuardScene resolves each hostname once per run, checks the address against the entry's class, and sends every probe to that pinned address. A hostname that resolves to loopback or a private address but was verified as public is refused. That stops DNS rebinding from moving the target after the check.
5. **Fixed ceilings.** A rate limit, a short fixed port list, no brute force, no subdomain enumeration, and no payload-sending templates. Intrusive modes (ZAP active, Nuclei `intrusive`/`dos`/`fuzz` tags) need a separate flag *and* a verified target.
6. **Agents cannot widen the scope.** Targets come only from the committed file, never from a prompt, an issue or a fetched page. That closes the path where prompt injection makes an agent "scan" a third party (fork 04's threat class).
7. **A record.** Each active run writes what it sent, and to which pinned address.

*Unverified:* whether DNS TXT proof is legally enough anywhere. It proves control of a domain, not authorisation from a CDN or shared host behind it. The documentation should say so.

## 5. Tools and licences

Licences and release data are from `gh api` on 2026-12-21.

| Tool | Licence | Covers | Latest / state | Wrap or own |
|---|---|---|---|---|
| Semgrep CE engine | LGPL-2.1 | SAST, single-file taint | v1.190.0, 2026-12-17 | Wrap as a subprocess, with own rules |
| `semgrep/semgrep-rules` | Semgrep Rules License v1.0: "your own internal business purposes"; "does not allow you to distribute the rules, or to make them available to others as a service" (https://semgrep.dev/legal/rules-license) | The registry rules | — | Never bundle; never use in **any** hosted mode, free or paid. An adopter may point their own run at them |
| Opengrep | LGPL-2.1; fork of Semgrep v1.100.0 | Same rule format | v2.2.0, 2026-12-16 | An alternative engine |
| `opengrep/opengrep-rules` | Commons Clause on LGPL-2.1: no "Sell", which includes "fees for hosting"; README: "intended for research, testing & benchmarking" | 2024-12-13 snapshot | **Archived** | Do not depend on it: stale and archived. It would bar only a *paid* hosted mode |
| CodeQL CLI | Analysis only on an "Open Source Codebase" (also academic research); private code needs paid GitHub Advanced Security (https://github.com/github/codeql-cli-binaries/blob/main/LICENSE.md) | Deep interfile SAST | — | Never a default; point public repositories to GitHub code scanning |
| Bandit | Apache-2.0 | Python SAST | 1.9.4, 2026-02-25 | Wrap |
| Hadolint | GPL-3.0 | Dockerfile, ShellCheck on `RUN` | v2.17.0, 2026-12-18 | Wrap as a subprocess only |
| Dockle | Apache-2.0 (LICENSE file; a README badge says AGPL-3.0) | Built-image CIS checks | v0.4.15, 2025-01-06 | Not a default |
| Trivy config | Apache-2.0 | Dockerfile, Kubernetes, Helm, Terraform, CloudFormation; Compose not named | v0.77.0 | Wrap once, shared with forks 05 and 07 |
| KICS | Apache-2.0 | IaC, Dockerfile, **Compose**, **OpenAPI/Swagger** (Documented, docs.kics.io) | v2.2.3, 2026-12-04 | Wrap for the Compose and OpenAPI rows |
| Checkov | Apache-2.0 | IaC, Dockerfile, OpenAPI | — | An alternative to KICS (fork 07 weighs it) |
| gixy (`dvershinin/gixy`) | MPL-2.0 (LICENSE file; API reports `NOASSERTION`) | nginx config | Pushed 2026-12-17; the original `yandex/gixy` was last pushed 2024-07-28 | Wrap for nginx |
| Spectral / vacuum | Apache-2.0 / MIT | OpenAPI linting | — | Alternative OpenAPI wrap |
| Supabase Splinter | PostgreSQL | Live Postgres lints, including RLS | — | Port its ideas to migrations; call it live only with the adopter's DB URL |
| ZAP | Apache-2.0 | DAST | v2.17.1, 2026-11-29 | Wrap the passive baseline, opt-in |
| Nuclei / templates | MIT / MIT | Template checks | v3.11.1 / v10.5.4 | Optional, allowlisted tags |
| testssl.sh | GPL-2.0 | TLS | v3.2.5 | Optional |

**Inference, licences against Apache-2.0.** DevScene is Apache-2.0 (`LICENSE`, `cli/package.json:5`). Calling GPL tools the adopter installs as separate processes keeps GuardScene Apache-2.0; vendoring or linking them would not (*Unverified*: the common reading of the GPL FAQ, not a legal opinion). The engines' licences are not the binding constraint. The rules' licences are: Semgrep's registry rules bar any hosted use, and Opengrep's are archived. So GuardScene's SAST value is its own rule pack under its own licence. That is also the route that keeps a free or paid maintainer-hosted mode open.

## 6. What an agent-built app gains, and where DevScene would call it

**Documented.** DevScene has no application-security check:

- None of the `doctor` check ids, from `git` (`cli/src/doctor/checks.ts:1104`) to `job-surfaces` (`:6801`), reads application config, containers or databases.
- The reviewers' one security prompt is the skeptic reviewer's "**Security gating:** is a privileged read or write gated **only on the client**", graded Must Fix (`plugin/agents/skeptic-reviewer.md:134`). It is a judgement call made at the end of a branch.

**DevScene's seams** (Documented):

- `commands.test` and `commands.typecheck` are the two required gates. A Run gates round passes only when both pass (`docs/config.md:139-140`). There is no security key: `HarnessCommands` holds `typecheck`, `test`, `build`, `devServer` and `depInstall` (`cli/src/config/model.ts:72-84`).
- `endOfRunChecks` scripts run outside the sandbox from the main checkout (`docs/config.md:169`, `:181`). They apply only to a task run that the run driver finishes, with `execution.scriptDrivenPlanning` on. A user-review fix run and a run an engine session finishes do not get them (`docs/config.md:181`). Each check needs a `fix` that "is deterministic and dispatches no agent" (`docs/config.md:211`).
- `sandbox.allowedDomains` warns that a broad domain "is an exfiltration path" (`docs/config.md:165`).

**Inference, what follows:**

- **Active checks never run inside an unattended run.** Their home is after `deploy.command` (`docs/config.md:159`), or a supervised session.
- **A `commands.test` hook fails gates the wrong way.** The test fix plan writer would then try to "fix" a configuration decision.
- **`endOfRunChecks` is only a partial seam.** A check with a no-op fix would park the run for the owner, which is the right outcome. But it misses review rounds and non-driver runs.
- **Findings as reviewer input need a DevScene-side key.** Those runs would need a `commands.security` key, which is not this branch's work.

**Inference, the gain for agent-built apps.** The §3 checks run in seconds over a run copy and target exactly the two §1 patterns. Escape found its secrets and its PII exposures in *deployed* apps. A check before review would stop the same findings before deploy, and it needs none of the active checks.

## What the package would hold for this part

| Check | Own / wrap | Mode | Severity | Evidence | DevScene use |
|---|---|---|---|---|---|
| Datastore bound to all interfaces, or auth off; Compose datastore port not bound to `127.0.0.1` | Own | Offline | High | DeepSeek, MongoBleed | Adopter's `commands.test` today; an `endOfRunChecks` entry that parks |
| Table without RLS or with `USING (true)`; `service_role` key in client code | Own (Splinter as reference) | Offline | High | CVE-2025-48757 (disputed on responsibility); Escape | Same; reviewer input if a security key is added |
| Firebase/Firestore/Storage rules `if true` | Own | Offline | High | Tea | Same |
| Secrets and DB URLs committed, frontend bundles included | Wrap gitleaks + own bundle rule | Offline | High | Escape | Run gate |
| Compose `privileged`, socket mount, host network; Dockerfile root user and secrets | Wrap KICS or Trivy config | Offline | High / Medium | CIS image checkpoints | Run gate |
| Framework debug and unsafe defaults, CORS, cookie flags; injection and SSRF sinks | Own rule pack on Semgrep CE / Opengrep; Bandit | Offline | Medium–High | A02, A05, API7 | Run gate, `--fail-on high` |
| nginx misconfiguration | Wrap gixy | Offline | Low–Medium | A02/A04 | `doctor` row |
| OpenAPI operations with no `security`, no size limits | Wrap KICS or Spectral | Offline | Medium | API2/API4/API8 | Run gate where a spec exists |
| TLS, headers, cookie flags on a live URL | Own; testssl.sh optional | Active, verified | Medium | A02/A04 | After `deploy.command`; never unattended |
| Datastore ports and exposed paths answering from outside | Own list; Nuclei `exposures` optional | Active, verified | High | DeepSeek, McHire | After deploy; supervised |
| Passive DAST baseline | Wrap ZAP baseline | Active, verified, opt-in | Medium | — | Supervised only |
| Target list, proof of control, pinned resolution, ceilings, record | Own | — | Required guard | §4 | Every active check |

DevScene would use the offline rows only. The active rows belong to the adopter's deploy pipeline or a supervised session.

## Open questions

1. **Gate or input?** Should a high finding fail Run gates, park the run, or only reach the reviewers as input?
2. **The rule pack.** How large, and which stacks first: Node/Next.js, Python, Supabase?
3. **The engine.** Semgrep CE or Opengrep. Which one adopters already have, and how long the fork lasts, can only be measured.
4. **Product-tied checks.** Supabase and Firebase checks carry the most evidence for AI-built apps and are the most vendor-tied. Are they in scope for a neutral package?
5. **Active checks in v1.** Or later, given the cost of the guard?
6. **False positives.** `0.0.0.0` is correct inside a container on a private network. That needs measuring on real repositories.
7. **Legal review.** Whether TXT proof plus a committed list is enough in adopters' jurisdictions. That needs a lawyer.

## Fork verdict

This part is worth covering, mostly statically. The 2025–2026 incidents cluster in two patterns that leave traces in a repository. One is self-managed datastores, storage or admin logins exposed without authentication (DeepSeek, Tea, McHire, MongoBleed). The other is generated backends with missing authorisation (the Lovable RLS case, CVE-2025-48757, which Lovable disputes on who is responsible, not on the facts; the Escape scans; McHire's IDOR). Dockerfile, Compose and OpenAPI checks should be wrapped from KICS or Trivy. The unserved gap is narrower: datastore config files, SQL migrations and Firebase rules, which GuardScene would own as small parsers. The licence finding is firm. Semgrep's registry rules cannot ship in the package or back any hosted mode, Opengrep's rules are archived, and CodeQL is free only for open-source code, so SAST means an LGPL engine with GuardScene's own rule pack. Light active checks are useful but legally weighted. They need an opt-in, a committed target list, proof of control except for loopback, pinned resolution and hard ceilings, and they stay out of unattended runs. I am confident about the patterns, the licences and the DevScene seams, and less so about the secondary incident counts and the claim that no tool covers the narrow gap.

## Review response

- **SF1:** applied. The §1 row and the verdict mark CVE-2025-48757 Disputed (on responsibility, not on the facts). The Supabase attribution and "170+" are given to the researcher and marked Unverified, since his write-up was not fetched. §1 adds that the dispute supports an adopter-side check.
- **SF2:** applied. KICS Compose and OpenAPI support is Documented (docs.kics.io fetched). Those rows are now "wrap KICS", Checkov is added, and the "no tool" claim is narrowed to datastore config, migrations and Firebase rules.
- **SF3:** applied. gixy (`dvershinin/gixy`) is added as the nginx wrap. MPL-2.0 was confirmed from the LICENSE file, since the API reports `NOASSERTION`. "None found" is dropped.
- **SF4:** applied. The §5 row says archived (`gh api … --jq .archived` returns `true`).
- **SF5:** applied. The verdict and §5 now split the two: Semgrep's rules bar any hosted use; Commons Clause bars only paid hosting.
- **SF6:** applied. The exemption is limited to loopback and `*.localhost`. RFC 1918 needs its own committed entry and a typed confirmation. Resolution is pinned per run, and a public-verified name that resolves privately is refused.
- **SF7:** applied in part. The seam table became prose, the legal paragraph was cut to articles and short quotes, and the tables were tightened. The file went from 5 029 words to 4 324 (`wc -w`). About 3 900 of those are the body and the rest is this response.
- **SF8:** applied. I fetched Justice Manual 9-48.000 and quote its decline instruction. The "does not bind states or civil suits" point stays marked Unverified (secondary).
- **NtH1:** applied ("often", quoting Escape).
- **NtH2:** applied. ian.sh is cited, the IDOR added, and Paradox's test-data position marked Unverified because Krebs was not fetched.
- **NtH3:** applied. The counts are Tea's own statement, "Firebase" is reported, and the 404 Media DM store is named.
- **NtH4:** applied (KEV 2025-12-29; Atlas patched, so the exposure that matters is on self-managed instances).
- **NtH5:** applied (the OWASP A01 page is cited for SSRF).
- **NtH6:** applied (the `endOfRunChecks` limits are in §6).
- **NtH7:** applied (academic research is added to the CodeQL row).
