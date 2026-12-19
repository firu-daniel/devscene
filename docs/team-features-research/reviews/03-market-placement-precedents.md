# Review — 03-market-placement-precedents.md
verdict: FAIL

Checked: 8 repository claims and 22 web claims, on 2026-12-04. These held. The repository citations: PTL `### F3` line 107, PTL `### Where it runs` line 197, SME `## 3.` line 59, SIL `### 4.3` line 142 (OpenHands at $500), the SIL rulings R4.1–R4.3, `07-hosting-reconsidered.md`, and the PTL `### F2` and `## How this was researched` headings. The web claims:
- HashiCorp FY2024: $583.1M total; licence $67.6M plus support $420.9M = $488.6M; cloud $76.1M (8-K).
- GitLab Ultimate at 56% of ARR, in 9 of the top 10 deals, with ARR past $1B (Q4 FY2026 remarks).
- The Pulumi tiers: Manual, "Advisory only" at $40, Organization-managed with preventative policies at $400; RBAC, audit and SSO from Pro.
- Vibe Kanban Cloud: 2026-02-03, $30/user/month, open source and self-hostable, no roles. The shutdown: 2026-04-10, "the vast majority are free users", refunds; the README says "sunsetting".
- `cursor.com/pricing` returns a 308 to `grok.com`. Engadget (2026-08-15) reports SpaceX's $60B purchase.
- Claude Code server-managed settings need Team or Enterprise and the Owner or Primary Owner role. Settings refresh hourly, take precedence over local config, and model and effort limits are enforced server-side on Enterprise. The `claude.com/pricing` tiers and prices match.
- The Claude Code GitHub Action: write-access trigger, `allowed_non_write_users`, `allowed_bots`, and "the user must click the link and create the PR themselves".
- The Copilot cloud agent: `copilot/` branch, cannot approve or merge, Actions wait for approval by a write-access user. The agent control plane went GA on 2026-02-26.
- Atlantis: any user with read permission can approve.
- Temporal: `noopAuthorizer` "allows every API request".
- OpenHands Teams: $500, 10 users, $50 per extra seat, self-hosted, RBAC, SSO and budgets.
- Devin Teams: $80 flat, up to 100 members.
- The HCP Terraform tier conflicts are reported faithfully.
- sso.tax: GitHub and Docker entries and dates.
- Docker Settings Management quote.
- The Cursor/Grok enterprise docs content.

Statement labels are mostly honest: Gartner, n8n's ARR and Cursor's acquisition are correctly Unverified. Fixed opening and closing are present. The fork argues against the maintainer's lean where its evidence does, and it stays inside the settled framing: no per-run pricing, licence treated as a lever, hosting weighed.

## Must Fix

1. **Vibe Kanban is misclassified as a "viewer that runs never pass through", and the verdict leans on that.** Vibe Kanban is a board that *dispatches* Claude Code, Codex and Gemini CLI into workspaces; §3's own first line says so. Runs start from the board, so it is the launcher, not a passive viewer. That puts it closer to R7 (client is the runtime) than to placement S as the brief defines it for Studio, which reads `gh`/`git` while runs start on Actions. The verdict line "What has no paying precedent: team features held only in a viewer that runs never pass through. The one close case, Vibe Kanban…" and §5 → "Inference, which earn" bullet 3 therefore misstate the precedent. They also make the S conclusion look evidenced when it rests on R1 logic alone. Change it to: Vibe Kanban shows that paid *collaboration on a board that launches agents* did not sell. No precedent was found either way for team features in a pure viewer. The "advisory only" judgement on S comes from R1 (where runs pass), not from a market case. Keep R8, re-labelled accordingly, and drop "One failure, no success" from the §6 S row, or qualify it.

2. **The Claude Code managed-settings precedent is transferred without the property that makes it enforce.** What transfers #3 and the verdict ("the harness enforces a small policy file") present "a plain policy file that the engine enforces" as the shape to copy. Claude Code's file and OS channels hold because they sit where the developer cannot write, or come from the server. `https://code.claude.com/docs/en/admin-setup` says plist/HKLM "resist tampering because they require admin privileges to write", and the file path sits under `/Library/Application Support`, `/etc` or `Program Files`. It also says the user-writable HKCU key is "a convenience default rather than an enforcement channel". A policy file committed in the adopter's repository is the HKCU case: any committer, or the agent's own branch, can edit it. The brief's check 5 names exactly this ("a config file any committer can edit"). State where a DevScene policy file must live to be enforcement rather than advice, and say this is what the precedent actually transfers. Options:
   - read from the default branch only, never from the run's branch;
   - protected by CODEOWNERS plus a ruleset;
   - held in an org-level config repository;
   - delivered as an Actions variable or secret only admins set.

   Without this, transfer #3 and the G-plus-P verdict overstate what the precedent shows.

