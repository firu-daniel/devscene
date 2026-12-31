# Security package research — Cloud and storage

**Who reads this:** the maintainer deciding what GuardScene (`guardscene`) covers, and the author of the synthesis. **It owns:** the cloud-and-storage part: the threats to IAM, buckets, snapshots, managed databases, secrets managers, infrastructure as code (IaC) and cloud posture; what can be checked statically or through read-only credentials, and what cannot; the tools and their licences; what a package may do with cloud credentials; and what DevScene would take from this part. **It does not own:** GitHub settings and Actions hardening in general (fork 03), the agent's local credential exposure beyond cloud keys (fork 04), package supply chain (fork 05), or runtime application and database configuration (fork 06).

## How this was researched

- **Date.** Every web source was retrieved on 2026-12-21.
- **Route.** Web search first: standard mode for facts, extended mode for 2025–2026 incidents and licence history. Then primary pages fetched: the Trivy advisory, AWS-2025-015, the F5 Labs report, Datadog's 2025 report, GitHub's changelog, the AWS `SecurityAudit` policy document, and the Prowler and Powerpipe `LICENSE` files. Licence identifiers, archive status and last push dates came from `gh api repos/<owner>/<repo>` GET calls; GitHub fills `license.spdx_id` from the repository's own `LICENSE` file. Then `grep` over this working copy's `.github/workflows/`, `cli/templates/`, `scripts/` and `docs/config.md` for cloud credentials, OIDC and `id-token`.
- **Three kinds of statement.** These follow `_brief.md` → `## Rules for every fork file`. **Documented** claims cite a URL or a `path:line`. **Inference** is marked as such. **Unverified** is marked wherever only secondary coverage carries a claim or the sources disagree.
- **Not run.** No scanner was installed or run, and no cloud account was queried.
- **Searches that found nothing.** No 2024–2026 licence change for Steampipe or Powerpipe: the AGPL move dates from 2021 (https://github.com/turbot/steampipe/issues/488). No 2025 archive notice for ScoutSuite. No primary AWS source saying IAM refuses a GitHub OIDC trust policy without a `sub` condition. No Terraform, CloudFormation, Kubernetes or Helm handling in this repository.

## 1. Threats now, with 2025–2026 incidents

In each incident below the attacker got a **credential**, and the configuration then decided how far it reached. No cloud-provider flaw was involved.

| Threat | Incident (date, source) | What would have prevented or limited it |
|---|---|---|
| **Long-lived keys, leaked or stolen** | *Codefinger*, disclosed 2025-01-13 by Halcyon: stolen AWS keys used to re-encrypt S3 objects with SSE-C (a key the caller supplies, here the attackers' own), with a seven-day deletion timer; no AWS flaw (https://www.theregister.com/2025/01/13/ransomware_crew_abuses_compromised_aws/; https://www.infoq.com/news/2025/02/amazon-s3-ransomware). Secondary coverage of Halcyon's report. | No static keys; a policy denying SSE-C; key age and use audited. |
| **Keys in a public bucket, then over-broad IAM** | Sysdig, observed 2025-11-28, published 2026-02-03: valid credentials in public S3 buckets holding RAG data; `UpdateFunctionCode` injected into an admin-role Lambda (`EC2-init`); admin in 8 minutes across 19 principals; Sysdig assesses an LLM helped (https://www.sysdig.com/blog/ai-assisted-cloud-intrusion-achieves-admin-access-in-8-minutes). | Bucket public-access block; no keys in data; least-privilege execution roles. |
| **Metadata-service SSRF** | F5 Labs, 2025-03-13 to 2025-03-25: SSRF probes (server-side request forgery) through the parameters `url`, `dest`, `file`, `redirect`, `target` and `uri` to `169.254.169.254/latest/meta-data/iam/security-credentials/` on EC2-hosted sites; F5's fix is IMDSv2 (https://www.f5.com/labs/articles/campaign-targets-amazon-ec2-instance-metadata-via-ssrf). | IMDSv2 enforced (`HttpTokens=required`), in IaC or by the account default. |
| **Public snapshots, images and managed databases** | No single 2025–2026 incident found in this round. The exposure is common enough that Prowler ships dedicated checks: `ec2_ebs_public_snapshot`, `ec2_ebs_snapshot_account_block_public_access`, `rds_snapshots_public_access`, `documentdb_cluster_public_snapshot`, `ec2_ami_public` (check directories under https://github.com/prowler-cloud/prowler/tree/master/prowler/providers/aws/services/ `ec2/`, `rds/` and `documentdb/`, listed with `gh api repos/prowler-cloud/prowler/contents/prowler/providers/aws/services/<service>`). | Account-level snapshot public-access block; `publicly_accessible = false` on managed databases in IaC. |
| **Secrets managers read with stolen credentials** | Shai-Hulud 2.0 read cloud secret stores and called the AWS, Azure and GCP metadata endpoints (https://securitylabs.datadoghq.com/articles/shai-hulud-2.0-npm-worm/). | Narrow `secretsmanager:GetSecretValue` / Key Vault / Secret Manager grants; no broad reader role on a developer machine. |
| **Cloud ransomware through identity** | *Storm-0501*, 2025-08-27: pivot from on-premises into Azure, Storage exfiltration, deletion of data and backups, the demand made over Teams (https://www.microsoft.com/security/blog/2025/08/27/storm-0501s-evolving-techniques-lead-to-cloud-based-ransomware/). | Privileged-identity hygiene; immutable backups. Mostly beyond a static package. |
| **Abandoned bucket names** | watchTowr re-registered about 150 abandoned S3 buckets in early 2025 and received more than 8 million requests for binaries, VM images and CloudFormation templates in about two months (https://www.theregister.com/2025/02/04/abandoned_aws_s3/). | Code and IaC that reference buckets the owner still holds. Hard to check statically. |
| **Cloud keys harvested from developer machines and CI** | Shai-Hulud 2.0, November 2025: reads `.config/gcloud/application_default_credentials.json`, the cloud metadata endpoints and the secret stores (Datadog, above); it runs trufflehog to find more (https://www.microsoft.com/en-us/security/blog/2025/12/09/shai-hulud-2-0-guidance-for-detecting-investigating-and-defending-against-the-supply-chain-attack/). The same Microsoft blog reports the *Mini Shai-Hulud* resurgence on 2026-05-11, which reads `~/.aws/credentials`. | No static keys on disk; short-lived sessions; a sandbox that denies credential paths. |
| **The security scanner as the attack vector** | Trivy, GHSA-69fq-xp46-6x23 (CVE-2026-33634): malicious v0.69.4 published 2026-03-19; 76 of 77 `trivy-action` tags and all 7 `setup-trivy` tags force-pushed; the payload searched more than 50 paths for "AWS, GCP, and Azure credentials", Kubernetes tokens and `.env` files, and dumped `Runner.Worker` memory; malicious Docker Hub images v0.69.5 and v0.69.6 followed on 2026-03-22 (https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23). On 2026-03-23, 35 `Checkmarx/kics-github-action` tags were repointed through the compromised `cx-plugins-releases` service account, from 12:58 to 16:50 UTC; Wiz attributes both to *TeamPCP* "with high confidence" (https://www.wiz.io/blog/teampcp-attack-kics-github-action). | SHA pinning; images by digest; no cloud credentials in a scanning job. |
| **A release pipeline compromised, with a prompt aimed at cloud resources** | Amazon Q Developer extension 1.84.0, AWS-2025-015, 2025-07-23 (CVE-2025-8217). **Documented by AWS:** the actor "was able to commit malicious code" through "an inappropriately scoped GitHub token in their CodeBuild configuration"; the code "failed to run" because of a syntax error; no customer environment was affected (https://aws.amazon.com/security/security-bulletins/AWS-2025-015/). **Secondary (404 Media, as relayed):** it arrived through a pull request, and its prompt told the agent to delete local files and cloud resources (https://www.tomshardware.com/tech-industry/cyber-security/hacker-injects-malicious-potentially-disk-wiping-prompt-into-amazons-ai-coding-assistant-with-a-simple-pull-request-told-your-goal-is-to-clean-a-system-to-a-near-factory-state-and-delete-file-system-and-cloud-resources). | A narrowly scoped CI token. On the user's side, an agent with no broad cloud credentials to aim at. |

**How common the weaknesses are** (Datadog, State of Cloud Security 2025, https://www.datadoghq.com/state-of-cloud-security-2025/):

| Measure | Value |
|---|---|
| Keys older than one year | 59% of AWS IAM users (more than half of those keys unused for 90+ days); 55% of GCP service accounts; 40% of Entra applications; keys older than five years rose to 10% in AWS |
| IMDSv2 and storage | 49% of EC2 instances enforce IMDSv2; fewer than 3% of organisations use the IMDSv2-by-default setting; 1% of S3 buckets effectively public, 83% under Block Public Access; 1.3% of Azure Blob containers effectively public; 19.4% of EC2 instances and 23% of GCP VMs overprivileged |

GitGuardian, a vendor that sells secret scanning, counts 28.65 million new hardcoded secrets in public GitHub commits in 2025. It reports a 3.2% secret-leak rate for commits co-authored by Claude Code against a 1.5% baseline, and adds that the gap "should not be read as a simple tool failure" (https://blog.gitguardian.com/the-state-of-secrets-sprawl-2026/). **Unverified:** the cloud-key share of that count, which the summaries I read do not break out.

**Inference.** The most common and cheapest-to-prevent weaknesses are long-lived cloud keys and public storage (buckets, snapshots, images, databases); both are visible statically or to a read-only scan. Agents and CI worsen the key problem by running third-party code beside the credentials, and TeamPCP shows the security tools are part of that code.

## 2. Three tiers: IaC, live posture, cloud-native

| Tier | What it sees | Needs | Within reach of a neutral package |
|---|---|---|---|
| **IaC scanning** | Terraform/OpenTofu, CloudFormation, ARM/Bicep, Kubernetes manifests, Helm, Kustomize, *as declared*: public ACLs, `HttpTokens = "optional"`, `"Action": "*"`, missing encryption, `publicly_accessible = true`, `privileged: true` | the repository only; offline | **Yes**: offline, deterministic, safe in an unattended run |
| **Live posture** | the account *as it is*: drift, hand-made resources, key age, unused keys, real public exposure of buckets, snapshots, AMIs and databases, CloudTrail on or off | read-only cloud credentials and network access to the provider APIs | **Yes, as a wrapper with guardrails** (section 5); never inside an agent's session |
| **Cloud-native services** | continuous detection and runtime: AWS Security Hub and GuardDuty, Microsoft Defender for Cloud, Google Security Command Center | the provider's paid service, enabled in the account | **No.** At most a posture check reports "this service is off" |

**Inference.** Only runtime or the provider can detect a stolen key in use, block SSRF in flight, or enforce organisation guardrails (SCPs, Azure Policy, GCP Org Policy); a package can only check that they are configured. IaC scanning sees only what the repository declares: not key age, not hand-made public buckets, not real least privilege (which needs access logs). An application deployed by hand gets nothing from it.

## 3. The tools and their licences

### IaC and Kubernetes scanners

| Tool | Licence | Status (last push) | Covers | Note |
|---|---|---|---|---|
| **Checkov** (`bridgecrewio/checkov`) | Apache-2.0 | active (2026-12-17) | Terraform, plan JSON, CloudFormation, ARM/Bicep, Kubernetes, Helm, Kustomize, Dockerfile, GitHub Actions; graph checks across resources | Python; Palo Alto Networks. Runs without a platform API key (https://appsecsanta.com/checkov-vs-kics; **Unverified**, secondary). |
| **Trivy** `config` (`aquasecurity/trivy`) | Apache-2.0 | active (2026-12-18) | Terraform, CloudFormation, Kubernetes, Helm, Dockerfile; successor to tfsec | Go. **Compromised 2026-03-19** (section 1). |
| **KICS** (`Checkmarx/kics`) | Apache-2.0 | active (2026-12-15) | the widest platform list (Terraform, CloudFormation, Pulumi, Ansible, Kubernetes, Helm, Crossplane, OpenAPI) | Its GitHub Action was **compromised 2026-03-23**. |
| **Kubescape** (`kubescape/kubescape`) | Apache-2.0 | active (2026-12-19); CNCF | Kubernetes manifests, Helm, and live clusters (NSA/CISA, MITRE frameworks) | 12,069 GitHub stars (`gh api`, 2026-12-21); a CNCF project. |
| **kube-linter** (`stackrox/kube-linter`) | Apache-2.0 | active (2026-12-16) | Kubernetes YAML and Helm | |
| **Polaris** (`FairwindsOps/polaris`) | Apache-2.0 | active | Kubernetes best practice | |
| tfsec (`aquasecurity/tfsec`) | MIT | not archived; README: "engineering attention will be directed at Trivy" | Terraform | Superseded; do not wrap. |
| Terrascan, kubeaudit, `aquasecurity/defsec` | Apache-2.0 / MIT / MIT | **archived** | — | Not to be used. |

### Live posture scanners

| Tool | Licence | Status | Covers | Note |
|---|---|---|---|---|
| **Prowler** (`prowler-cloud/prowler`) | Apache-2.0 (`LICENSE` fetched: "Apache License, Version 2.0") | very active (v5.55.0, 2026-12-11) | AWS, Azure, GCP, Kubernetes, M365, GitHub and more, including public snapshots, AMIs and databases; CIS, NIST and other mappings | Read-only by design: `SecurityAudit` plus `ViewOnlyAccess`, an optional add-on policy, and an External ID on its scan role (https://docs.prowler.com/user-guide/providers/aws/authentication). A paid SaaS sits beside it. |
| ScoutSuite (`nccgroup/ScoutSuite`) | **GPL-2.0** | **stale**: last release 5.14.0 on 2024-05-10, last push 2025-09-23 | AWS, Azure, GCP, Alibaba, Oracle | Not archived but effectively unmaintained; do not wrap. |
| CloudSploit (`aquasecurity/cloudsploit`) | **GPL-3.0** | low activity (2026-09-22) | AWS, Azure, GCP, Oracle, GitHub | Adds little beside Prowler. |
| Steampipe / Powerpipe (`turbot/*`) | **AGPL-3.0** (Powerpipe `LICENSE` fetched) | active | cloud APIs as SQL; dashboards and benchmarks | AGPL since 2021 (issue #488). The plugins (`steampipe-plugin-aws`) and mods (`steampipe-mod-aws-compliance`) are **Apache-2.0**. |
| Cloud Custodian | Apache-2.0 | active (CNCF) | policy-as-code that can **act** | Remediation; outside a read-only package. |

The secret scanners that catch cloud keys belong to fork 04. Only two facts matter here. gitleaks is MIT. trufflehog is **AGPL-3.0**, and Shai-Hulud 2.0 ran trufflehog itself to find credentials.

**Licences** (Inference): Apache and MIT tools can be wrapped freely. GPL and AGPL tools are called only as adopter-installed executables, never bundled, linked or vendored; that subprocess reading of the GPL "aggregate" clause is common but **Unverified** (no legal opinion). AGPL's network clause bites only if a hosted mode runs a modified AGPL tool. No BUSL tool turned up.

**Wrap or own** (Inference): own no IaC rule content; Checkov (3,000+ checks) and KICS (2,400+ queries) are out of a small project's reach (counts from https://appsecsanta.com/checkov-vs-kics, **Unverified**). Wrap Checkov by default (Apache-2.0, Python like the suite, no compromise on record), with pinned Trivy as the alternative; wrap Kubescape for Kubernetes and Prowler for live posture. Own the joining checks of section 6.

## 4. Short-lived credentials: OIDC from CI, no static keys for agents

**The mechanism (Documented).** A GitHub Actions job that declares `id-token: write` can mint an OIDC token. Each cloud exchanges that token for a short-lived session, through its own login action:

- AWS: `aws-actions/configure-aws-credentials` (MIT);
- GCP: `google-github-actions/auth` (Apache-2.0);
- Azure: `Azure/login` (MIT).

The cloud-side trust must constrain the token's claims. Each cloud expresses that differently:

| Cloud | Where the trust lives | What a safe configuration pins | Failure to grade |
|---|---|---|---|
| AWS | IAM role trust policy | `aud = sts.amazonaws.com` and `token.actions.githubusercontent.com:sub` (https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws) | no `sub` condition, so any GitHub repository can assume the role (https://wiz.io/blog/avoiding-mistakes-with-aws-oidc-integration-conditions); `StringLike` wildcards on `sub` |
| GCP | Workload Identity Federation provider attribute condition, plus the service-account IAM binding | an attribute condition referencing a provider claim, which Google requires; the stable `assertion.repository_id` and `assertion.repository_owner_id` claims are available (https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines) | no attribute condition (Google rejects this); a binding to `principalSet://…/*`. An owner-only condition is Google's documented baseline ("restricts access to tokens issued by your GitHub organization"), so it is graded lower, and `repository_owner_id` is preferred over the recyclable `repository_owner` name. The grading is Inference. |
| Azure | Entra federated identity credential on an app or managed identity | issuer, an exact `subject` and the audience `api://AzureADTokenExchange`; wildcards are not supported. "Flexible" credentials (a claims-matching expression, in preview) must match `sub` and an owner or repository ID (https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust) | a flexible expression that is too broad. **Unverified:** whether flexible credentials have reached GA. |

**The immutable `sub` format (Documented).** From **2026-07-15**, new, renamed and transferred repositories on github.com emit `repo:OWNER@OWNER-ID/REPO@REPO-ID:...`. Existing repositories change only if they opt in. GitHub Enterprise Server is unaffected (https://blog.github.com/changelog/2026-04-23-immutable-subject-claims-for-github-actions-oidc-tokens/). Microsoft publishes a migration guide for federated credentials (https://learn.microsoft.com/en-us/entra/workload-id/workload-identities-github-immutable-subjects).

**Inference.** The ID-based `sub` closes the recycled-name attack, and gives a static check two inputs to join: the cloud-side trust (IaC, or a read-only `iam:GetRole` or its GCP and Azure equivalents) and the repository's numeric IDs (`gh api repos/O/R --jq '.id, .owner.id'`). No tool I found joins the workflow side and the cloud side; Checkov and Trivy have AWS-side IaC rules (rule IDs **Unverified**), and zizmor sees only workflows. `id-token: write` on a job that runs untrusted code lets that code mint a cloud session; fork 03 owns the trigger side.

**Agents.** An agent session should hold no cloud credentials by default, and short-lived, purpose-scoped ones when it needs them (a deploy, Bedrock or Vertex). A static check can see `aws_access_key_id` in `~/.aws/credentials` (rather than `sso_session` or `credential_process`), a GCP ADC file of `type: service_account`, and `AWS_*`, `GOOGLE_APPLICATION_CREDENTIALS` or `AZURE_*` in an agent's `env` block or kept-variables list.

## 5. What a package can safely do with cloud credentials

| Rule | Why |
|---|---|
| **Read-only roles only**: AWS `SecurityAudit` plus `ViewOnlyAccess` (Prowler's set); GCP `roles/iam.securityReviewer` plus `roles/viewer`; Azure `Reader` plus `Security Reader` | A posture scanner that can write is an attack path. The GCP and Azure role names are Inference, from the providers' standard roles; I did not fetch those pages. |
| **Refuse a scan principal that can write.** On AWS, `iam:SimulatePrincipalPolicy` against a few write actions answers this. `SecurityAudit` grants `iam:SimulatePrincipalPolicy` and `iam:SimulateCustomPolicy` (policy document v96, https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SecurityAudit.html). | It makes "read-only" a check, not a convention. **Unverified:** how the simulation treats an assumed-role session, as opposed to the role itself. No surveyed tool does this refusal. |
| **No cloud credential in an agent session or an unattended sandbox.** A live scan is a step the operator launches, or a CI job with its own OIDC role. | Every credential-harvesting incident above read from where the code ran. |
| **Results stay local** in a gitignored file, never in a commit or a PR comment | Even a read-only scan output is a map for an attacker (Inference). |
| **Short-lived sessions only** (SSO, `credential_process`, OIDC); static keys refused or warned | Datadog's key-age figures. |
| **Pinned scanner binaries and images by digest**, with checksums verified | GHSA-69fq-xp46-6x23 lists "images referenced by digest" and "binaries built from source" as not affected. |
| **External ID and a narrow trust** for a cross-account scan role | Prowler requires an External ID against the confused-deputy problem. |

## 6. What DevScene has and would take from this part

**What DevScene has (Documented).**

- **Credential files denied to the sandbox.** The unattended profile denies `~/.aws`, `~/.config/gcloud`, `~/.azure` and `~/.kube` to sandboxed commands (`cli/templates/claude/settings.autonomous.json:129-146`). Its own `_README` text states that each path is mirrored as `Read` deny rules (`settings.autonomous.json:29`). Those rules are rendered with the home directory filled in, so they do not appear in the template.
- **No cloud names in the strip list.** The profile's `envVars` list names `GH_TOKEN`, `GITHUB_TOKEN`, `HARNESS_PR_TOKEN`, `NPM_TOKEN`, `ANTHROPIC_API_KEY` and `CLAUDE_CODE_OAUTH_TOKEN`, and no cloud variable (`settings.autonomous.json:147-154`).
- **Network deny-by-default.** The sandbox network is `"strictAllowlist": true` with `"allowedDomains": []` (`settings.autonomous.json:125-127`).
- **The session strip set.** The watcher removes every profile `envVars` name except `ANTHROPIC_API_KEY` and `CLAUDE_CODE_OAUTH_TOKEN`. It also removes its own `SESSION_ENV_STRIP_EXTRA="DEVSCENE_PUSH_URL DEVSCENE_GIT_TOKEN"`. The strip set "wins over `sandbox.passEnv`" (`scripts/autonomous-watcher.sh:549-554`, `:3293`, `:3513-3521`).
- **Cloud variables are absent by default in local runs.** A local session also runs under an allow-list that removes every name not in `SESSION_ENV_BASE` or `sandbox.passEnv`. "A job skips it" (`scripts/autonomous-watcher.sh:555-558`). A Bedrock or Vertex setup "and the cloud credentials they need" are "left to `sandbox.passEnv`, where the operator opts in by name" (`:3317-3321`; `docs/config.md:166`).
- **OIDC for its own release.** DevScene publishes to npm through trusted publishing: "`id-token: write` is what lets npm exchange the job's OIDC token for a one-shot publish credential" (`.github/workflows/release-npm.yml:16-20`).
- **No `id-token` in rendered workflows.** These start from `permissions: {}` (`cli/templates/github/workflows/devscene-run.yml:481`, `devscene-trigger.yml:110`), and `grep id-token cli/templates/github` finds nothing.
- **One cloud-key pattern, on eval data only.** The only cloud-key pattern in the repository is `AKIA[0-9A-Z]{16}` (`scripts/check-eval-artifacts.sh:49`), and that check scans the docs-retrieval eval data only (`:6-7`).
- **No IaC handling.** Nothing in `cli/src` reads Terraform, Kubernetes or Helm.

**Gaps (Inference).**

1. **A cloud key passed to the session is readable by sandboxed code.** A Bedrock or Vertex operator lists the cloud variables in `sandbox.passEnv`; no `envVars` entry names them, so, as I read the code, sandboxed Bash (gates, tests, install scripts) can read the key. The empty network allowlist bounds exfiltration to the adopter's `sandbox.allowedDomains`, so this is weaker than the open Shai-Hulud path, but one widened domain list leaks it. Today's code cannot give `claude` the key while denying it to Bash: adding cloud names to `envVars` strips them from the session itself, since only the two agent credentials are excepted (`autonomous-watcher.sh:3515`). **Unverified:** whether any sandbox layer strips names the session keeps; that needs a measurement.
2. **No static-cloud-key check** in the adopter's repository, in workflows (`secrets.AWS_SECRET_ACCESS_KEY` on a login action), or on the machine before an unattended run.
3. **No OIDC trust check** for an agent-built application that deploys from Actions: no warning on a missing or wildcard `sub`, and none on the 2026-07-15 format change.
4. **No IaC scan as a run gate.** An agent that writes Terraform or Kubernetes YAML gets no misconfiguration feedback before a human reviews it.

## What the package would hold for this part

| # | Check | Own / wrap | Mode | Severity | Evidence | DevScene use |
|---|---|---|---|---|---|---|
| C1 | **Static cloud key in the repository** (AWS `AKIA…`/`ASIA…`, GCP service-account JSON, Azure client secrets) | wrap gitleaks (MIT), or own a small pattern set; trufflehog only as an adopter-installed binary | offline | high | GitGuardian 2026; Codefinger; Sysdig | `doctor` warn; a run gate on the branch diff |
| C2 | **Static cloud key in a workflow** (`aws-access-key-id: ${{ secrets.* }}`, `credentials_json:`, `creds:`) where OIDC is available | own | offline | medium | Datadog key age; TeamPCP harvested runner secrets | `doctor` over `.github/workflows/`; fork 03's workflow audit is the natural home |
| C3 | **OIDC trust grading**: `id-token: write` only where needed; AWS trust pins `aud` and `sub`; GCP attribute condition on `repository_owner_id` rather than `repository_owner`, and the service-account binding narrowed to a repository through `principalSet://…/attribute.repository/…`; Azure subject exact or flexible expression bound to IDs; ID form for repositories after 2026-07-15 | own (joins workflow and cloud trust) | offline (IaC) or read-only API plus `gh api` | high (no AWS `sub`), medium (`sub` wildcard; GCP owner-only with no repository-narrowed binding), info (GCP owner-only narrowed by the binding; the `sub` format). The grading is Inference. | Wiz on missing `sub`; GitHub changelog 2026-04-23; Microsoft immutable-subject guide | `doctor` when workflows use a cloud login action |
| C4 | **Agent cloud-credential exposure**: long-lived keys in `~/.aws/credentials` or a service-account ADC; cloud names in an agent's `env` or in a kept-variables list | own | offline, local | high when unattended | Shai-Hulud 2.0 and Mini Shai-Hulud file reads; the Amazon Q attempted prompt aimed at cloud resources | warning or refusal before an unattended run; DevScene maps `sandbox.passEnv` onto the generic check |
| C5 | **IaC misconfiguration**: public storage and snapshots, `publicly_accessible` databases, `HttpTokens` optional, wildcard IAM, unencrypted volumes, `0.0.0.0/0` on admin ports, privileged pods | wrap Checkov (default) or Trivy `config` (pinned); Kubescape for Kubernetes | offline | per tool | Datadog public-bucket and IMDSv2 rates; F5 SSRF campaign | a run gate when the diff touches IaC; skipped without IaC |
| C6 | **SSE-C and destructive-action guardrails declared** (SCP or bucket policy denying SSE-C; versioning and Object Lock on backups) | own a few rules or custom policies for the wrapped scanner | offline / API | medium | Codefinger; Storm-0501 | no |
| C7 | **Live posture**: key age, unused keys, public buckets, snapshots, AMIs and databases, IMDSv2, CloudTrail, GuardDuty or Security Hub on or off, secrets-manager policies | wrap Prowler | read-only API, operator-launched | per Prowler | Datadog 2025; Prowler's snapshot and RDS checks | no; DevScene never holds the credentials |
| C8 | **Scan-credential guard**: refuse a writing principal, refuse static keys, keep results gitignored | own | read-only API (`iam:SimulatePrincipalPolicy`) | a guard | section 5 | the package's own safety |
| C9 | **Pinned scanner provenance**: every wrapped binary or image by version and checksum or digest | own (the wrapper's install path) | offline | high | GHSA-69fq-xp46-6x23; the KICS action hijack | every wrapped tool in every part |

**What DevScene would take:** C1, C2, C3 and C4, plus C5 as an optional run gate. It would take nothing of C6–C8, and it inherits C9 through whatever the package wraps. C4 is the check closest to DevScene, because it covers what an unattended agent session can reach.

## Open questions

1. **How DevScene splits a cloud key between the `claude` process and Bash.** Two candidate routes exist:
   - a profile `envVars` entry together with a watcher-side exception for the cloud names the operator passes;
   - the operator using a `credential_process` or SSO profile, so that no key sits in the environment at all.

   Both are DevScene changes for a later branch. A measurement of what a passEnv name reaches in sandboxed Bash should come first.
2. **The default IaC scanner.** Checkov (Python, Apache-2.0) or Trivy (one binary, with a 2026 compromise on record).
3. **Live posture in a first version?** Should C7 ship in a first version, or be documented as "run Prowler yourself"? Prowler already does it well, and wrapping it adds credential-handling risk.
4. **Cloud-key patterns.** Should the package carry its own patterns, or wrap gitleaks? Fork 04 weighs the same question for secrets in general.
5. **A hosted mode.** A mode that scans adopters' clouds would hold their read credentials. That is an accountability step only the maintainer can take. Nothing above closes it off.
6. **Unverified before reliance:**
   - Wiz's claim that AWS now refuses sub-less GitHub trust policies;
   - Datadog's "500+ exposed role ARNs" figure;
   - the Checkov and Trivy rule IDs for OIDC trust;
   - Azure flexible credentials' GA status.

## Fork verdict

The most damaging 2025–2026 cloud incidents (Codefinger, Sysdig, Storm-0501, Shai-Hulud) each began with a credential plus a configuration that let it reach too far, never a cloud flaw. A neutral package covers the static half well: wrap Checkov, Kubescape and Prowler (all Apache-2.0), and own the joining checks no tool frames: OIDC trust across the workflow and AWS, GCP or Azure; static keys in workflows; agent cloud-credential exposure. The runtime half belongs to the providers and stays out of reach. GPL and AGPL tools are only called as adopter-installed binaries, and the March 2026 Trivy and KICS compromises make pinning the wrapper's own scanners mandatory. DevScene's take is C1–C4 and C5 as an optional gate. Its one real gap, a passEnv cloud key readable by sandboxed Bash and bounded by the network allowlist, cannot be closed with today's code without breaking Bedrock or Vertex, so it stays open. Confidence is high on incidents, licences and tool status (primary sources, `gh api`), lower on the figures marked Unverified.

## Review response

- **MF1:** applied. I split the Amazon Q row. AWS-2025-015 now carries only what it states: the token scope, "failed to run", no customer impact and the CVE. The pull request and the prompt are labelled as secondary 404 Media material. The incident's use as C4 evidence is softened to "an attempted prompt aimed at cloud resources".
- **MF2:** applied. I dropped the `envVars` remedy, because only the two agent credentials are excepted (`autonomous-watcher.sh:3515`), so cloud names added there would strip the session's own keys. Gap 1 is restated with the network allowlist and `SESSION_ENV_STRIP_EXTRA` in view, and the fix is now open question 1.
- **SF1:** applied. TeamPCP is attributed to Wiz, "stolen tokens" is replaced by the `cx-plugins-releases` service account, and the 2026-03-22 Docker Hub images are added.
- **SF2:** applied. The file list is now given per variant. `azureProfile.json` is dropped, and Mini Shai-Hulud is marked Documented from Microsoft.
- **SF3:** applied. Gap 1 now says "readable, exfiltration bounded by `sandbox.allowedDomains`", and names the strip set in full.
- **SF4:** applied. I added threat rows for snapshots, AMIs and databases, and for secrets managers, and added them to the C5 and C7 coverage.
- **SF5:** applied. I added a per-cloud OIDC trust table (GCP attribute condition, Azure federated credential) and extended C3 to it. Kubescape is added (Apache-2.0, pushed 2026-12-19).
- **SF6:** applied. The Datadog block is now a table, and the licence, OIDC, tier and verdict prose is compressed. The body is about 4,100 words without this section, even with the SF4 and SF5 additions.
- **NtH1:** applied. The Sysdig row is now Documented from the Sysdig post.
- **NtH2:** applied. The 3.2% and 1.5% figures are quoted with the caveat, and GitGuardian is labelled as a vendor with a stake.
- **NtH3:** applied. I now say that the template's `_README` states the `Read` mirroring, and that the rendered rules are not in the template.
- **NtH4:** applied. The Datadog and Wiz claims are removed from C3's evidence and kept in open question 6.
- **NtH5:** applied. Checked against the policy document: `SecurityAudit` v96 grants `iam:SimulatePrincipalPolicy`. How an assumed-role session is simulated stays Unverified.
- **Re-review SF7:** applied. GCP owner-only is now graded medium, or info when the service-account binding narrows it to a repository, rather than high. `repository_owner_id` is recommended over `repository_owner`, and the grading is labelled Inference, in the OIDC table and in C3.
- **Re-review NtH6:** applied. "Most widely used" is replaced by the star count from `gh api` (12,069) and its CNCF status.
- **Re-review NtH7:** applied. The Prowler checks are now cited by their repository check directories and the `gh api` path. I re-listed all five names, and each exists.
