# Team features research — The harness on its own, without Studio

**Who reads this:** the maintainer deciding where roles, permissions, approvals, policy and budgets live, and whoever writes the synthesis `README.md`. **It owns:** what a team that runs DevScene with no Studio installed (the CLI, the watcher, `/devscene:*` commands and GitHub Actions) can and cannot do under placements H, S, P and G; which GitHub primitives already cover the ground, on which plans; what the harness's config and docs must say so that such a team gets no half-feature; and what Studio loses if the harness stays fully generic. **It does not own:** the feature-by-feature enforcement inventory and the contract between harness and Studio (fork 01), market precedents (fork 03), or licences and price (fork 04).

## How this was researched

- **Date.** Web pages retrieved 2026-12-04. Repository citations are from branch `chore_team_features_research` of this repository, and from `/Users/daniel/Work/devscenestudio` at commit `5dd40a4`.
- **Route.** Read this repository's run-control docs, workflow templates, `scripts/remote-run.sh`, `docs/watcher.md`, `ROADMAP.md` and the earlier research the brief names; read Studio issue #28 with `gh`; then read GitHub's own docs and pricing page for each primitive. No command beyond `grep`, `sed`, `git` and `gh issue view` was run.
- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented** (a source states it), **Inference** (my conclusion), **Unverified** (no source checked states it, or only a secondary one). Unmarked sentences that carry a citation are Documented.
- **Web sources (all retrieved 2026-12-04):**
  - [W1] https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments
  - [W2] https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets
  - [W3] https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository
  - [W4] https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
  - [W5] https://github.com/pricing
  - [W6] https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization
  - [W7] https://docs.github.com/en/account-and-profile/reference/permission-levels-for-a-personal-account-repository
  - [W8] https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-variables
  - [W9] https://docs.github.com/en/rest/actions/variables
  - [W10] https://docs.github.com/en/actions/reference/workflows-and-actions/variables
  - [W11] https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/reviewing-the-audit-log-for-your-organization
  - [W12] https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners
  - [W13] https://docs.github.com/en/rest/collaborators/collaborators
  - [W14] https://github.blog/changelog/2024-09-10-push-rules-are-now-generally-available-and-updates-to-custom-properties/ (a changelog, so a secondary source for plan availability until a docs page states it)
- **Carried, not re-fetched:** the `workflow_dispatch` write-access and `--ref` facts and the push-ruleset reasoning in `docs/team-accounts-research.md` → G7 and G8 (retrieved 2026-10-02).
- **Searched and not found:** a plan statement for CODEOWNERS on [W12] (the pricing page [W5] gives it); a plan statement for push rulesets on [W2]–[W4] ([W14] gives it); whether the organisation audit log covers environment approvals ([W11] names only a `workflows` category). Pages were read through a fetch tool that summarises, so quoted wording is as that tool returned it.

---

## 1. What a Studio-less team has today

A team reaches a run by two routes, and they behave differently.

**The local route has no actor model.** A run starts when a file lands in `<MAIN_REPO>/<state_dir>/autonomous_inbox/` and the watcher on that machine picks it up (`docs/watcher.md:11`). Its guards are a kill switch, a usage hold, a concurrency cap, a duplicate check, a branch-owner check and a host check (`docs/watcher.md:13`); none asks who dropped the file. The run spends the credential of whoever is signed in on that machine. **Inference:** locally, "who may start a run" is "who has a clone and a Claude login", and **no placement changes that**. Under every placement, local runs are bounded only by what reaches the shared repository: pushes, and the merge gates on the default branch.