## Should Fix

1. **Grafana is misquoted, and a figure has no source.** The press release says "driven by Grafana Cloud expansion and adoption of the company's AI-powered solutions"; the word "mainly" does not appear. The "$400M (2025-09)" figure is not on the cited page, and no other source is given. §4's "There, hosting earns, not the RBAC edition" leans on the inserted "mainly". Quote it exactly, cite or drop the $400M, and soften the inference: growth is credited to Cloud *and* AI products, with no split by edition.

2. **The timing of Docker's "4X" is wrong, and R7's "Yes" leans on it.** The Docker blog's ARR of over $50M, "more than 4X", is for the fiscal year ending 2022-01-31. That is the year in which the company-size licence was *announced* (2021-08-31), and its grace period ended on 2022-01-31. So it is not "the fiscal year after" the licence. The post credits customer support in general and never mentions the licence change. Correct the date, and drop "coincided with" in §4. R7's "earns because the licence was tied to company size" then needs a source that shows the paid revenue after 2022, or an Inference/Unverified label.

3. **Pulumi's "Advisory only" tier is read as evidence that a UI-only rule is advisory.** On Pulumi, Essentials-advisory and Pro-preventative run through the same Pulumi Cloud path. The difference is a pricing gate, not where the rule lives. (Free's "Manual" means running packs locally with the CLI, which can itself fail a preview.) §1.2 bullet 1 and transfer #1 ("as Pulumi's 'Advisory only' tier shows") misuse it. R1 still holds on Sentinel-in-pipeline, Docker and Claude Code. Cite those and describe Pulumi as a pricing ladder.

4. **The "top business tier" generalisation is overstated and labelled Documented.** SSO is on Claude Team (the middle business tier), Devin Teams and OpenHands Teams, not the top tier. OpenHands puts RBAC in Teams. Cursor's tiers could not be read (308 redirect; $40 is Unverified), yet Cursor is counted in a Documented claim. Rephrase as "RBAC, SCIM, audit and compliance export sit in the top tier; SSO and spend caps often one tier lower". Drop Cursor from the Documented list, or mark its part Unverified.

5. **The Vibe Kanban shutdown is understated as "the hosted service".** The post announces that bloop, the company, is closing. The product continues as community-maintained open source, local-only; the repository is not archived, was pushed 2026-12-01 and has about 28.9k stars. A company wind-down ten weeks after a tier launch is weak evidence about the tier itself. R8's "No" and the verdict's "closed within about ten weeks" should say that the company closed, and that the reason given was its business model across a mostly free base.

6. **A self-managed paid control plane is missing, which weakens the R4 and P-row claim "earns only where the policy side is hosted or seat-based".** HashiCorp's $488.6M self-managed revenue, which the fork itself cites, includes Terraform Enterprise: a customer-hosted control plane that carries Sentinel, RBAC and audit. That is a paid policy layer with no vendor hosting, directly relevant to a non-hosted Studio or module. Add a TFE row or note. Also label §4's "governance-heavy enterprise editions earned through self-managed licences" as an Inference: the 8-K does not split self-managed revenue by product (Vault, Consul, TFE).

## Nice to Have

1. Citation form: PTL's section is `## The paid team layer` → `### Where it runs`, not `### The paid team layer`.
2. §2 attaches the Claude "work[s] with any provider" quote to `managed-settings.json`. On the page that phrase is about plist and HKLM, although the file path is also usable on any provider. Re-quote.
3. Cursor's docs now describe the product as "Grok Build" (`docs.grok.com` says it is moving from `cursor.com`); name it. Its TUI also pins sandbox and permissions in a local `requirements.toml`, a second file-based client-enforcement case for R4.
4. The Copilot row omits two documented facts that bear on G:
   - "Only users with write access to the repository can trigger Copilot cloud agent", and comments from users without write access are never shown to it. This is the "who may start" primitive.
   - On an existing PR, the agent can push to that PR's branch, not only to `copilot/`.
5. Add GitHub's "Enterprise managed permissions for Copilot agent operations" (changelog 2026-09-09; Business and Enterprise). It offers block, require-approval or allow per operation, per enterprise team, and cannot be overridden by user settings or saved approvals. GitLab Duo Agent Platform's tool governance is a second case. Both strengthen §2's point that the approval vendors sell is tool-level and centrally managed, and that forge vendors earn it (R5).
6. Length is about 5,270 words including table markup, over the brief's 2,000–4,000. The §1.1 revenue column, where it is "None found" for most rows, and §7 can be cut.
