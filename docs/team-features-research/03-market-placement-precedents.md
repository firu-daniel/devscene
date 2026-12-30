# Team features research — Market placement precedents

**Who reads this:** the maintainer deciding where roles, permissions, approvals, policy, budgets, analytics and audit live (harness, Studio, split or GitHub), and the synthesis author. **It owns:** what comparable developer tools and AI coding agents do with team features: where those features live, what is free and what is paid, how enforcement works, and what is published about the revenue they bring. **It does not own:** what this repository or Studio has today (forks 01 and 02), or licence mechanics (fork 04). Where a precedent bears on a placement, this fork says so. It does not design the boundary.

## How this was researched

- **Date and route.** Web-first, on 2026-12-04. All URLs were retrieved that day. I used vendor pricing and tier pages, vendor docs, SEC filings and company press releases first, and secondary press only where no primary source answered. Sources are numbered **[n]** and listed in `## Sources`. Forks 01, 02 and 04 were not read. For this repository I read only the earlier answers the brief names, so I could mark where this fork disagrees with them.
- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`:
  - **Documented:** a source states it.
  - **Inference:** this fork's own conclusion.
  - **Unverified:** only a secondary source says it, or sources disagree.
- **Placement names** are the brief's: **H** (the harness owns), **S** (Studio owns), **P** (primitives split), **G** (GitHub owns). In market terms:
  - H means team features inside the open engine or CLI, free or unlocked by a licence key;
  - S means team features only in a UI the engine knows nothing about;
  - P means the engine carries enforcement hooks and a control plane supplies policy and UX;
  - G means the forge supplies identity, roles and approvals.
- **Pages that failed:**
  - `cursor.com/pricing` and `cursor.com/docs/enterprise` redirect (308) to `grok.com` and `docs.grok.com`.
  - Both `gartner.com` press releases returned 403, so the Gartner claims are search excerpts and are marked Unverified.
  - GitLab's handbook pricing page redirects to a login, and the stewardship page's body did not render.
  - `chatgpt.com/pricing` lists no Codex admin controls.
  - Dagster's OSS deployment page says nothing about authentication.
- **Found nothing usable:** a free-to-paid conversion rate for RBAC, approvals or audit; an independent survey on paying for approvals around AI coding agents (vendor guides from CodeRabbit, ContextQA and Teamazing carry unsourced statistics); a standalone price for Spotify's RBAC plugin; OpenHands revenue.
- **Skimmed, nothing to add:** OpenTofu has no team features in its docs; governance comes from runners such as Atlantis and Spacelift (policy engine from $399/month, audit on Enterprise) [6][9]. Renovate/Mend has no RBAC tier [38]. Sweep is reported offline since 2026-10 (**Unverified**) [56].

---

## 1. Engine-plus-UI developer tools

### 1.1 The table

"Open engine" means the free, self-run part; "paid layer" means what a tier or licence adds. Documented unless marked. Revenue is given only where a figure was found.

| Product | Team features in the open engine | Team features in the paid layer | Where enforcement runs |
|---|---|---|---|
| **Terraform / HCP Terraform / TFE** | None in the CLI | HCP Free: team management, SSO, one policy set of up to 5 policies. Essentials: custom RBAC. Standard: Sentinel/OPA and audit logging; the page conflicts on whether audit starts at Standard or Premium [1][2]. **Terraform Enterprise** is the same control plane, run by the customer [2] | The HCP or TFE run pipeline. A soft-mandatory failure can be overridden by users holding "Manage Policy Overrides" [3]. "Anyone who can merge changes to that repository's main branch can indirectly queue plans" [4]. **Revenue:** FY2024 $583.1M: $488.6M self-managed licence and support, $76.1M cloud-hosted [5] |
| **Atlantis** | Who may run `plan` and `apply` (`--gh-team-allowlist`, or a `team_authz` command that receives the user's GitHub teams). Apply requirements: `approved`, `mergeable`, `undiverged` [7][8] | None; no paid tier | In the runner, on GitHub signals. "Any user with read permissions to the repo can approve" [8] |
| **Pulumi** | CLI and SDK are open source, "no restrictions" offline. Policy packs can be run by hand ("Manual") [10] | Essentials ($40/month): policy "advisory only". Pro ($400/month): "organization-managed, preventative" policies, RBAC, custom roles, audit, SSO [10] | Pulumi Cloud for both paid levels. Advisory versus preventative is a **pricing gate on the same path**, not a difference in where the rule lives |
| **Temporal** | Authorization is a plug-in pair (ClaimMapper, Authorizer). The default `noopAuthorizer` "allows every API request" [11] | Cloud: user roles and audit logging on all plans. SCIM is a $500/month add-on on Business [12] | Self-hosted: whatever the operator plugs in. Cloud: the service |
| **Dagster** | No auth or RBAC documented for OSS (**Unverified**: the docs are silent) | Starter ($100/month): fixed roles per deployment. Pro: per-project roles, SSO, SCIM, audit [13] | Hosted control plane |
| **Prefect** | RBAC and SSO are placed in Cloud [14] | Team ($100/user/month): 24-hour audit log. Enterprise: RBAC plus ACLs, SSO, SCIM [15] | Hosted control plane |
| **Airflow / Astronomer** | Full RBAC: Admin, Op, User, Viewer, Public, custom roles, per-DAG access [16] | Astro: custom RBAC and SCIM on Enterprise; audit retention by tier [17] | The engine. Astro sells hosting |
| **Argo CD / Akuity** | Full RBAC: `policy.csv` in `argocd-rbac-cm`, `readonly` and `admin` roles, SSO group mapping [18] | Akuity Pro from $495/month: hosted instances, audit retention of 6 months (1 year on Enterprise), Enterprise SSO [19] | The engine. Akuity sells hosting and audit retention |
| **Backstage / Spotify / Roadie** | Permission framework in core, but "By default, Backstage endpoints are not protected" [20] | Spotify's RBAC was sold as a premium plugin and is now bundled into Spotify-hosted Portal [21]. One AWS listing shows $35,000 for 12 months (**Unverified**, search excerpt). Roadie: custom RBAC on Growth [22] | The engine checks permissions. The paid plugin supplies policy and admin UI |
| **n8n** | Community lacks team projects, sharing, SSO, environments, Git version control, log streaming [23] | A licence key unlocks them on the same binary. Custom roles and audit on Enterprise [24]. **Revenue:** ARR "over $40M" per Bloomberg's sources (2025-08) (**Unverified**) [25] | The engine, gated by the key |
| **Grafana** | Basic roles only [26] | RBAC, fixed and custom roles on Enterprise and Cloud [26]. **Revenue:** ARR over $400M (2025-09) [27]. ARR "significantly surpassed $600M, driven by Grafana Cloud expansion" and AI-powered solutions (2026-08) [28]; no split by edition | The engine, gated by the edition |
| **GitLab CE / EE** | Roles, basic protections | MR approval rules and deployment approvals on Premium ($29/user/month) [29][30][31]. Custom roles on Ultimate [32]. **Revenue:** Ultimate is 56% of ARR and in 9 of the top 10 deals; ARR past $1B (FY2026) [33] | The engine (EE code with a licence) |
| **Gitea / Forgejo** | Gitea: MIT. Forgejo: GPL v3+, no paid edition [34] | Gitea Enterprise ($9.5–19/user/month): SAML, audit logs, priority support [35] | The engine |
| **Coder** | AGPL Community: basic roles | Premium: custom roles, groups, OIDC sync, quotas, audit, template permissions, AI Gateway [36]. $90M Series C led by KKR, itself a customer [37] | The engine, gated by a licence |
| **Docker Desktop** | Free for personal use and small companies | Business ($24/user/month): Settings Management, Registry and Image Access Management, SSO, SCIM. Audit and Hub RBAC from Team [39] | **The desktop client**, via an `admin-settings.json` file or a console policy. Enforced settings "can't be modified through the Dashboard, CLI, or configuration files"; sign-in can be enforced [40] |

### 1.2 What the engine-plus-UI tools show

- **Enforcement lives where every run passes.**
  - Terraform's CLI has no team features. Sentinel runs in the HCP or TFE pipeline, and the override is a permission held there [3].
  - Docker enforces inside the client that runs the containers [40].
  - Pulumi does not illustrate this. Its advisory and preventative tiers both run through Pulumi Cloud, so the difference is a pricing gate [10].
- **Two engine models.** Airflow and Argo CD ship full RBAC free; their companies sell hosting and audit retention [16]–[19], so RBAC is table stakes. n8n, GitLab, Grafana, Coder and Gitea gate custom roles, groups, audit and SSO behind a key in the same binary (Documented, table).
- **Committer access is a back door.** HCP documents that whoever can merge to main can queue plans [4]. **Inference:** a policy reachable through a commit is only as strong as the branch rules around it.
- **A paid control plane can be self-managed.** Terraform Enterprise is the HCP control plane (Sentinel, RBAC, audit) run on the customer's hardware [2]. HashiCorp's $488.6M of self-managed revenue includes it [5]; the 8-K does not split that figure across TFE, Vault and Consul. **Inference:** a paid policy layer does not need vendor hosting. It needs a component every run passes through, held by the customer's admins.
- **Primitives in core, policy sold on top (P in market form).**
  - Backstage core ships permission checks with no policy, open by default; Spotify sold RBAC on top, now bundled into hosted Portal [20][21].
  - Temporal ships an Authorizer interface that allows everything by default; Temporal Cloud supplies roles [11][12].
  - **Inference:** these are the closest existing shapes to P, and in both the engine is wide open until a policy is supplied.
- **A desktop client can enforce if it is the runtime.** Docker Desktop is the one desktop precedent for paid team controls [39][40]. **Inference:** Studio is not that. Studio reads `gh` and `git`, and runs start on Actions without it. A Docker-style lock in Studio would lock Studio, not the runs.

---

## 2. AI coding agents and their admin controls

| Product | Team admin features and tier | Where enforcement runs | Approvals |
|---|---|---|---|
| **Claude Code** | Team $20/seat (annual), premium seat $100: SSO, spend controls, usage analytics. Enterprise ($20/seat plus API-rate usage, 20-seat minimum): role-based permissions, audit logs, SCIM, Compliance API [41]. Server-managed settings need Team or Enterprise and the Owner or Primary Owner role [42] | The client. Managed settings "take precedence over local developer configuration" and come from the console (refreshed hourly), plist or HKLM, or `managed-settings.json` under `/Library/Application Support`, `/etc` or `Program Files`. Plist and HKLM "resist tampering because they require admin privileges to write". The user-writable HKCU key is "a convenience default rather than an enforcement channel". Model and effort limits are enforced server-side on Enterprise [43] | Tool-level allow, ask and deny rules. There is no flow where a person approves a task |
| **Claude Code GitHub Action** | Free action, the user's own credential | The workflow, using GitHub permissions: only users with write access trigger it; `allowed_non_write_users` and `allowed_bots` widen that [44] | No PR is opened automatically: "the user must click the link and create the PR themselves" (G) |
| **GitHub Copilot cloud agent** | Business $19/seat, Enterprise $39/seat [45]. Enterprise AI Controls and agent control plane (GA 2026-02): sessions, audit events, delegated AI-admin roles [46]. Enterprise managed permissions (2026-09, Business and Enterprise): per operation block, require approval or allow, which user settings and saved approvals cannot override (**Unverified**: changelog read through search excerpt) [47] | The forge. Only write-access users can trigger the agent. Rulesets apply "for both users and agents" [48][49] | The agent pushes to `copilot/` branches (or to an existing PR's branch), cannot approve or merge, and its PRs wait for a write-access user before Actions runs [49] (G) |
| **OpenAI Codex** | Workspace roles and groups, managed `requirements.toml`, Codex Cloud off by default for Enterprise until granted, Compliance API [50] | Local clients enforce delivered requirements; the cloud enforces itself | Permission profiles for commands outside the sandbox |
| **Cursor, now "Grok Build"** | Docs moved to `docs.grok.com`: SSO, SCIM, audit logs with OpenTelemetry export, run modes and sandboxing "enforced from the dashboard" [51]. Tiers and prices unreadable; Teams reportedly $40/seat (**Unverified**). The SpaceX acquisition is reported in press [52] (**Unverified**) | Hosted dashboard pushing policy to clients | Not documented |
| **Devin** | Teams: $80/month flat for up to 100 members, SSO, per-member caps "with up to 3 usage tiers". Enterprise: RBAC, SCIM, VPC [53] | Hosted | Not documented |
| **Factory** | Business (custom): SSO, SCIM, audit, "model selection, autonomy level, model access controls, org-level deny lists, network policy". Enterprise: full admin controls [54] | Hosted org policy pushed to clients | Autonomy level as an org setting |
| **OpenHands** | Open source: "single user or shared identity". Teams ($500/month, 10 users, $50 per extra seat, **self-hosted**): RBAC, SSO, budgeting [55] | The customer's servers | Not documented |

**What the agents show.**
- **The team bundle splits across two tiers.**
  - RBAC or custom roles, SCIM, audit and compliance export sit in the top tier at Claude, Devin and Factory [41][53][54].
  - SSO and spend caps often sit one tier lower: Claude Team, Devin Teams [41][53].
  - OpenHands puts RBAC in Teams, its middle tier [55].
  - Cursor fits the pattern from its docs, but its tiers could not be read (**Unverified**).
  - **Inference:** this is the category's paid line, priced per seat on top of a model subscription or hosting the vendor already sells.
- **No vendor found sells approval of a task or run by a role.**
  - What vendors sell is tool-level approval: allow, ask or deny; autonomy level; GitHub's per-operation managed permissions [43][47][54].
  - Approval of agent output goes through the forge: Copilot uses branch protection, rulesets and its Actions gate; the Claude action uses write access plus a manual PR step [44][49].
  - **Inference:** task-level approval is either unmet or already met by the forge. This evidence cannot tell which.
- **Enforcement sits in the agent client or the vendor's server, never in a separate viewer.**
  - Claude Code enforces managed settings in the CLI [43]. The console delivers and manages the policy; it does not enforce it.
  - The file channel holds because of its location, a path or key the developer cannot write; a user-writable one is "not an enforcement channel" [43]. **Inference:** that property, not "a policy file", is what transfers.
- **Identity comes from the vendor's own seats.** **Inference:** DevScene has no seat to hang a role on. The only identity it shares with its users is GitHub's.

---

## 3. Boards that launch coding agents: the closest analogue to Studio

- **What Vibe Kanban was.** A board that **dispatches** Claude Code, Codex and Gemini CLI tasks into isolated workspaces. Runs start from the board, so it is the launcher, not a passive viewer.
- **Its paid tier.** "Cloud" launched on 2026-02-03: organisations, members, shared projects, issues with assignees, PR-linked status. Individuals stayed free; "to collaborate with others" cost $30/user/month. The team features were open source and self-hostable, and no roles or permissions were named [57].
- **The shutdown.** On 2026-04-10 the post said: "Today we're shutting down bloop, the company behind Vibe Kanban." Remote organisations and issues were removed after 30 days and subscriptions refunded. The reason given: "we couldn't find a business model that we could get excited about", with "the vast majority" of users free. "The Vibe Kanban project will live on, open source and community maintained" [58].
- **Inference:**
  - This is not a case of placement S as the brief defines it for Studio, because a launcher sits where runs start.
  - What it shows: paid collaboration on a board that launches agents, priced per seat with no identity, audit or policy attached, did not carry a company past ten weeks across a mostly free base.
  - It says little about the tier itself, since the whole company closed.
- **No precedent was found either way** for team features held only in a pure viewer that runs never pass through. Searched for a board over coding agents that sells roles, permissions or approvals: none found.

---

## 4. Demand side: do teams pay for approvals, RBAC and audit around AI coding agents?

- **Revealed by pricing.** Every AI coding vendor above charges for RBAC, audit and org policy (§2). That shows vendors expect buyers to pay. It does not show how many do: no vendor publishes a tier mix or a conversion rate.
- **Revealed by revenue, outside AI agents:**
  - GitLab Ultimate, the "security, compliance, and governance" tier, is 56% of ARR [33].
  - HashiCorp earned 84% of FY2024 revenue from self-managed licence and support [5]. **Inference:** HashiCorp's self-managed enterprise editions, with governance among their features, earned more than its hosting. The filing does not split that revenue by product.
  - Docker's ARR passed $50M, "more than 4X", in the fiscal year ending 2022-01-31 [59]. The company-size licence was announced in that year (2021-08-31), with a grace period ending 2022-01-31. The post credits customer support in general and never mentions the licence. **Unverified** that the licence caused the growth.
  - Grafana credits its growth to Cloud expansion and AI products [28], with no split by edition.
- **The "SSO tax".**
  - sso.tax lists GitHub at $4 → $21 per user for SSO (425%) and Docker at $9 → $24 (167%) [60].
  - EnterpriseReady names SSO, audit logs, RBAC, change management, team management and reporting as "the common enterprise differentiating features" [61].
  - **Inference:** buyers accept that identity and audit cost extra. That makes them the most dependable paid line, but they need an identity system to attach to.
- **Analysts (Unverified: search excerpts, gartner.com returned 403).** Gartner (2026-05, 2026-11) names "Agent Governance" as an evaluation criterion and credits "AI coding harness infrastructure" with fewer defects. Deloitte's "one in five has a mature model for governing autonomous AI agents" is second-hand [62]. **Inference:** harness-level governance is a buying criterion; nothing shows it selling apart from the agent or platform. No procurement checklist naming run approvals was found.

---

## 5. Patterns that recur, and which earn

| # | Pattern | Seen in | Earns? |
|---|---|---|---|
| R1 | **Enforcement sits where every run passes**; a rule outside that path is advisory | Sentinel in the HCP or TFE pipeline; Docker in the client; Claude Code in the CLI | Neutral. It constrains where paid features can live, not whether they sell |
| R2 | **Basic roles free; custom roles, groups and audit paid** | Grafana, Coder, GitLab, n8n, Gitea, Dagster, Prefect | Yes, where the vendor also owns identity and sells per seat. GitLab Ultimate at 56% of ARR is the strongest figure |
| R3 | **Full RBAC free, earn on hosting** | Airflow and Astronomer, Argo CD and Akuity | Yes, but the revenue is hosting. DevScene has weighed hosting as costly (`docs/scene-integration-layer-research/07-hosting-reconsidered.md`) |
| R4 | **Primitives in core, policy sold on top (P)** | Backstage and Spotify; Temporal and Cloud; Claude Code managed settings and console; Codex `requirements.toml`; HCP/TFE over the Terraform CLI | Yes. The paid side is hosted (Portal, Temporal Cloud, HCP), seat-based (Claude), or **self-managed** (TFE) |
| R5 | **The forge owns roles and approvals (G)** | Atlantis; Copilot cloud agent; Claude Code GitHub Action | For the forge (Copilot Business and Enterprise, the agent control plane), not for the tool |
| R6 | **Licence key in the same self-hosted binary** | n8n, GitLab EE, Coder, Grafana Enterprise, Gitea Enterprise, OpenHands Teams | Yes at scale (GitLab, n8n). It needs adopted teams first |
| R7 | **Desktop client with paid admin controls** | Docker Desktop | Inference: plausibly, because the client is the runtime. The revenue effect of the licence is Unverified |
| R8 | **Paid collaboration on a board that launches agents** | Vibe Kanban | Not shown. The company closed ten weeks after the tier launched, citing its business model across a mostly free base |
| R9 | **Agent output is approved through the forge's PR review** | Copilot, Claude action, Atlantis | Nobody sells it separately |

**Inference, which earn:**
- Two things earned, both at scale DevScene does not have: identity-tied bundles sold per seat (R2, R6), and control planes that every run passes through, whether hosted (R3, HCP) or self-managed (TFE).
- The engine is never where the money is. It is where paid features are enforced, either unlocked by a key (R6) or driven by a control plane (R4).

---

## 6. The four placements against the precedents

| Placement | Nearest precedents | Enforcement | Revenue |
|---|---|---|---|
| **H** | Airflow, Argo CD (free RBAC in the engine); n8n, GitLab, Coder (keyed EE in the engine); Atlantis (engine reads GitHub) | Real, because runs pass through the engine. A config any committer can edit is weak, as HCP's merge note shows [4] | Free-H earns nothing directly. Keyed-H earns at scale, which needs a relicensed harness or an `ee/` module (fork 04's ground) |
| **S** | None found for a pure viewer. Vibe Kanban was a launcher, not a viewer | Advisory only, by R1: runs started from GitHub never pass through Studio | No case either way |
| **P** | Backstage/Spotify; Temporal/Cloud; Claude Code settings/console; Codex requirements; Terraform CLI/HCP or TFE | Enforcement in the engine, policy authored elsewhere. It holds only where the policy sits beyond the developer's write access (Claude's admin paths, TFE's admin-held control plane). Backstage and Temporal default to allow-all | Earns where the policy side is hosted, seat-based or a self-managed control plane (TFE). Not shown for a local desktop app supplying policy |
| **G** | Atlantis; Copilot cloud agent; Claude Code GitHub Action | Strong and free: GitHub enforces write access, reviews, rulesets and the Actions gate | Earns for GitHub, not for the tool |

**Inference, combined:**
- The market's working shape for a free engine is G for identity and approvals, with P on top. The engine reads GitHub's roles and reviews and enforces a policy held where the run's own committers cannot change it. A separate layer may manage that policy across repositories and add analytics and audit.
- For DevScene, "beyond the committer's reach" has these options (Inference):
  - policy read from the **default branch only**, never from the run's branch;
  - the policy path protected by **CODEOWNERS plus a ruleset**;
  - an **org-level config repository** that only admins write;
  - values in **Actions variables or secrets** that only admins set.

  A policy file on the run's branch is the HKCU case: convenient, not enforcement.

---

## 7. Where this fork disagrees with earlier documents

- **`docs/paid-team-layer-research.md` → `### F3`** says: "Inference: the open agent is free. Team governance is what people pay for." This holds only in part. Vendors gate governance to their upper tiers, but always bundled with identity, audit and seats, on top of a model subscription or hosting they already sell (§2). No precedent sells governance alone over someone else's agent. Read F3 as "governance is where vendors put the paywall", not "governance alone sells".
- **`docs/studio-manager-edition-research/README.md` → `## 3.`** says enforcement such as budgets and approval rules "must run inside DevScene's CLI and so stays free". The first half matches R1. The second does not follow: n8n, GitLab, Coder and Grafana enforce paid features inside the engine behind a key (R6), and TFE sells a self-managed enforcement layer. Whether harness enforcement is free is a licence choice.
- **`docs/paid-team-layer-research.md` → `## The paid team layer` → `### Where it runs`** says "the GitHub organisation is the user directory and the source of roles". The precedents agree (R5). They add that placing identity in GitHub also places the identity-tied paywall (SSO, SCIM, sign-in audit) with GitHub, which removes the most dependable paid line from DevScene (§4).