**The GitHub route has one allow-list.** A label, a comment command, a review round, an answer and a close are each obeyed only from a person whose collaborator permission is `admin` or `write` and whom the repository variable `DEVSCENE_RUN_ACTORS` admits, or from a bot in `DEVSCENE_TRIGGER_ALLOWED_BOTS` (`docs/github-issue-trigger.md:161–174`; `docs/github-run-control.md:113`, `:411–418`; `scripts/remote-run.sh:4375` `run_actor_listed`, `:4435` `authorise_actor`). The **Run workflow** form, `gh workflow run` and re-runs are held to the same list by a step at the head of each `devscene-run.yml` job (`cli/templates/github/workflows/devscene-run.yml:515`; `docs/remote-execution.md:1005`). Triage is refused because labelling needs only triage (`docs/github-run-control.md:418`).

| Team feature | What exists today | Where it is enforced |
|---|---|---|
| Who may start / steer a run | `DEVSCENE_RUN_ACTORS` + `write` permission, one list for every verb | Harness scripts and workflow steps, GitHub route only |
| A run waits for an approval | Not as such. **Inference:** the issue trigger is one in all but name: a member the list does not admit opens an issue, and the run starts only when an admitted person applies the label, who thereby "vouches for the text" (`docs/github-issue-trigger.md:185`) | Harness trigger job |
| Approving the outcome | The run ends at a pull request; merging is a person's act | GitHub branch protection, rulesets, CODEOWNERS — on a private repository only on Team or above [W5] |
| Pause / resume / stop | Comment commands, closing the item, `remote-run.sh stop`, the repository-wide `DEVSCENE_REMOTE_STOP` (`docs/remote-execution.md:185`) | Harness, same list |
| Budgets | None per member or repository: roadmap item 21, *Budget governor*, is open, "an API-billed account has no cap" (`ROADMAP.md:118`). Only the mention reader passes `--max-budget-usd` (`scripts/remote-run.sh:7628`). The API route's limit is a Console workspace's (`docs/remote-execution.md:911`) | Anthropic Console, outside the harness |
| Who sees costs and outcomes | Per-branch `run_analytics/` committed after every session (`docs/watcher.md:261`); state labels (`docs/github-run-control.md:403–405`); `/devscene:branch-status` locally | Git and GitHub; anyone with read access |
| Shared policy across repositories | None; each repository has its own config and variables | — |
| Combined analytics | None: records are "per branch by design, carry no repository or team key" (`docs/studio-manager-edition-research/README.md:30`) | — |
| Audit | Every accepted command gets a reply naming the actor (`docs/github-run-control.md:121`); lifecycle comments; the Actions run list; git history | GitHub and git |
| Setup check | `doctor --check-github` names the effective list and warns on an unset list in an organisation, on `*` with a subscription token, and on writers beyond the list (`docs/cli.md:666`; `docs/remote-execution.md:915`) | Harness CLI |

**Who can change the list.** A repository variable in an organisation repository can be created by anyone with `write`, and in a personal repository by any collaborator [W8]; the REST endpoints need only "collaborator access" to "create, update, or read variables" [W9]. An organisation variable, which only owners create, is overridden by a same-named repository variable: "the variable at the lowest level takes precedence" [W10]. An **environment** variable is different: in an organisation repository it needs `admin` access, in a personal one the owner [W8], and it beats a repository variable for a job that references that environment [W10]. No harness doc I read says that the list as shipped, a repository variable, is writer-editable (searched `docs/*.md` for the variable with "write", "edit", "change").

**The route no list closes.** Any writer can push a branch with an edited workflow and dispatch it, which reads the credential secret directly (`docs/remote-execution.md:913`; `docs/team-accounts-research.md` → G7). `devscene-run.yml` runs the workflow file as the dispatched ref carries it, and its `wrong-ref` job requires that ref to be the run branch (`cli/templates/github/workflows/devscene-run.yml:488–499`), so an edited copy on a writer's branch can drop the actor step, an `environment:` line and any read of the default branch's config. Only a push ruleset restricting `.github/workflows/**` and the scripts they run closes it (`docs/remote-execution.md:913`). [W14] states that push rules "are available on GitHub Team plans for private repositories", with "limit changes to your Actions workflows in `.github/workflows/**/*`" as its example; public repositories get none ([W2], [W4]).

