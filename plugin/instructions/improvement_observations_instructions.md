# Improvement observations — recording harness/workflow problems a run encountered (Phase D, best-effort)

## Resolved values

The tokens below resolve from the adopting repository's `devscene.config.json`, except `<MAIN_REPO>` and `<repo_root>`, which are derived at runtime.

| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory the wrapper scripts live in. Invoke `commit-on-branch.sh` under `<MAIN_REPO>`, never repo-relative. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<repo_root>` | derived at runtime | The run-copy root, from your flow's `<repo_root>` binding; `$REPO_ROOT` holds the same value. In the commit command, spell it as a literal absolute path, never through a substitution or a variable. |
| `<default_branch>` | config value | `defaultBranch`. Its remote-tracking ref `origin/<default_branch>` is the base of the commit range `## Dispositioned units — an entry per unit closed without a fix` derives its entries from. Where git reports `origin/<default_branch>` unknown — a repository with no `origin` remote — re-issue that command once with `<default_branch>` in its place and say which base you used. |
| `<parity_vocabulary>` / `<reference_impl>` | config value | `parity.referenceName` / `parity.referenceImplPath` — the name of the reference implementation this project is kept in parity with, and the path to it. Read **only** when `phases.parity` is `true`. |

---

At the end of the run, record the harness, workflow and architecture problems you **met during this run** in the branch's intake file.

Your fork's Override names where this step runs in Phase D and which ledger entry it owns, or the terminal entry it must precede. It also names the unit, the review roots, and the `## Setup` that binds the cap `MAX_TOTAL_DISPATCHES`.

**Placeholder resolution.** `<branch>` resolves from your flow's own entry core `## Setup`, and `$REPO_ROOT` from that flow's `<repo_root>` binding, never from the file that cites this one. If either is unresolved, read that `## Setup` first. `<fix_round>` is not the user-review-fix flow's `<round>`, which numbers its QA-review folder.

## Where it runs & the non-blocking rule

- Run this step at **Phase D**, after the branch statistics and before the D.2 Done summary, at the point your fork's Override names.
- **One write per run**, at that single point. This binds the engine session; when the run driver writes is `## The script-driven path — what the run driver writes`.
- **Retained during the run, written at the end.** Note each problem in this session when it happens, with its evidence as it stands then: the exact command and its failure, the dispatch that was redone, the phase that skipped, the file. Write nothing yet. Never rebuild evidence from memory at Phase D. The trip-wire entries need no notes: they are worked out at Phase D from files on disk.
- **Skip the whole step when this session observed nothing and the branch has no tracked intake file**: no file, no commit of one and no Done-summary bullet. Where the step owns a ledger entry, still flip it, as `## Commit mechanics` → **Where the step owns a ledger entry.** states.
- **When the branch's intake file is already tracked, enter the step** and append only what this session observed, which may be nothing. What the call then does is `## Commit mechanics`.
- **Best-effort — never a gate.** Log any failure and go on to the D.2 Done summary, after the revert, re-stage and report duties `## Commit mechanics` names.

## The script-driven path — what the run driver writes

On a task run the run driver started, the driver creates the intake file, adds to it while it drives, and commits it when each drive ends. Its sections are headed `# Run driver — <UTC ISO-8601 time>`; the closing label `# Task run (Phase D)` comes after the last of them.

In the task flow's engine session, the ledger entry `Do` decides what you do:

- **`Do` resolved** — skip this whole step: retain, write, commit and flip nothing for it.
- **`Do` open** — run the step as this file states. On a run the driver started, append your entries under the closing label, add no label of your own, and leave the driver's sections untouched, except for the machine-path rewrite. Add no entry for an occurrence a driver section already reports.

In the user-review-fix flow's session, ignore `Do` and run the step as this file states.

## What the orchestrator may log — rules