---

## What transfers

1. **Enforce in the harness, whoever authors the policy** (R1). Every precedent with real team enforcement enforces where runs pass: the runner, the pipeline or the client that runs the work. For DevScene that means the scripts and the Actions workflows. A rule held only in Studio would be advisory.
2. **Take identity, roles and approval of output from GitHub** (R5, R9). Atlantis, the Copilot cloud agent and the Claude action do this at no cost. It gives the Studio-less harness a coherent team story.
3. **Copy the property that makes Claude Code's managed settings enforce, not just its file format** (R4). The policy is enforced by the engine and lives where the people it constrains cannot write. For DevScene, that means one of the §6 options, never a file on the run's branch. The format stays free. Central management, cross-repository policy, analytics and audit can be sold later as a Studio edition, a keyed module or a service. TFE shows such a layer can be self-managed.
4. **State the default of every primitive.** Backstage and Temporal default to allow-all and warn about it. A harness "who may start" or "wait for approval" primitive should state its default, failure mode and policy source in `doctor` and the docs.
5. **Expect the identity bundle, not approvals, to be the paywall buyers recognise** (R2, §4). The category's norm is cross-repository analytics, audit export and central policy, priced per developer. Run-level approval is the least proven team feature: no vendor sells one, and the forge already approves output.

