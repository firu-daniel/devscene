# Review — 07-cloud-and-storage.md
verdict: FAIL
Checks run 2026-12-21: 14 repository citations checked; 11 web fetches (GHSA-69fq-xp46-6x23, AWS-2025-015, GitHub changelog 2026-04-23, Wiz KICS post, F5 Labs, Prowler AWS auth docs, Datadog State of Cloud Security 2025, Microsoft Shai-Hulud 2.0 blog, Datadog Security Labs Shai-Hulud 2.0, GitGuardian 2026, Sysdig); 2 web searches; 16 `gh api` GET calls (licences, archive state, Steampipe issue #488 and LICENSE history, ScoutSuite latest release, Prowler check directories, Kubescape).

## Must Fix

MF1. The Amazon Q row (line 26) cites AWS-2025-015 for "A pull request had planted a prompt telling the agent to delete local files and cloud resources". The bulletin says none of this.
- Evidence: https://aws.amazon.com/security/security-bulletins/AWS-2025-015/ says only that the actor "was able to commit malicious code" because of "an inappropriately scoped GitHub token in their CodeBuild configuration". It adds that the code "failed to run" because of a syntax error, and that no customer environment was affected (CVE-2025-8217).
- Where the detail comes from: the pull request and the wipe-prompt content come from 404 Media, as relayed by secondary coverage, for example https://www.tomshardware.com/tech-industry/cyber-security/hacker-injects-malicious-potentially-disk-wiping-prompt-into-amazons-ai-coding-assistant-with-a-simple-pull-request-told-your-goal-is-to-clean-a-system-to-a-near-factory-state-and-delete-file-system-and-cloud-resources.
- Change:
  - Split the row. The token-scope root cause and the "never ran" outcome are Documented from AWS. The pull request and the prompt text are secondary (Unverified, or cite the 404 Media report).
  - The incident is a CI token-scope and release-pipeline compromise. It is not an agent that actually held cloud credentials. Soften its use as the evidence for C4 (line 140, line 185) to "an attempted prompt that targeted the user's cloud credentials".

MF2. Open question 1 (line 196) proposes adding cloud names to the profile's `envVars`, saying this "would cut Bash access and leave the `claude` process its access". The code does the opposite.
- Evidence: the watcher builds its session strip set from every profile `envVars` name. It excepts only `ANTHROPIC_API_KEY` and `CLAUDE_CODE_OAUTH_TOKEN` (`scripts/autonomous-watcher.sh:3513-3521`, the `case "$name" in '' | ANTHROPIC_API_KEY | CLAUDE_CODE_OAUTH_TOKEN) continue`). The strip set "wins over `sandbox.passEnv`" (`scripts/autonomous-watcher.sh:551-554`; `docs/config.md:166`, "A name in the watcher's credential strip set is removed whatever this list says").
- Consequence: an `AWS_*` name added to `envVars` is unset from the `claude` session itself, which breaks Bedrock.
- Change: restate the remedy. It needs the profile `envVars` addition together with a watcher-side exception for the cloud names an operator passes, which is a DevScene change for a later branch. Or say that the split between the claude process and Bash cannot be expressed with today's code. Make the same correction to gap 1 (line 173).

## Should Fix

SF1. The Trivy row (line 25) names the campaign *TeamPCP* under the GHSA citation, and says the KICS tags were "hijacked with stolen tokens".
- Evidence: GHSA-69fq-xp46-6x23 does not name TeamPCP. It mentions only a `tpcp-docs-` exfiltration-repository prefix.
- Evidence: Wiz (https://www.wiz.io/blog/teampcp-attack-kics-github-action) attributes the campaign to TeamPCP "with high confidence". It says the 35 tags were repointed through the compromised `cx-plugins-releases` service account (GitHub ID 225848595), with exposure from 12:58 to 16:50 UTC on 2026-03-23. It does not say "stolen tokens".
- Change: attribute TeamPCP to Wiz, and replace "stolen tokens" with "a compromised service account". Optionally add the v0.69.5/v0.69.6 Docker Hub images (2026-03-22) and the Checkmarx `ast-github-action` and OpenVSX extensions, from the same Wiz post.

SF2. The Shai-Hulud 2.0 row (line 24) lists `~/.aws/credentials`, `application_default_credentials.json` and `azureProfile.json` as read by 2.0. Two of the three are not in either cited source.
- Evidence: the Datadog Security Labs post names only `.config/gcloud/application_default_credentials.json`, together with IMDS calls and secret-store reads.
- Evidence: the Microsoft blog names `~/.aws/credentials` only in its *Mini Shai-Hulud* (May 2026) section, and does not name `azureProfile.json` at all.
- Evidence: the Microsoft blog does state the 2026-05-11 resurgence directly, so it is not Unverified.
- Change: give the file list per variant from these sources, drop `azureProfile.json` or find a source for it, and mark Mini Shai-Hulud as Documented.

SF3. Gap 1 (line 173) calls a passEnv cloud key in sandboxed Bash "the Shai-Hulud path" without weighing the profile's network sandbox. It also describes the strip set incompletely.
- Evidence: `cli/templates/claude/settings.autonomous.json:125-127` (`"strictAllowlist": true`, `"allowedDomains": []`). The file denies at lines 129-146 cover the credential files.
- Evidence: the strip set also holds the watcher's own `SESSION_ENV_STRIP_EXTRA="DEVSCENE_PUSH_URL DEVSCENE_GIT_TOKEN"` (`scripts/autonomous-watcher.sh:3293`).
- Change: say the key would be *readable* by sandboxed code, with exfiltration bounded by the adopter's `sandbox.allowedDomains`. Name the strip set as profile `envVars` minus the two agent credentials, plus `SESSION_ENV_STRIP_EXTRA`.

SF4. Coverage: the brief names exposed snapshots, misconfigured managed databases and secrets managers as threats in this part. None of them appears in the threats table or in C5–C7.
- Evidence: Prowler ships `ec2_ebs_public_snapshot`, `ec2_ebs_snapshot_account_block_public_access`, `rds_snapshots_public_access`, `documentdb_cluster_public_snapshot` and `ec2_ami_public` (`gh api repos/prowler-cloud/prowler/contents/prowler/providers/aws/services/{ec2,rds}`).
- Change: add a threat row, or at least a line, for public snapshots and AMIs and for public managed databases, and name these as C7 coverage. Add a line on secrets-manager exposure, which Shai-Hulud 2.0 read according to Datadog.

SF5. Coverage: C3 grades only the AWS trust policy (`iam:GetRole`), although the mechanism section names GCP and Azure.
- Gap: GCP Workload Identity Federation attribute conditions and Azure federated-credential subject matching are the same check on the other two clouds.
- Gap: Kubernetes posture lists only static linters. Kubescape (`kubescape/kubescape`, Apache-2.0, active, pushed 2026-12-19, CNCF) is the widely used open-source Kubernetes posture and manifest scanner, and it is missing from the table.
- Change: extend C3 to the GCP and Azure trust equivalents, or scope C3 to AWS explicitly. Add Kubescape to the IaC and Kubernetes table, with its licence.

SF6. Length: `wc -w` gives 4 725 words, against roughly 2 000–4 000.
- Change: trim. Candidates are the Datadog bullet block, which could become a two-row table, and the duplicated licence sentences in section 3 and the verdict.

## Nice to Have

NtH1. The Sysdig row (line 20) is marked Unverified "I did not fetch the Sysdig post".
- Evidence: the post confirms the 2025-11-28 observation, the 2026-02-03 publication, valid credentials in public S3 buckets holding RAG data, the `UpdateFunctionCode` injection into an admin-role Lambda (`EC2-init`), 8 minutes to admin, 19 principals, and the LLM assessment.
- Change: make the row Documented.

NtH2. GitGuardian "about twice the baseline" (line 40) is a derived ratio.
- Evidence: the source says "a 3.2% secret-leak rate, versus a 1.5% baseline", and adds that the gap "should not be read as a simple tool failure".
- Change: quote the figures and the caveat. GitGuardian sells secret scanning, so label it as a source with a stake.

NtH3. The citation `cli/templates/claude/settings.autonomous.json:29` for "mirrors them as `Read` deny rules" points to a `_README` sentence. The rules themselves are rendered with the home directory substituted, so they are not in the template.
- Change: cite the generator that emits them (`cli/src/generators/sandboxProfile.ts` or `permissionProfile.ts`, whichever renders them, at line level), or say that the README states it.

NtH4. Two OIDC claims in line 123 have no primary source.
- Evidence: the Datadog figure ("more than 500 exposed role ARNs across more than 275 accounts") is not in the State of Cloud Security 2025 page, which has no OIDC section.
- Evidence: a search for the "AWS refuses new sub-less policies" claim found no AWS source either.
- Change: drop both from C3's evidence column, or find the primary report. Keep them in Open question 6.

NtH5. C8 relies on `iam:SimulatePrincipalPolicy`, but the fork does not say whether the AWS-managed `SecurityAudit` plus `ViewOnlyAccess` set grants that call, or how it applies to an assumed-role session.
- Change: mark this Unverified, or check the policy document, so that C8 is shown to work with the read-only set the fork itself prescribes.

Verified as stated:
- **Trivy (GHSA-69fq-xp46-6x23).** v0.69.4 on 2026-03-19; 76 of 77 `trivy-action` tags and all 7 `setup-trivy` tags; "50+ filesystem paths" and "AWS/GCP/Azure credentials"; the `Runner.Worker` memory dump; CVE-2026-33634; "images referenced by digest" and "binaries built from source" not affected.
- **KICS.** 35 tags on 2026-03-23.
- **AWS-2025-015.** Dated 2025-07-23, extension version 1.84.0.
- **GitHub OIDC `sub` claim** (changelog 2026-04-23). The ID form applies from 2026-07-15 to new, renamed and transferred repositories on github.com, and existing repositories opt in. It does not apply to GHES, which the fork could add.
- **F5 Labs.** Probes from 2025-03-13 to 2025-03-25, the six parameter names, and IMDSv2 as the fix.
- **Prowler.** `SecurityAudit` plus `ViewOnlyAccess` plus an add-on policy, and the External ID requirement.
- **Datadog 2025 figures.** 59%, 55%, 40%, 10%, 49%, under 3%, 1%, 83%, 1.3%, 19.4% and 23%.
- **GitGuardian.** 28.65 million.
- **Microsoft.** trufflehog used by Shai-Hulud 2.0.
- **Licences and status.**
  - Steampipe and Powerpipe are AGPL-3.0, Steampipe since 2021-05-20 (issue #488, which moved it from MPL-2.0). `steampipe-plugin-aws` and `steampipe-mod-aws-compliance` are Apache-2.0.
  - ScoutSuite is GPL-2.0, not archived, last release 5.14.0 on 2024-05-10, last push 2025-09-23.
  - CloudSploit is GPL-3.0, last push 2026-09-22.
  - trufflehog is AGPL-3.0.
  - Checkov, Prowler and KICS are Apache-2.0.
  - Terrascan (Apache-2.0) and kubeaudit (MIT) are archived. tfsec is MIT and not archived.
- **The `envVars` list.** `cli/templates/claude/settings.autonomous.json:147-154` holds exactly `GH_TOKEN`, `GITHUB_TOKEN`, `HARNESS_PR_TOKEN`, `NPM_TOKEN`, `ANTHROPIC_API_KEY` and `CLAUDE_CODE_OAUTH_TOKEN`, with no cloud name. The credential file denies for `~/.aws`, `~/.config/gcloud`, `~/.azure` and `~/.kube` are at lines 129-146.
- **The watcher.** `scripts/autonomous-watcher.sh:555-558` (the allow-list quote and "A job skips it") and `:3317-3321` (Bedrock/Vertex left to `sandbox.passEnv`) are quoted correctly. `SESSION_ENV_BASE` (`:3331-3338`) holds no cloud name, so cloud variables are absent locally by default.
- **Other repository citations.** `.github/workflows/release-npm.yml:16-20`; `permissions: {}` at `cli/templates/github/workflows/devscene-run.yml:481` and `devscene-trigger.yml:110`; no `id-token` under `cli/templates/github`; `AKIA[0-9A-Z]{16}` at `scripts/check-eval-artifacts.sh:49` with an eval-data-only scope at lines 6-7; no Terraform or Helm reader in `cli/src`.
- **Brief compliance.** The fixed opening, the three closing sections, the own or wrap marking on every check and the DevScene-use column are present. No settled framing is reopened.

## Re-review
verdict: PASS
Checks run 2026-12-21: the revised file read in full, with `## Review response` (13 lines); repository citations `scripts/autonomous-watcher.sh:3515`, `:549-554` and `:3293` and `settings.autonomous.json:125-127` rechecked; 4 web fetches (AWS SecurityAudit policy page, Google WIF for deployment pipelines, Microsoft Entra create-trust page, Microsoft immutable-subjects migration guide).

Resolved as the response claims:
- **MF1:** the Amazon Q row now separates what AWS documents (the token scope, "failed to run", CVE-2025-8217) from 404 Media's secondary account. C4 now cites "the Amazon Q attempted prompt aimed at cloud resources".
- **MF2:** the `envVars` remedy is gone. Gap 1 and Open question 1 now say that adding cloud names to `envVars` strips them from the session, and `autonomous-watcher.sh:3515` is the `ANTHROPIC_API_KEY | CLAUDE_CODE_OAUTH_TOKEN` exception line.
- **SF1–SF6 and NtH1–NtH5:** applied as stated. The body is about 4 100 words, which is acceptable.

The new material, checked:
- **`SecurityAudit`:** the policy page shows v96, with `iam:SimulateCustomPolicy` and `iam:SimulatePrincipalPolicy` at lines 900-901 of the fetched document.
- **Azure:** the create-trust page confirms an exact `subject` match, "Wildcard characters aren't supported in any federated identity credential property value", the audience `api://AzureADTokenExchange`, and "Flexible Federated identity credential (preview)".
- **Microsoft migration guide:** it exists, and it says a flexible credential for GitHub "must match the `sub` claim" and `repository_id` and/or `repository_owner_id`.
- **GCP:** the page confirms that an attribute condition is required, and that the `repository_id` and `repository_owner_id` claims are recommended ("unique and can't be reused").
- **The new threat rows:** the Prowler check names in the snapshot, AMI and database row match `gh api`. The secrets-manager row matches Datadog Security Labs.
- **Kubescape:** Apache-2.0, pushed 2026-12-19, as stated.

### Should Fix

SF7. The GCP row of the per-cloud OIDC table (line 95) and C3 (line 143) grade "a condition on the owner only" as a high-severity failure. Google's own guidance is an owner-level condition.
- Evidence: https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines says "you must use an attribute condition that restricts access to tokens issued by your GitHub organization", and its GitHub examples condition on `repository_owner`. A check that marks Google's documented baseline as high would flag most GCP adopters.
- Change: label the grading as Inference. Rate owner-only as medium, or as info when the service-account binding narrows it to a repository through `principalSet://…/attribute.repository/…`. Recommend `repository_owner_id` over `repository_owner`, which the same page supports.

### Nice to Have

NtH6. Kubescape is called "the open-source Kubernetes posture scanner most widely used" (line 60) with no source.
- Change: cite an adoption figure (stars, CNCF status) or drop "most widely used".

NtH7. The snapshot, AMI and database row (line 22) cites the Prowler checks "per this fork's review".
- Change: cite the `gh api` path, or the check directory URLs in `prowler-cloud/prowler`, directly, not the review.

Counts: Must Fix 0, Should Fix 1, Nice to Have 2.