1. **Observe, never act.** Never fix the harness, edit an agent definition or change a permission during the run. Log the problem and go on.
2. **Encountered, not imagined.** Log only what happened *in this run*, each with concrete evidence: the exact command and its failure, the dispatch that was redone, the phase that skipped, the file. No speculation and no opinion on architecture.
3. **At most 5 freely observed problems per run.** Trip-wire entries, worked out at Phase D, do not count.
4. **Never a gate.** Log any failure of this step and go on to the D.2 Done summary, after the revert, re-stage and report duties `## Commit mechanics` names.
5. **Do not dedupe against the ledger.** Do not search the triage ledger `<state_dir>/improvement_suggestions.md` for duplicates.
6. **Use the returns you already receive.** Take observations from every sub-agent's return object, `` `docs-writer.notes` `` and `` `docs-reviewer.summary` `` included. Never ask a sub-agent to write this file.
7. **Measured, never invented.** An optimization observation is a **count or a comparison over this run's own dispatches**, backed by files on disk. Otherwise do not log it.
8. **Never propose a structural change**, such as splitting an agent, reordering phases, dropping a reviewer or rewriting a prompt. Say what happened. Add at most one line of hypothesis, labelled as one.

**A gate run stopped, re-launched or lost is always noted.** When this session sees one of the three events the Run gates phase's Done-summary bullet names (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### D.2 Done summary`) — **stopped**, **re-launched** or **lost** — note it when it happens, with rule 2's evidence: the command, the round, and the notification text or refusal line verbatim. A resumed session's first run form for a label is never a re-launch. At Phase D, write one `## <one-line problem statement>` entry per event, `category: silent-failure`, whose `cost this run:` names the round and whether its verdict was eventually read. These entries do not count towards rule 3's cap of 5.

## Optimization observations — trip-wires, not reflection

At Phase D, check the conditions below. Log each one that fires, and nothing else in this class.

| Trip-wire | Fires when | Report |
|---|---|---|
| **Convergence churn** | one unit (plan, task, review item) needed **≥3** review rounds | the unit, the round count, and — per round — whether findings were **net-new** or **re-raised** from the prior round |
| **Repeated defect class** | the same finding category hit **≥3** units in this run | the category, the units, the citing reviewer |
| **Reviewer overlap** | two reviewers raised substantially the same finding on the same unit | the reviewers, the unit, the duplicated finding |
| **Zero-yield phase** | a phase or reviewer ran on every unit and produced **no** change all run | which one, and the unit count it passed |
| **Rework after resume** | work was regenerated because it wasn't committed before a pause | which unit, and roughly what was redone |
| **Cap pressure** | dispatches reached **≥70%** of `MAX_TOTAL_DISPATCHES` | the count and the cap |
| **Index-only commit** | a unit's commit staged nothing but the readiness index and the unit's own detail file — no work file — which its message records on a body line as `mark <unit token> done — <staged set>` | one entry listing each such commit: its unit token, its short SHA, and the staged-set description that line gives |

How to evaluate them:

- **(a) Cap pressure.** Take the count from `<state_dir>/.dispatch_counter` and the cap from `MAX_TOTAL_DISPATCHES` in your flow's core `## Setup`, and compare the count with 0.70 times the cap. The counter starts again at every entry into the session: report *"N dispatches this session (post-resume), cap M"*, never the run's total. Where the ledger shows that the run resumed, say so in `evidence:`.
- **(b) Units and review folders** are the ones your fork's Override I names. Never use another flow's.
- **(c) A phase or reviewer that never ran is not an observation**, whatever switched it off: a fork, a `phases.*` flag or the execution environment. Log nothing about it.
- **(d) Index-only commit.** Take these commits from the one `git log` output of `## Dispositioned units — an entry per unit closed without a fix`, and run no second command. Match a **line** of the message framed `mark ` … ` done — `; the unit token is the text between the two. Apply that section's case rule to the leading word, and its limit to this run's own units.

**Counting rounds.** Count failed reviews, not saved files:

- List each review folder the Override names and read off the rounds that exist. Never assume that the numbers run without gaps.
- Rounds come in three shapes:
  - a `review_<i>.md` series in one folder;
  - an index file whose round is a suffix of its name (`…_review.md`, `…_review_2.md`, …), its per-finding folder carrying the same suffix;
  - a **round-suffixed folder** (`<branch>_x_review/`, `_2/`, `_3/`), whose series is the sibling folders that hold a merged index, named the same in each.