## Open questions

1. Do teams that use agents want a run approved before it starts, or is PR review after the run enough? Who can answer: interviews with teams running DevScene or similar harnesses.
2. Does any agent vendor publish its tier mix or conversion for governance features? Who can answer: a later search, or a direct question to OpenHands, whose self-hosted Teams plan is the closest shape.
3. What did Spotify charge for the RBAC plugin before bundling it into Portal, and why did it bundle it? Who can answer: Spotify sales or a Backstage adopter.
4. Do Vibe Kanban's community users self-host the team features, and do any ask for roles? Who can answer: a read-only `gh` search of its issues.
5. Which of the §6 options (default-branch read, CODEOWNERS plus ruleset, org config repository, admin-set variables) works on GitHub Free and Team plans? Who can answer: fork 02.

## Fork verdict

- **Where team features live.** Across about twenty-five tools, team features are enforced where runs pass: the engine, the runner, or a hosted or self-managed pipeline. They are managed, and charged for, in a control plane tied to identity and seats.
- **What makes enforcement hold.** Enforcement holds only where the policy sits beyond the reach of the people it constrains. Claude Code says so outright: a user-writable location is "not an enforcement channel".
- **Approvals.** Agents on GitHub hand approval of output to the forge. No vendor sells a run-approval flow.
- **What earns.** Identity-tied bundles and control planes, at scale. A control plane earns whether hosted or self-managed (HCP and TFE).
- **The one board case does not test S.** The paid collaboration board that launched agents (Vibe Kanban) did not carry its company. No case was found either way for team features in a pure viewer. The judgement that S is advisory rests on where runs pass, not on a market failure.
- **Against the maintainer's lean.** The evidence supports a narrower Studio #28: Studio may own roles, board layout and team views as UX and a possible paid surface. Permissions and approvals belong in the harness, read from a place only admins can change, with GitHub as the identity source. That shape keeps every licence and revenue route open.
- **Confidence:** high on where enforcement and paywalls sit; medium on what earns; low on whether DevScene's team features would sell.