**Inference:** the strength of any list the harness reads, wherever it lives, is capped by that route. On a public repository, or a private one on Free, every list is as strong as `write`. On a private repository on Team or Enterprise with a push ruleset in place, a list that only admins can change (an environment variable, or a committed file behind the default branch's merge gate) becomes stronger than `write`; a repository variable still does not.

---

## 2. GitHub-native primitives and their plans

Prices [W5]: Free $0, Team $4 per user a month, Enterprise $21 per user a month. "Org" marks a primitive that needs an organisation; a personal-account repository has only an owner and collaborators, and "collaborators can't have read-only access" [W7].

| Primitive | What it gives a team | Free, private | Pro (personal) or Team, private | Enterprise | Source |
|---|---|---|---|---|---|
| Repository roles (read, triage, write, maintain, admin) | Triage applies labels and closes issues and pull requests; write and above "create, edit, run, re-run, and cancel GitHub Actions workflows" | Org only | Org only for roles; Pro has owner + collaborators | Plus custom roles | [W6], [W7] |
| Teams | Grouping people for roles and reviews | Org only | Team: yes | Yes | [W6] |
| Branch protection / rulesets | Merge gates, required reviews | "Public repositories" only | Yes | Yes; org-level rulesets Enterprise only | [W5], [W2] |
| Push rulesets ("Restrict file paths") | Stop writers pushing workflow edits | No | Team: yes (secondary source) | Yes, plus internal repositories | [W14]; none on public repositories [W2] |
| CODEOWNERS enforcement | A named owner must approve a path | "Public repositories" only | Yes | Yes | [W5]; owners need write [W12] |
| Path-based team reviewers | "up to 15 different teams" per rule | No | Team: yes; "not available on user-owned repositories" | Yes | [W4] |
| Environment **required reviewers** | A job waits for one of up to six people or teams; self-review can be prevented; admins bypass by default | No | **No**: "only available for public repositories" on Free, Pro and Team | Yes | [W1], [W5] |
| Environment variables and secrets, deployment branches | Admin-held values; secrets only for a named ref | No | Yes | Yes | [W1], [W8] |
| Custom deployment protection rules, wait timers | A third-party app or a fixed delay gates a job | No | No | Yes | [W1] |
| Organisation variables and secrets | One value for many repositories, overridable per repository | "not accessible by private repositories for GitHub Free" | Team: yes | Yes | [W8], [W10] |
| Draft pull requests | The harness's draft-until-done pull request | "Public repositories" only | Yes | Yes | [W5]; the harness retries ready (`docs/github-run-control.md:487`) |
| Organisation audit log | 180 days; JSON or CSV export; owners only; API on Enterprise Cloud | Org only | Team: yes | Yes, with API | [W11], [W5] |

**On a public repository** the rows above are available on Free where the plan is the limit (environment reviewers, rulesets, CODEOWNERS, drafts) [W1], [W5], but teams, path-based team reviewers and the audit log still need an organisation, and push rulesets do not exist. **Inference:** for pre-run approval with named reviewers, the standalone story is strong on public repositories and on Enterprise, and has a gap on private repositories on Free, Pro and Team. How many adopters sit in that gap is not known (Open question 1).

---

## 3. Each placement, for teams of 2, 10 and 50

**Scope of this section.** "Enforcement" below means the GitHub route only: labels, comments, reviews, `workflow_dispatch` and re-runs. Local runs stay as §1 describes under every placement, unless a primitive is also read by the watcher (for example a per-repository cost cap, which the watcher could apply to its own launches; it cannot stop a member who bypasses it with a hand-launched session). Assumptions (Inference): 2 people is a personal-account repository with one collaborator, on Free or Pro; 10 is one organisation on Team with a few private repositories; 50 is an organisation with tens of private repositories, on Team or Enterprise. Credentials follow `docs/remote-execution.md:906–911`.

### H — the harness owns roles, permissions, approvals and policy

Roles and rules sit in `devscene.config.json` or a policy file; scripts and workflows enforce them; Studio displays and edits.

| Size | Can (GitHub route) | Cannot | Must hand-configure |
|---|---|---|---|
| 2 | Today's behaviour; roles add nothing | — | Nothing new |
| 10 | Name `lead` and `developer`; a developer's run waits for a lead's signal; per-role verbs | Stop a writer's edited-workflow route without a push ruleset (§1). Reading the file from the default branch, as `doctor --job-surfaces` does for `devscene.config.json` (`docs/remote-execution.md:1009`), helps only when that route is closed | The policy file; branch protection and CODEOWNERS on it (Team for private [W5]); a push ruleset; a roster parallel to GitHub teams |
| 50 | The same, per repository | One policy across repositories without a new mechanism (the central config repository in `docs/paid-team-layer-research.md:209`) | A roster per repository, kept in step with GitHub teams |

**Inference.** H's gain over today is a list behind the merge gate, and that gain is real only where a push ruleset closes the edited-workflow route: private repositories on Team or Enterprise. Its cost is a second user directory beside GitHub's.

### S — Studio owns them; the harness knows nothing

| Size | Can | Cannot | Must hand-configure |
|---|---|---|---|
| 2, 10, 50 | Today's allow-list, the label-as-approval pattern, GitHub's merge gates | Any role, approval or budget beyond today's: none exists without Studio | GitHub roles and the list, per repository, as today |

**Is S worse than today?** It removes nothing (Inference). But Studio acts on remote runs by posting `@dev-scene` comments through `gh` or calling harness verbs (Studio `research/product-startup-research/05-harness-integration.md:133–147`), so every Studio action passes the harness's own actor check as the Studio user, and a member who skips Studio passes the same check. **Inference:** under S every Studio role or approval is advisory on the GitHub route (fork 01 weighs this in detail). An approval several people must see also needs a shared store; Studio has no backend (the brief), and the only serverless shared store is GitHub. Once Studio writes an approval there, only the harness's trigger and job are positioned to read it before a run starts. **Inference:** S cannot keep its approvals binding without the harness reading them; in practice it slides into P.

### P — the harness owns neutral primitives; Studio owns roles and the UX

The harness gains a few verbs and signals with no notion of roles or columns: per-verb actor lists (at least `start` and `approve`), "a run waits for an approval signal", a cost cap per run or per repository, and records carrying a repository key. Studio maps roles onto them.

| Size | Can (GitHub route) | Cannot | Must hand-configure |
|---|---|---|---|
| 2 | Today's behaviour; one optional extra list | — | Nothing new |
| 10 | Separate `start` and `approve` lists; a run started by someone not on `approve` waits for a signal (a label, a comment command, or an environment's reviewers where the plan allows); a cost cap per run | Name roles: lists are flat logins | Two or three lists instead of one |
| 50 | The same; records roll up by repository | One policy source across repositories, unless a list may be read from a central place | Lists per repository |

**Inference.** Under P a team that starts runs on GitHub gets the enforcement of every team feature and loses only the vocabulary and the views. The lists inherit §1's cap on strength. Where they live is the same choice as under G: a repository variable (as strong as `write`), an environment variable or a committed file (stronger only behind a push ruleset).

### G — GitHub owns roles and permissions; the harness reads GitHub signals

The harness reads GitHub facts instead of, or beside, its list: the collaborator's role, team membership, an environment's admin-held variables and required reviewers on the gated jobs.

| Size | Can | Cannot | Must hand-configure |
|---|---|---|---|
| 2, Free | Owner vs collaborator only [W7] | Separate two people's rights beyond that | Nothing |
| 2, Pro | An environment holding an owner-only `DEVSCENE_RUN_ACTORS` and the credential as an environment secret [W1], [W8] | Pre-run reviewers on a private repository [W1]; push rulesets ([W14] names Team) | The environment |
| 10, Team, private | `role_name` tells maintain from write ([W13]: `permission` maps "the maintain role … to write and the triage role … to read", while `role_name` "provides the name of the assigned role, including custom roles"); team membership; an admin-held list in an environment; rulesets, CODEOWNERS and a push ruleset | Pre-run approval by named reviewers [W1], [W5]; finer label rights than triage [W6] | Teams and roles; the environment; the push ruleset |
| 10, public | Environment required reviewers on the run job, self-review preventable [W1] | Admin bypass unless switched off [W1]; push rulesets [W2] | The environment |
| 50, Enterprise | Required reviewers on private repositories, custom roles, organisation rulesets, audit log API [W1], [W2], [W6], [W11] | Budgets and run cost: GitHub has no notion of them | Environments per repository |

**Two limits on environments (Inference).** Every job that reads the list, `trigger` and `control` as well as `devscene-run.yml`'s gated jobs, would need the `environment:` line, since environment variables reach only jobs that reference the environment [W8], [W10]. And a deployment-branch rule cannot pin the credential to the default branch, because the run job's ref is the run branch (`devscene-run.yml:488–499`). A waiting job costs no runner time: "All deployment protection rules must pass before a job referencing the environment is sent to a runner" (`docs/team-accounts-research.md:447`).

**Inference.** G is the strongest placement on public repositories and on Enterprise; on private Team repositories it gives an admin-held list and merge gates but no named pre-run reviewer. It cannot express budgets. The harness already went this way when it adopted `write` as the floor and refused triage (`docs/github-issue-trigger.md:161–163`).

### Summary: a team that starts runs on GitHub, without Studio

| | 2 people | 10, private, Team | 50, many repos | Budgets | Strength of the list |
|---|---|---|---|---|---|
| **H** | Same as today | Full, with a roster file | Roster per repo, drifts from GitHub | Yes, in harness | Above `write` only behind a push ruleset (private, Team+) |
| **S** | Same as today | Today's allow-list | Today's allow-list | No | Studio rules advisory |
| **P** | Same as today | Full, flat lists, no role names | Lists per repo; records roll up | Yes, in harness | As H if the list is admin-held; `write` if a repository variable |
| **G** | Same as today; Pro adds an admin-held list | Admin-held list, merge gates; **no named pre-run reviewer** | Good on Enterprise | No | As H on private Team+; public: `write` |
| **Local runs, every placement** | Bounded only by pushes and merge gates | same | same | Only if the watcher reads a cap | n/a |

---

## 4. What the harness's docs and config must say

**Inference**, whatever placement is chosen:

1. **State the list's real strength:** writer-editable as a repository variable [W8], [W9], overridable per repository [W10], and capped by the edited-workflow route unless a push ruleset exists (§1). Today the docs call it "what keeps a credential to the people it may serve" (`docs/remote-execution.md:908`) without that caveat.
2. **Document the approval that already works:** an admitted person's label on a teammate's issue.
3. **One table of GitHub prerequisites by plan** (§2); `doctor --check-github` already reads collaborators and variables (`docs/cli.md:666`) and could report the plan-dependent gaps it can see.
4. **Every primitive defaults to today's behaviour** when unset, as an unset `DEVSCENE_RUN_ACTORS` means "owner alone" now.
5. **A rule that exists only in Studio is labelled advisory in Studio**, and the harness docs never present it as a control.
6. **Budgets say where they bind**: until roadmap item 21 ships, API-billed teams use the Console workspace limit (`docs/remote-execution.md:911`); local runs have no per-member cap under any placement.

---

## 5. What Studio loses if the harness stays fully generic

**Inference.** Studio cannot enforce a role, approval or budget for GitHub-started runs (§3, S); it must use GitHub as its shared store, which the harness must then read anyway; it cannot show cost per repository without a repository key in the records (`docs/studio-manager-edition-research/README.md:30`); and it already asks the harness for a run's source Issue number to place cards (Studio issue #28, Scope item 3), the same kind of neutral field P supplies. It loses nothing on layout: `columnOf` already lives in Studio (`/Users/daniel/Work/devscenestudio/src/shared/domain/run.ts:31`). So "fully generic" costs Studio enforcement and data, not presentation.

---

## 6. Where this disagrees with earlier research

- **`docs/paid-team-layer-research.md:204–212`** bundles per-member rules, approvals, budgets, shared policy and audit export into one layer. This fork splits it by placement: enforcement must sit in the harness (or GitHub) to bind GitHub-started runs; role names, cross-repository views and export can sit anywhere. **The placement is neutral on price and licence:** primitives in the harness could be free, in a separately licensed module, or under a relicensed harness. `docs/studio-manager-edition-research/README.md:59` ties them to the free core "(DevScene stays free)"; the brief makes that decision a lever, so this fork leaves price to fork 04 and the synthesis.
- **Studio issue #28's wording** holds for roles, the role-to-permission mapping, approval UX and board layout, not for the enforcement of permissions and approvals, which under S is advisory on the GitHub route.
- **The run-actor list's strength.** Earlier docs treat the list as the control on the credential (`docs/remote-execution.md:908`). As a repository variable it is writer-editable; as an environment variable it would be admin-held; in every form it is capped by the edited-workflow route the docs already concede (`:913`).

---

## Proposed decision

1. **P for enforcement, G wherever GitHub has the primitive, S for vocabulary and views.** The harness owns role-free primitives: per-verb actor lists (`start`, `approve`), a run that waits for an approval signal read from GitHub, a cost cap per run and per repository (roadmap item 21), and a repository key on its records. Studio owns role names, the role-to-list mapping, approval UX, board layout and team views, and writes only documented keys and GitHub signals. *Reason:* the GitHub route has no other enforcement point, and GitHub cannot express budgets (§1, §3). *Citations:* `docs/github-issue-trigger.md:161–174`; `ROADMAP.md:118`; [W1], [W5].
2. **Reuse GitHub before adding config:** merge gates, CODEOWNERS, rulesets, `role_name` [W13], and environment reviewers where the plan allows [W1].
3. **Let the list be admin-held.** Accept `DEVSCENE_RUN_ACTORS` (and any new list) as an environment variable, which only admins or the owner can set [W8] and which beats a repository variable [W10], with a committed default-branch list as the alternative for teams that prefer review over admin rights. Weighed: the environment variable needs no new config file and works on Pro and Team private repositories, but every list-reading job must reference the environment; the committed list is reviewable and portable, but needs branch protection and adds a config key. Both are stronger than `write` only where a push ruleset blocks workflow edits (private, Team or Enterprise [W14]); docs must say so.
4. **Local runs are out of scope for team enforcement** under every placement; the only primitive worth applying locally is the per-repository cost cap read by the watcher, documented as a guard for honest users, not a control.
5. **Every primitive defaults to today's behaviour,** and the docs gain §4's six statements.
6. **For Studio #28:** replace "every team feature (roles, permissions, approval flows) are owned by Studio, not by the DevScene harness" with: *"Board columns, card placement, role names, the mapping of roles to permissions, approval screens and team views are owned by Studio. The harness owns its statuses and their meaning, and small role-free enforcement primitives (who may start or approve a run, an approval wait, cost caps), configured by keys and GitHub signals that work without Studio."* "The harness stays a generic developer tool" stays true: the primitives name no role.

This placement is neutral on price and licence (Inference): enforcement code can be free, separately licensed or relicensed without moving, and paid value can also sit in Studio's views. Fork 04 owns that side.

## Open questions

1. Which GitHub plan and repository visibility do likely adopters' company repositories have? It decides whether G's named pre-run reviewer is usable. — *A test with teams, or GitHub's own statistics if published.*
2. Does a push ruleset restricting `.github/workflows/**` and `<scriptsDir>/**` on a Team private repository stop a writer's edited-workflow dispatch end to end? [W14] states availability; the closure is the research's inference (G8). — *A test on a Team organisation.*
3. Confirm on a real repository that `role_name` reads `maintain` for a maintainer [W13]. — *A test, `gh api repos/{o}/{r}/collaborators/{login}/permission`.*
4. How long may an environment approval wait before GitHub expires the job? Runner time is not spent while waiting (`docs/team-accounts-research.md:447`). — *GitHub docs or a test.*
5. Should the harness keep the repository-variable form of the list at all once an admin-held form exists? — *Maintainer.*
6. Is approval before a run, after the plan, or only at merge what teams want? — *A test with teams; fork 03 may have precedents.*
7. Does the organisation audit log record environment approvals and workflow dispatches with the actor? Look in GitHub's "Audit log events for your organization" reference for the `environment` and `workflows` categories. — *A lookup.*

## Fork verdict

Without Studio, the harness already carries more team features than its docs claim: one allow-list for every verb on the GitHub route, a working pre-run approval in the issue-label pattern, an audit trail in comments, labels and git, and per-branch cost records. Local runs have no actor model, and no placement gives them one; a team bounds them only by its merge gates. On the GitHub route, S adds nothing and makes every Studio rule advisory, so it cannot honestly be called "owning permissions". H is strong but duplicates GitHub's user directory. G is strongest on public repositories and Enterprise, gives private Team repositories an admin-held list but no named pre-run reviewer, and never expresses budgets. P is the one placement where a team that starts runs on GitHub gets enforcement of every feature while Studio keeps vocabulary, layout and views. Every list, in any placement, is capped by the edited-workflow route: it rises above `write` only on private Team or Enterprise repositories with a push ruleset, which the docs should say plainly. Confidence: high on the repository facts and GitHub's plan tables; medium on the per-size reading, which is inference with no team asked; low on which approval point teams would want.

## Review response

- **MF1** Applied. §1 adds "The route no list closes" (`devscene-run.yml:488–499`, `remote-execution.md:913`), resolves the push-ruleset plan from [W14] (marked secondary), and every "stronger than `write`" claim (§3 H, P, G, summary column, Proposed decision 3, verdict) is now conditional on a push ruleset on a private Team or Enterprise repository.
- **MF2** Applied. Environment variables added to §1, §2, §3 G (with the two limits: every list-reading job needs `environment:`, and a branch rule cannot pin the run ref) and §3 P; §6 corrected; Proposed decision 3 weighs environment variable against committed list.
- **MF3** Applied. §3 opens with its GitHub-route scope; the summary is retitled and gains a local-runs row; Proposed decision 4 says local runs are out of scope except a watcher-read cost cap; the verdict is restated.
- **SF1** Applied. `role_name` is Documented from [W13] and Open question 3 narrowed to a confirmation; push rulesets resolved per MF1.
- **SF2** Applied. The claims about where companies sit are removed; §2 points to Open question 1.
- **SF3** Applied. §6 and the closing paragraph of Proposed decision say the placement is neutral on price and licence and leave it to fork 04 and the synthesis.
- **SF4** Applied. §3 G cites `team-accounts-research.md:447`; Open question 4 narrowed to the maximum wait.
- **SF5** Applied. A Pro row added to §3 G and a Pro column note in §2.
- **SF6** Applied. §2 marks org-only rows and the audit log as owners-only, and the public-repository paragraph names what still needs an organisation.
- **NH1** Applied. §4 and §5 condensed; the file is near 4,000 words.
- **NH2** Applied. "up to 15 different teams" per rule.
- **NH3** Applied in part. Open question 7 names the reference page and categories; event names not confirmed, so not given.
- **NH4** Applied. The §1 "Approving the outcome" row names the Team plan limit.