- A round folder of per-test files with no merged index is a round that passed. Do not count it.
- An `item_<N>/` or `item_<K>/` folder of a unit with several layers holds every layer's files in one series. Split it by the layer each file's title names (`# <layer> review — …`), and treat each part as its own list.
- Of the files a per-unit layer review, a meta-review or a plan gate outside a round saved, count only one with a `## Must Fix` heading (`${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## A file with no finding`).
- Do not count a suffixed index whose readiness list has no entry, `[ ]` or `[x]`.
- Count plan rounds by the fork's rule: distinct round numbers, a failed one read from its `verdict:` line.
- A unit's number of rounds is the total over every folder the Override gives it: one per counted round folder, and every counted file of an item folder split by layer.

**Comparing rounds**, for the **net-new** or **re-raised** split:

- Sort each list's counted files by round and compare each with the one before it in the same list, whatever its number. For a **round-suffixed folder**, that is the merged index of the counted sibling folder before it.
- Never compare with another reviewer's folder, or with another layer's part of an item folder.
- A finding heading in both is *re-raised*; one only in the later is *net-new*. Never guess the split.
- Report the split per round, as counts.

Reading a file's title, its finding headings or its `## Must Fix` heading falls under `## Reading review findings — the narrow Phase-D exception`.

These entries do not count towards the cap of 5. Write at most one per trip-wire.

## Dispositioned units — an entry per unit closed without a fix

A **dispositioned** unit is one the loop closed on a `prohibited` return (`${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### The dispositioned outcome`).

- **(a) Which units.** Write one entry for every unit **this run** dispositioned, also when another layer of it landed code. These entries do not count towards rule 3's cap of 5.
- **(b) How to find them.** Read committed history, never memory. Resolve `<default_branch>` to its config value **before** issuing this one command:

  ```zsh
  git log --format='%h %s%n%b' --name-only origin/<default_branch>..HEAD
  ```

  - Take each commit whose message carries `record disposition of ` on **any line**, subject or body.
  - **The match's one case rule.** The leading word `record` matches in any case; everything after it matches **exactly**.
  - Write one entry per commit, keyed by its **short SHA**, also when several lines of the message match; parse the first of them.
  - On that line, the **unit token** runs from the substring to the first ` — `, and the **cause** is the rest of the line.
  - The **detail file** is the changed path under the detail-file roots your fork's Override names, never the readiness index or a code file. Where there is none, write the entry without it.
  - **Keep only tokens of this run's own readiness index**, which the Override names. Drop every other match.
  - Open no findings file for this, the detail file included.
- **(c) What the entry holds.**
  - `category:` comes from the cause:
    - a refusal the run could not lift, such as a command it could not run or a write the tool layer refused, is `tooling-gap`;
    - a condition the unit's own text set and the run could not reach is `agent-contract`;
    - an unclear line is `agent-contract`, said so in `evidence:`, unless it names a refused command, a refused write or a permission surface (`write refused`, `settings guard`), which is `tooling-gap`.
  - `evidence:` gives the short SHA, the unit token, the cause and the detail-file path. Word the cause as *the cause recorded on the commit*, never as *the unit's cause*: a unit with two layers can have a second one in its detail file.
  - `cost this run:` says that the unit was closed without a fix.
- **(d) Resume.** Do not append an entry the file already carries.

## Reading review findings — the narrow Phase-D exception

For the trip-wires above, you may read findings files within four limits:

1. **Only at this single Phase-D write point.**
2. **Only for a unit or category that has already reached its threshold**, or for **Reviewer overlap**, which has none.
   - The thresholds are **≥3** review rounds for a unit and **≥3** units for a finding category. Take these counts from the artifact paths (rounds), the readiness indices (finding titles, which carry the category) and the returns you already hold.
   - Make the `## Must Fix` heading test only on a unit with **≥3** saved rounds by path.
   - For **Reviewer overlap**, compare the finding titles of two reviewers that both reported on the unit. Take the titles from an index or a return that carries them, otherwise from the headings of those two reviewers' own findings files.
   - Where these sources do not settle a category or an overlap, log nothing for it.
3. **Only headings and titles, never a finding's body.**
4. **Only to make a count.** Never use what you read to make or revise a verdict, a fix or a dispatch.

Everywhere else, your core's rule against reading findings files stands.

## Where it is written