## Sources

[1] https://www.hashicorp.com/en/pricing · [2] https://developer.hashicorp.com/terraform/cloud-docs/overview · [3] https://developer.hashicorp.com/terraform/cloud-docs/policy-enforcement/manage-policy-sets · [4] https://developer.hashicorp.com/terraform/cloud-docs/users-teams-organizations/permissions · [5] https://www.sec.gov/Archives/edgar/data/1720671/000162828024008867/hcp-q4fy24xex991.htm · [6] https://opentofu.org/docs/ · [7] https://www.runatlantis.io/docs/repo-and-project-permissions · [8] https://www.runatlantis.io/docs/command-requirements · [9] https://spacelift.io/pricing · [10] https://www.pulumi.com/pricing/ · [11] https://docs.temporal.io/self-hosted-guide/security · [12] https://temporal.io/pricing · [13] https://dagster.io/pricing · [14] https://www.prefect.io/cloud-vs-oss · [15] https://www.prefect.io/pricing · [16] https://airflow.apache.org/docs/apache-airflow-providers-fab/stable/auth-manager/access-control.html · [17] https://www.astronomer.io/pricing/ · [18] https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/ · [19] https://akuity.io/pricing · [20] https://backstage.io/docs/permissions/overview · [21] https://backstage.spotify.com/portal-vs-backstage · [22] https://roadie.io/pricing/ · [23] https://docs.n8n.io/hosting/community-edition-features/ · [24] https://n8n.io/pricing/ · [25] https://www.bloomberg.com/news/articles/2025-08-07/accel-leading-round-for-ai-startup-n8n-at-2-3-billion-valuation · [26] https://grafana.com/docs/grafana/latest/administration/roles-and-permissions/access-control/ · [27] https://grafana.com/press/2025/09/30/grafana-labs-surpasses-400m-arr-and-7000-customers-gains-new-investors-to-accelerate-global-expansion/ · [28] https://grafana.com/press/2026/08/26/grafana-labs-crosses-10000-customer-milestone-as-ai-adoption-accelerates-growth-across-the-platform/ · [29] https://about.gitlab.com/pricing/ · [30] https://docs.gitlab.com/user/project/merge_requests/approvals/rules/ · [31] https://docs.gitlab.com/ci/environments/deployment_approvals/ · [32] https://docs.gitlab.com/user/custom_roles/ · [33] https://s204.q4cdn.com/984476563/files/doc_financials/2026/q4/Q4-FY2026-Earnings-Prepared-Remarks.pdf · [34] https://forgejo.org/faq/ · [35] https://about.gitea.com/pricing/ · [36] https://coder.com/pricing · [37] https://coder.com/blog/90m-series-c-led-by-kkr-to-advance-secure-enterprise-ai-development · [38] https://docs.renovatebot.com/mend-hosted/overview/ · [39] https://www.docker.com/pricing/ · [40] https://docs.docker.com/enterprise/security/hardened-desktop/settings-management/ · [41] https://claude.com/pricing · [42] https://code.claude.com/docs/en/server-managed-settings · [43] https://code.claude.com/docs/en/admin-setup · [44] https://github.com/anthropics/claude-code-action/blob/main/docs/security.md · [45] https://docs.github.com/en/copilot/get-started/plans · [46] https://github.blog/changelog/2026-02-26-enterprise-ai-controls-agent-control-plane-now-generally-available/ · [47] https://github.blog/changelog/2026-09-09-enterprise-managed-permissions-for-github-copilot-agent-operations · [48] https://docs.github.com/en/copilot/concepts/enterprise/governance-controls · [49] https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations · [50] https://learn.chatgpt.com/docs/enterprise/admin-setup · [51] https://docs.grok.com/build/agents-window/enterprise · [52] https://www.engadget.com/2237655/spacex-officially-acquired-ai-coding-startup-cursor/ · [53] https://devin.ai/pricing · [54] https://factory.com/pricing · [55] https://openhands.dev/pricing · [56] https://www.usagepricing.com/blueprint/activity/sweep-ai-2026-10-16-reported-shutdown · [57] https://vibekanban.com/blog/introducing-vibe-kanban-cloud · [58] https://vibekanban.com/blog/shutdown · [59] https://www.docker.com/blog/celebrating-our-second-fiscal-year/ · [60] https://sso.tax/ · [61] https://www.enterpriseready.io/ · [62] https://roval.ai/research/blog/state-of-ai-agent-governance-survey-2026/

