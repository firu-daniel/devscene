# Improvement observations — noting harness/workflow problems met in the interactive tests or their fixes (best-effort)

## Resolved values

The tokens below resolve from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<default_branch>` | config value | `defaultBranch`. Its remote-tracking ref `origin/<default_branch>` is the base of the commit range `## Dispositioned units — an entry per unit closed without a fix` derives its entries from. Where git reports `origin/<default_branch>` unknown — a repository with no `origin` remote — re-issue that command once with `<default_branch>` in its place and say which base you used. |
| `<parity_vocabulary>` / `<reference_impl>` | config value | `parity.referenceName` / `parity.referenceImplPath` — the name of the reference implementation this project is kept in parity with, and the path to it. Read **only** when `phases.parity` is `true`. |

---

Note the harness, workflow and architecture problems you **met in your session's own part of the run** in the notes file your fork's Override names, and in no other file. That part is:

- **in a task run**, the fixes of the failed rounds of interactive tests, and never the tests themselves;
- **in a user-review round**, the interactive tests and their fixes.

That Override also names the parts of this file you follow, the units and the review folders.

**Never a gate.** Log a failure to note a problem and go on.

**Placeholder resolution.** `<branch>` resolves from your flow's own entry core `## Setup`, never from the file that cites this one.

## What the orchestrator may log — rules

1. **Observe, never act.** Never fix the harness, edit an agent definition or change a permission during the run. Log the problem and go on.
2. **Encountered, not imagined.** Log only what happened *in this run*, each with concrete evidence: the exact command and its failure, the dispatch that was redone, the test that was skipped, the file. No speculation and no opinion on architecture.
3. **At most 5 freely observed problems per run.** Trip-wire entries do not count.
4. **Do not dedupe against the ledger.** Do not search the triage ledger `<state_dir>/improvement_suggestions.md` for duplicates.
5. **Use the returns you already receive.** Take observations from every sub-agent's return object. Never ask a sub-agent to write the notes file.
6. **Measured, never invented.** An optimization observation is a **count or a comparison over this run's own dispatches**, backed by files on disk. Otherwise do not log it.
7. **Never propose a structural change**, such as splitting an agent, reordering phases, dropping a reviewer or rewriting a prompt. Say what happened. Add at most one line of hypothesis, labelled as one.

## Optimization observations — trip-wires, not reflection

At the point your fork's Override names, check those conditions below that it names. Log each one that fires, and nothing else in this class.

| Trip-wire | Fires when | Report |
|---|---|---|
| **Convergence churn** | one unit needed **≥3** review rounds | the unit, the round count, and — per round — whether findings were **net-new** or **re-raised** from the prior round |
| **Repeated defect class** | the same finding category hit **≥3** units | the category, the units, the citing reviewer |
| **Reviewer overlap** | two reviewers raised substantially the same finding on the same unit | the reviewers, the unit, the duplicated finding |
| **Zero-yield phase** | a reviewer ran on every unit and produced **no** change | which one, and the unit count it passed |
| **Index-only commit** | a unit's commit staged nothing but the readiness index and the unit's own detail file — no work file — which its message records on a body line as `mark <unit token> done — <staged set>` | one entry listing each such commit: its unit token, its short SHA, and the staged-set description that line gives |

How to evaluate them:

- **Units and review folders** are the ones your fork's Override I names. Never use another flow's.
- **A reviewer that never ran is not an observation**, whatever switched it off: a fork, a `phases.*` flag or the execution environment. Log nothing about it.
- **Index-only commit.** Take these commits from the one `git log` output of `## Dispositioned units — an entry per unit closed without a fix`, and run no second command. Match a **line** of the message framed `mark ` … ` done — `; the unit token is the text between the two. Apply that section's case rule to the leading word, and its limit to this run's own units.

**Counting rounds.** Count failed reviews, not saved files:

- List each review folder the Override names and read off the rounds that exist. Never assume that the numbers run without gaps.
- Rounds come in two shapes:
  - a `review_<i>.md` series in one folder;
  - a **round-suffixed folder** (`<branch>_x_review/`, `_2/`, `_3/`), whose series is the sibling folders that hold a merged index, named the same in each.
- A round folder of per-test files with no merged index is a round that passed. Do not count it.
- An `item_<N>/` folder of a unit with several layers holds every layer's files in one series. Split it by the layer each file's title names (`# <layer> review — …`), and treat each part as its own list.
- Of the files a per-unit layer review saved, count only one with a `## Must Fix` heading (`${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## A file with no finding`).
- A unit's number of rounds is the total over every folder the Override gives it: one per counted round folder, and every counted file of an item folder split by layer.

**Comparing rounds**, for the **net-new** or **re-raised** split:

- Sort each list's counted files by round and compare each with the one before it in the same list, whatever its number. For a **round-suffixed folder**, that is the merged index of the counted sibling folder before it.
- Never compare with another reviewer's folder, or with another layer's part of an item folder.
- A finding heading in both is *re-raised*; one only in the later is *net-new*. Never guess the split.
- Report the split per round, as counts.

Reading a file's title, its finding headings or its `## Must Fix` heading falls under `## Reading review findings — the narrow Phase-D exception`.

Write at most one entry per trip-wire.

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

## Reading review findings — the narrow Phase-D exception

For the trip-wires above, you may read findings files within four limits:

1. **Only when you add the trip-wire entries**, at the point your fork's Override names.
2. **Only for a unit or category that has already reached its threshold**, or for **Reviewer overlap**, which has none.
   - The thresholds are **≥3** review rounds for a unit and **≥3** units for a finding category. Take these counts from the artifact paths (rounds), the readiness indices (finding titles, which carry the category) and the returns you already hold.
   - Make the `## Must Fix` heading test only on a unit with **≥3** saved rounds by path, or where your fork's Override asks for it.
   - For **Reviewer overlap**, compare the finding titles of two reviewers that both reported on the unit. Take the titles from an index or a return that carries them, otherwise from the headings of those two reviewers' own findings files.
   - Where these sources do not settle a category or an overlap, log nothing for it.
3. **Only headings and titles, never a finding's body.**
4. **Only to make a count.** Never use what you read to make or revise a verdict, a fix or a dispatch.

Everywhere else, your core's rule against reading findings files stands.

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

- **A path in this run's own checkout** is written from that checkout's root (`<state_dir>/qa_reviews/<branch>_qa_review/qa_review_0.md`, `.git`).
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