The intake file is `<state_dir>/improvement_observations/<branch>.md` — **one per branch, never shared.**

**Write mechanics — absolute write, repo-relative commit.** Create or append with the file tool at the absolute path `$REPO_ROOT/<state_dir>/improvement_observations/<branch>.md`: a bare `<state_dir>/…` path resolves against the main checkout and puts the file on that checkout's branch. The commit wrapper stages the repo-relative path itself.

**A later round or a resumed session appends to the same file. Never overwrite it.**

- **The user-review-fix flow labels every write**, the one that creates the file included: `# User-review fix round <fix_round> — <what this round fixed>`, with its `##` entries below. `<fix_round>` is the suffix on the fix-plan index the flow was invoked with (`<branch>_fix_plan.md` = 1, `<branch>_fix_plan_2.md` = 2, …), never a count of writes to this file.
- **The task flow adds no label of its own.**
- **Leave every earlier block as it is**, the driver's `# Run driver — <UTC ISO-8601 time>` sections and its `# Task run (Phase D)` label included. Two edits are allowed: the rewrite `## Commit mechanics` → **Machine-path check — before every wrapper call.** asks for, and the new trip-wire figure below.
- **A resumed session appends only what it observed itself, under the same round's block**, with no second label. It appends nothing when it observed nothing.
- **Do not add a trip-wire block the file already carries.** Read the existing blocks first. Where the count has changed, note the new figure inside the existing block.

## The entry format

Each observation is one block in this shape:

```markdown
## <one-line problem statement>
- **category:** tooling-gap | silent-failure | flow-efficiency | optimization | agent-contract | shared-state | convention
- **evidence:** what actually happened — the command / dispatch / file, or the count and the artifacts backing it — every path repo-relative (below)
- **cost this run:** e.g. "QA phase skipped silently", "task 4 re-implemented after resume", "~20 min stall"
- **hypothesis:** (optional, one line, explicitly a guess — never a structural proposal)
```

Keep `evidence` and `hypothesis` **strictly separate**: `evidence` holds only what the files on disk show, and `hypothesis` only a guess, labelled as one.

**Every path in an entry is repo-relative.** This binds every field and every heading:

- **A path in this run's own checkout** is written from that checkout's root (`<state_dir>/improvement_observations/<branch>.md`, `.git`).
- **A path in another checkout of the repository**, the main checkout or a sibling run copy, is written from that checkout's root, followed by a label: `(main checkout)` or `(worktree of <other branch>)`.
- **A place outside every checkout** is named by what it is — *"the session transcript"*, *"the user-level settings file"* — never by its path.
- **Quoted command output is rewritten the same way.** A linked worktree's `.git` pointer quoted as `gitdir: <main checkout root>/.git/worktrees/<name>` is written `gitdir: .git/worktrees/<name> (main checkout)`. `<main checkout root>`, `<name>` and `<other branch>` in these rules are illustrative text, not tokens.

**The seven categories:**

- **tooling-gap** — a command an agent needed but couldn't run: the `<parity_vocabulary>` reference implementation's own analyzer has no entry in the autonomous permission profile, so changes under `<reference_impl>` ship analyzer-unverified (*applies only when `phases.parity` is `true`*); the configured `commands.*` string a backend build needs is gated in the run copy, so those tasks ship without a build check; a quoted wrapper path failing the allowlist guard and being refused on `ask`.
- **silent-failure** — a phase that skipped or lied: a permission glob not matching the run copy so a whole phase was skipped with no error; a run reporting `completed` after dying mid-review; a tracked artifact omitted from the commit step's explicit path list and lost at PR time.
- **flow-efficiency** — redundant or wasted work: uncommitted artifacts regenerated from scratch after a resume because the checkbox ledger is the only resume state; a reviewer whose findings are near-entirely redundant with another's; a phase that adds nothing to a given diff shape.
- **optimization** — a **fired trip-wire** from the table above, reported as a measurement: *"task 3 needed 4 review rounds; rounds 2–4 each raised net-new findings rather than re-raising unfixed ones"*, *"the same missing-localization finding hit 5 of 7 tasks"*.
- **agent-contract** — an instruction that made an agent do the wrong thing: a reviewer that FAILs on any finding and ping-pongs the convergence loop; an ambiguous placeholder resolved differently by two agents.
- **shared-state** — cross-branch hazards: agents in a run copy resolving `<state_dir>/` to the *main* repo and writing the artifact onto the default branch instead of the run's branch; two runs colliding on a shared file.
- **convention** — a project convention costing more than it gives: line-number coordinates in a maintained doc, which go stale on every edit above them.