## Review response

- **Must Fix 1 (Vibe Kanban is a launcher):** applied. Verified against [57][58]. §3, R8, the §6 S row and the verdict now say no case was found either way for a pure viewer; S's advisory judgement rests on R1.
- **Must Fix 2 (managed settings enforce by location):** applied. Re-read [43]: the admin-only paths and the HKCU "not an enforcement channel" line are verbatim. §2, §6 (four DevScene options), What transfers #3 and the verdict carry it.
- **Should Fix 1 (Grafana):** applied. Re-fetched [28]: no "mainly", no $400M. Quoted exactly; $400M cited to [27]; inference softened.
- **Should Fix 2 (Docker timing):** applied. Re-fetched [59]: FY ending 2022-01-31, no licence mention. Date corrected, causation Unverified, R7 relabelled Inference.
- **Should Fix 3 (Pulumi):** applied. Now a pricing gate on one path; removed as R1 evidence.
- **Should Fix 4 ("top tier"):** applied. Split by tier; Cursor's part Unverified.
- **Should Fix 5 (the company closed):** applied. Re-fetched [58]: "shutting down bloop, the company". Community continuation stated; star count not re-checked, so omitted.
- **Should Fix 6 (TFE):** applied in the table, §1.2, R4, §6 P row and verdict; the 8-K product split labelled Inference.
- **Nice 1:** applied. **Nice 2:** applied (quote replaced by the page's path and plist/HKLM wording). **Nice 3:** applied in part: "Grok Build" named; the TUI `requirements.toml` was not on the page I read, so Codex's [50] is the second file case. **Nice 4:** applied, cited to [49] as the reviewer verified. **Nice 5:** Copilot managed permissions added, Unverified (search excerpt); GitLab Duo not verified, not added. **Nice 6:** applied: URLs to a source list, revenue folded into rows, low-value rows moved to a "skimmed" line, duplicated inferences cut.