## Commit mechanics

**Direct wrapper call, with the `observations` artifact kind.** Commit through the main checkout's `commit-on-branch.sh` wrapper (`<MAIN_REPO>/<scripts_dir>/commit-on-branch.sh`) — never a bare `git add` / `git commit`, for this commit or for the re-stage under **Wrapper exit status** below. Two independent reasons:

- **The `observations` kind is this file's form.** This intake file is a single-file report with **no** readiness section to flip, so no `--unit` form fits it; the wrapper's artifact table fixes its one path and its subject, the canonical form for a non-readiness artifact in `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6.
- **Commit through the wrapper, never a raw `git commit`, in a headless run.** The main checkout's copy of the wrapper is granted by the unattended profile's literal `allow` entry and is the one commit route that profile runs outside the sandbox. A raw `git commit` — or a bare `git add` — runs sandboxed, where it cannot move the main checkout's branch, whose whole `.git` the profile write-denies. The wrapper call keeps that literal match only while **nothing in the command** carries a `$`, a backtick, `|`, `>` or `<`.

**Machine-path check — before every wrapper call.** Resolve the needles first, each by one **bare** single-statement command whose output you read — never nested, never kept in a shell variable: every line beginning `worktree ` in `git worktree list --porcelain` gives a checkout root, `<MAIN_REPO>` is one more, and this run's `$REPO_ROOT` is among them, and `jq -nr env.HOME` gives the home directory (`jq` is already a prerequisite of the plugin's guards, `${CLAUDE_PLUGIN_ROOT}/hooks/README.md` → `## Prerequisites`). Drop a needle that is empty, is `/`, or is a single path segment — a `/` followed by a name with no further `/`, such as `/app` or `/root` — and log which source it came from: as a fixed-string match such a needle also matches inside an ordinary repo-relative path (`/src` inside `cli/src/cli.ts`), so a correct entry would read as a hit no rewrite can clear. With every needle dropped, the check could not run. Then run one single-statement command with every needle and the intake file's absolute path spelled out as literals — the angle-bracketed names below are illustrative text, not tokens:

```zsh
grep -nF -e '<home directory>' -e '<checkout root>' -e '<checkout root>' '<absolute path of the intake file>'
```

Single-quote every needle and the file path: a home directory or checkout root may contain a space, and an unquoted one splits into a word `grep` opens as a file, which yields status `2` with the hits already printed. A needle that itself contains a single quote is dropped like an empty one, and its source is logged; if the intake file's own path contains one, the check could not run. It carries no `$`, no `$(…)`, no pipe and no redirect, so `grep`'s own entry in the unattended profile allows it, as the checkout-root rule requires. `grep`'s status is the verdict: `1` clean, `0` hit, `2` could not run. **On `0`**, each printed line names a line of the file: rewrite the offending text with the file tool by `## The entry format` → **Every path in an entry is repo-relative.**, then run the same check again; run the wrapper only on status `1`, never on `0`. The check covers the **whole** file, and a hit in an earlier block is rewritten too — the one touch of an earlier block this file sanctions, because it changes a path's spelling and no observation. A hit the rewrite cannot clear means **no commit**: handle the edit as **Wrapper exit status** below handles exit 2 — a first write is left untracked, a later write is reverted with the file tool — and report it. **On `2`, or a needle command that fails**, the check could not run: log it and go on to the wrapper — best-effort, `## What the orchestrator may log — rules` → rule 4; with some needles resolved, run with those and log which source failed. The check binds this intake file only: a document that imports this section's reasoning and wrapper exit codes does not import the check.

**Exact staging + commit.** The `observations` kind stages **only** the intake file, `<state_dir>/improvement_observations/<branch>.md`, resolved against `--repo` — never a blanket staging — and a path that does not exist is skip-with-warning rather than a hard error. Its fixed subject is **the same in both flows**, so neither activating fork can drift it, and the call names neither the path nor the subject:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact observations --push
```

with `<MAIN_REPO>` and `<repo_root>` each spelled as the literal text it resolves to and no `$` anywhere in the command, issued once, alone and never compounded — `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6 and `${CLAUDE_PLUGIN_ROOT}/instructions/docs_orchestration_instructions_autonomous.md` → `## Commit mechanics (single source of truth)` give the reasoning. No `Co-Authored-By:` / trailer (project convention): the wrapper builds the message from its artifact table and runs no commit hook. Do not create a partial commit.

**Wrapper exit status (surface the error).** The call prints its return block, or one `error: <line>` with a non-zero exit — surface that line and the exit rather than retrying or bypassing. The exits are: **exit 0** (committed — including a landed exit 1, which the wrapper re-syncs itself and reports with an `index_sync: failed — …` line only when that re-sync did not take), **exit 1** (a refusal or a git failure, including a branch that moved under the wrapper), **exit 2** (protected-branch refusal), **exit 3** (`error: nothing to commit`). **An `index_sync:` line is never reverted**: the commit stands and the file already matches the new tip, so a revert would dirty the tree — count the write as landed and report the line. **Exit 3 is the expected outcome whenever the write added nothing** — typically a resumed run that observed nothing of its own and so appended nothing to an already-tracked file: what is there is already committed, so there is nothing to commit — not an error, and not something to retry. Surfacing an exit 1 / exit 2 means logging it, not halting: this step is best-effort and never blocks the D.2 Done summary. ⚠️ **But do not walk away from the edit you just made** — and what that takes depends on **which** non-commit status you got. (A **later** write below is one whose intake file is already tracked — a user-review-fix round, or a resumed run, writing to a `<branch>.md` an earlier run already committed; **the operative condition is tracked-ness, not the shape of the write.**) **Exit 2, and every exit 1 but the one below, leave nothing staged**: on a **first** write the intake file is merely untracked, and the engine's clean-tree checkpoints tolerate untracked `<state_dir>/…` artifacts, so a refusal is harmless there; on a **later** write the file is already **tracked**, so leaving the edit would make the tree **dirty** at the Phase-D checkpoint and break the clean-tree invariant this commit point exists to preserve — **revert your edit**, restoring the file to its committed content (on the usual append, by deleting the block you just added), which on its own restores a clean tracked tree. **Exit 1 leaves the path staged only when the branch moved under the wrapper** — its `error:` line says the given paths are left staged — so the tree is dirty-tracked whichever kind of write this was. On a **later** write, revert as above **and then issue the same call a second time** to re-stage the reverted path: it matches the branch's tip, so that call returns **exit 3** and leaves the index matching it, nothing staged; any other status is surfaced like the first. On a **first** write, delete nothing: the kind stages exactly the intake file's path, and a path neither the branch's tip nor the working tree holds is skipped rather than staged as a removal (`<scripts_dir>/commit-on-branch.sh`'s **STAGING POLICY** header) — a first write's file is not in the tip — so no call can clear the staged addition — leave the file in place and report its path as left staged. **Revert with the file tool**: `git restore` / `git checkout` sit in the profile's `ask` list, so either is refused in a headless run. Whatever the outcome, record it — the wrapper's exit code and `error:` line, anything left staged, and the observations you could not land — in the Done summary instead (`## Surfacing it in the Done summary`). Best-effort means the run continues, never that the tree is left dirty where the profile lets you clean it.

**Where the step owns a ledger entry.** `<entry>` is the entry the activating Override names.

- **The file changed** — the call above also carries `--flip <entry>`. A file changed only by the machine-path rewrite counts as changed, and so does one an interrupted session left uncommitted.
- **The file did not change, or the whole step was skipped** — do not call the wrapper on the file; flip `<entry>` alone (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6).
- **The commit did not land** — a refused call, or a machine-path hit that could not be cleared: do the revert and re-stage stated above first, then flip `<entry>` alone. The re-stage call carries no `--flip`: with one it would commit the tick instead of returning exit 3.

## Push

The `## Commit mechanics` call's `--push` pushes in the same call — after exit 0 or exit 3, never after a refusal — so no separate push call follows it, and no exit-code gate is written around it: an `if …; then … fi` / `for …; do … done` block falls through the safe-compound allow and is refused at once in a headless run, with no commit made. Exit 3 still pushes, which is what lets a re-entry that appended nothing publish an earlier unpushed commit. **A run that observed nothing with no intake file yet tracked** skips the whole step, so no commit *and no push* is issued at all, except the flip-alone call where the step owns a ledger entry. The push is best-effort: a `pushed:` value other than `yes` in the return block is surfaced but never blocks the D.2 Done summary.

The push reaches **only** the run's own **non-protected run branch** — a local→remote sync of an already-landed commit, not an extension past Phase D. Each activating flow's **Hard boundary** is therefore unchanged: the flow still ends at "branch ready for review," never merges, never pushes to a protected branch, and never opens a PR.

## Ledger / resume

**Where the step owns an entry**, `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.2 states what resolves it, and `## Commit mechanics` → **Where the step owns a ledger entry.** how it is flipped. A resume that finds it resolved skips the step and never retries it, a failed one included.

**Where the step owns no entry**, add no `[ ]`/`[x]` flip for it.

**In either case** an unresolved step is **safe to re-enter, not byte-idempotent**: a pause/resume within Phase D re-enters this step, and the resumed session appends only its own observations (nothing, in the common case) on top of whatever already landed. A re-entry that appends nothing — the normal case, the freely-observed class being unrecallable and the trip-wire class already present — writes no file change and, where the step owns no entry, yields wrapper **exit 3** (nothing to commit; the same call still pushes); a re-entry that appends a genuinely new observation commits normally at exit 0. The one exception is a re-entry whose machine-path check rewrote a path in an earlier block (`## Commit mechanics` → **Machine-path check — before every wrapper call.**): the file changed, so the wrapper commits at exit 0, and that commit carries no observation of this session's. Neither outcome is an error, and neither loses or duplicates an earlier block.

**Ordering constraint, where the step owns no entry — the write must precede the flow's terminal Phase-D ledger flip.** That flip is the **last** ledger entry of the run, so a pause taken *after* it resumes into a Phase D that resume-from-ledger skips **entirely**: any observations not yet written would be lost permanently, with no artifact left to recover them from. The write therefore lands **before** that flip, every time. **The activating Override names which entry that is** (for reference, `R5` in the user-review-fix flow — the Override is its owner) and amends its own fork's Override G bullet, so the ordering is also stated where that entry is defined.

## Surfacing it in the Done summary

When observations were logged, the run's D.2 Done summary carries one additional bullet, alongside that flow's branch-statistics bullet:

`📋 <N> improvement observation(s) logged → <state_dir>/improvement_observations/<branch>.md`

`<N>` is the count **actually written** to the file — never a rounded, intended or estimated number. **Omit the bullet entirely when this session logged no observations** — whether the whole step was skipped, or it was entered on an already-tracked file and appended nothing. **A reverted write is not "logged" either:** on a **later** (already-tracked) write, a wrapper exit 1 / exit 2 means the edit is reverted (`## Commit mechanics`), so the file no longer carries those observations — do not emit this bullet as though it did; report the exit code and the observations you could not land in the Done summary instead. The landed exit 1 is no such status: the wrapper reports it as exit 0, nothing is reverted, and the bullet is emitted as on exit 0. On a **first** write nothing is reverted and the file does carry the observations, so emit the bullet — but say alongside it that the commit did not land — and, where an **exit 1** left the path staged, that it is left staged (`## Commit mechanics`). **A machine-path check that could not run, or a hit it could not clear, is reported in the Done summary beside this bullet**; a hit that was rewritten and cleared is not, and a file left uncommitted by an uncleared hit gets the same bullet treatment as a reverted or unlanded write. **Exit 3 means this session appended nothing** (any append changes the file and commits at exit 0 — but exit 0 alone does not mean this session appended, because a machine-path rewrite of an earlier block commits at exit 0 too; the bullet counts what this session appended, never the exit code), so there is nothing for this session to report: omit the bullet, and never count an earlier session's or round's blocks as this run's — including a trip-wire this session re-derived but did not re-append.
