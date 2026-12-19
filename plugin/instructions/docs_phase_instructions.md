# Docs phase — keep the "second brain" in sync with a shipped change (post-implementation, mode 2)

**Skip this phase unless `phases.docs` is `true` in `devscene.config.json`.**

## Resolved values

The tokens below resolve from the adopting repository's `devscene.config.json`. `<commit_call>` is the calling fork's binding, and `<branch>` resolves from that fork's entry core `## Setup`. Every other `<…>` name in this file is resolved where it appears.

| Token | Class | How to resolve it |
|---|---|---|
| `<docs_root>` | config value | `docs.root` — the repo-relative directory holding the documentation corpus this phase writes into. Read **only** when `phases.docs` is `true`. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. Inside a git pathspec, strip any trailing slash from it. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory the generated wrapper scripts live in. |
| `<default_branch>` | config value | `defaultBranch`. Its remote-tracking ref `origin/<default_branch>` is the base of the commands in `## What to survey`. Where git reports `origin/<default_branch>` unknown — a repository with no `origin` remote — re-issue that command once with `<default_branch>` in its place and say which base you used. |

---

Write or update the affected docs under `<docs_root>` on this run's own branch, by dispatching `docs-writer` and `docs-reviewer`.

## Where it runs & the non-blocking rule

- Run it **after** the branch's implementation and reviews are complete, at the **start of Phase D**, before the statistics and improvement-observations writes.
- **Best-effort.** Log any failure (survey error, writer/reviewer failure, non-convergence) and go on with the flow.
- **Ledger.** Where the activating override names a flow-progress ledger entry for this phase, flip that entry alone (`${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` §1.6) when the phase ends, on every ending: docs committed, nothing to write, or failed and logged. A pause or a stop is not an ending: leave the open entries `[ ]` and flip nothing.

## The target list

`<list>` is `<state_dir>/docs_catalog/<branch>_doc_targets.md`. Write it in exactly this format:

```
# Documentation targets — <branch>

## Survey — <run>
- surveyed: <full commit id>
- result: targets
- [x] `<slug>` · <new|update> · <output_path>
  - reason: <one line>
  - hints: <one line, or nothing after the colon>
- [-] `<slug>` · <new|update> · <output_path>
  - reason: <one line>
  - hints: <one line>
  - cause: <one line>
- [ ] `<slug>` · <new|update> · <output_path>
  - reason: <one line>
  - hints: <one line>
```

A survey with nothing to write has `- result: none` and a `- reason: <one line>` line, and no entry.

- **`<run>`** — read it from the header of `<state_dir>/flow_progress/<branch>_progress.md`: `task` for `(engine: task)`, `user_review round <n>` for `(engine: user_review, round <n>)`.
- **`surveyed`** — `HEAD`, from a bare `git rev-parse HEAD` issued before the survey.
- **`<output_path>`** — repo-relative. The one other value is the literal `none`, only on a `[-]` entry for a missed document that names no single file.
- **Fields** — a survey entry takes every field from its target, `hints` from `entry_hints`. An entry changed to `[-]` keeps its other lines and gains the `cause` line. Replace a line break inside a value with a space.
- **Marks** — `[ ]` is open; `[x]` is written and committed; `[-]` is skipped, with its cause. Never try a `[-]` entry again.
- **Sections** — add a new section at the end of the file. Never delete an earlier one.

### Entering the phase

On every entry, before anything else:

1. **Land what an ended session left.** With `<list>` on disk, run `git status --porcelain -- <list>`. If it prints a line:
   - For each entry that is `[x]` on disk but not in `git show HEAD:<list>`, issue that target's document commit again and route it as the **Commit + push** bullet of `## Loop` step 2 states.
   - For any other difference, issue `<commit_call> --artifact docs-targets`. Where `HEAD`'s copy lacks this `<run>`'s section, route its exits as `## Loop` step 1 states; otherwise log a refused commit and go on.
2. **Resume.** If `<list>` has a section for this `<run>`, do not survey. Compute that section's scoped branch diff (`## What to survey`), then go to `## Loop` step 2 at its first `[ ]` entry, or to step 3 when it has none.
3. **Survey.** Otherwise go to `## What to survey`. Never take another run's section as this run's list.

## What to survey

Two commits bound the range:

| | `<end>` | `<base>` |
|---|---|---|
| Before this run's survey | the `HEAD` commit id the new section records as `surveyed` | the `surveyed` commit of the list's last section |
| This run's section exists | that section's own `surveyed` commit, never `HEAD` | the `surveyed` commit of the section just before it |

- **The whole-branch pair** — use it when there is no `<base>` section, or `git merge-base --is-ancestor <base> <end>` exits non-zero. Names, then content:

  ```
  git diff --name-only --no-renames origin/<default_branch>...<end> -- ':(top,exclude)<state_dir>/*<branch>*' ':(top,exclude)<state_dir>/docs_catalog/reviews/*'
  git diff origin/<default_branch>...<end> -- ':(top,exclude)<state_dir>/*<branch>*' ':(top,exclude)<state_dir>/docs_catalog/reviews/*'
  ```

- **The since-last-survey pair** — use it otherwise. Names, then content:

  ```
  git log -c --name-only --no-renames --format= <base>..<end> --not origin/<default_branch> -- ':(top,exclude)<state_dir>/*<branch>*' ':(top,exclude)<state_dir>/docs_catalog/reviews/*'
  git log -c -p --format=%h <base>..<end> --not origin/<default_branch> -- ':(top,exclude)<state_dir>/*<branch>*' ':(top,exclude)<state_dir>/docs_catalog/reviews/*'
  ```

Never run any of the four without the exclusions. The pair this picks is **the scoped branch diff**. Give it to the survey and to every `docs-writer` and `docs-reviewer` (`diff_ref`) dispatch of the section, except a **carried target's**: give each of those the whole-branch pair, `<end>` being this section's `surveyed` commit. An entry of this run's section is a carried target when either holds:

- its slug is in an earlier section as `[-]` with the cause `moved to <run>`, for this `<run>`;
- its reason is `reported as missed by the review of <slug>`, and that `<slug>` is itself a carried target.

**Nothing to survey.** Apply this only before this run's survey. When the name list is empty or holds **only** paths on the list of `### Paths that need no survey` — write this run's section with `result: none` and the reason `no product-code changes`, commit it as `## Loop` step 1 states, log `docs phase: no product-code changes — skipped`, and end the phase. Where an earlier section holds a `[ ]` entry, do this instead: dispatch no survey, add this run's section by `## Loop` step 1's **Carry open entries over.**, commit it as that step states, and go to step 2.

### Paths that need no survey

Survey a branch that changed one path not on this list. Add no path to the list by judgement. A directory entry whose configured value is unset, empty or `.` covers nothing.

Every path under:

- `<state_dir>/`
- `<docs_root>/`
- `<scripts_dir>/`
- `.claude/`
- `.github/workflows/`

Every file, in any directory, named:

- `*.test.*`
- `devscene.config.json`
- `package-lock.json`
- `npm-shrinkwrap.json`
- `yarn.lock`
- `pnpm-lock.yaml`
- `bun.lock`
- `bun.lockb`
- `uv.lock`
- `poetry.lock`
- `Pipfile.lock`
- `Cargo.lock`
- `Gemfile.lock`
- `composer.lock`
- `go.sum`

### The survey dispatch

Fill `<names_command>` and `<diff_command>` with the two commands of the scoped branch diff, every value in them resolved.

```
mode: survey
Branch diff: run both commands, the names first. Together they are the whole range to survey.
<names_command>
<diff_command>
Index: <docs_root>/INDEX.md, where it exists.
Docs tree: <docs_root>/
```

## Loop

1. **Survey.** Dispatch `docs-writer` with the block of `### The survey dispatch`. Read its return as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:
   - `targets` → write this run's section with `result: targets` and one `[ ]` entry per item of `` `docs-writer.targets` `` (`action` `new` / `update`, `slug`, `output_path`, `reason`, `entry_hints`), any entry for `<docs_root>/INDEX.md` last.
   - `targets_none` → log `` `docs-writer.reason` `` and write this run's section with `result: none` and that reason.
   - `phase_disabled` or `blocker`, or the third consecutive return that fails the check (`agent_return_contract.md` → `## A return that fails the check`) — this step's `error` route → log it, write no section, and end the phase.

   **Carry open entries over.** In the same edit, for every `[ ]` entry of an earlier section:
   - Add it to the new section as `[ ]`, any INDEX entry staying last, its action, path, reason and hints copied. Where the new section already holds that slug, keep the new target's entry and add no second one.
   - Mark it `[-]` in the old section with the cause `moved to <run>`.
   - Give the new section `result: targets` and no section-level `reason` line.

   **Commit the list** with `<commit_call> --artifact docs-targets` before dispatching any writer:
   - Exit 0 or 3 → go on to step 2, or end the phase when the section is `result: none`.
   - Exit 4 → issue the call once more.
   - Any other exit, or a second 4 → undo this edit of `<list>`, log the `error:` line, and end the phase.
2. **Per target.** Walk the first `[ ]` entry of this run's section until none is left; check `<state_dir>/STOP` + `<state_dir>/PAUSE` before each dispatch, same safety contract as the surrounding flow:
   - **Write.** Dispatch `docs-writer` with the block of `### The document dispatch`. An `outcome` of `written` → review and commit `` `docs-writer.doc_path` ``. An `outcome` of `phase_disabled` or `blocker`, or a third failing return, is this bullet's `error` route:
     - On the target's first dispatch, mark the entry `[-]` with the cause `` `docs-writer.blocker` ``, `` `docs-writer.reason` `` or the check that failed, commit with `<commit_call> --artifact docs-targets`, log a refused commit, and continue with the next entry.
     - On a re-dispatch in the fix loop, commit the doc as-is and append `<slug>` + the open findings to `<state_dir>/docs_catalog/needs_review.md`.
   - **Review.** Dispatch `docs-reviewer` with the block of `### The review dispatch`. Read its return as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states: an `outcome` of `PASS` → commit; an `outcome` of `FAIL` → the fix loop; an `outcome` of `phase_disabled` or `blocker`, or the third consecutive return that fails the check — this bullet's `error` route → append `<slug>` and `` `docs-reviewer.blocker` ``, `` `docs-reviewer.reason` `` or the check that failed to `<state_dir>/docs_catalog/needs_review.md` and commit the doc as-is.
     - **Resolve `<i>` to the next free index.** List `<state_dir>/docs_catalog/reviews/<slug>/`: `<i>` is one past the highest `review_<n>.md`, or `0` when the directory is absent or empty. Never write to an index that exists.
   - **Missed documents.** For every slug in any review's `` `docs-reviewer.missed_docs` `` that this run's section does not already hold, add a `[ ]` entry after the section's last entry but before an INDEX entry: action `update`, the reason `reported as missed by the review of <slug>` naming the target whose review returned it, empty hints, and as its path the one file named `<missed slug>.md` under `<docs_root>`. With no such file or several, add it as `[-]` with the path `none` and the cause `no single document named <missed slug>`.
   - **Fix loop (cap 3).** On an `outcome` of `FAIL`, re-dispatch the writer with the block of `### The revision dispatch` and re-review at `i+1`, at most three times; then commit the doc as-is and append `<slug>` + the open findings to `<state_dir>/docs_catalog/needs_review.md`.
   - **Commit + push.** With the document final, change its entry to `[x]`, a document committed as-is included. Then make one commit of the document, `<list>`, and `needs_review.md` and the `reviews/<slug>/` files where changed, subject `docs: <new|update> <doc_title>`, by `## Commit mechanics` below; `<doc_title>` is the document's first heading. Where the call committed nothing, for any reason but exit 3, issue the identical commit call once more. Where that call also commits nothing, for any reason but exit 3, change the entry to `[-]` with the cause `commit refused — <error line>`, commit with `<commit_call> --artifact docs-targets`, log a refused commit, and go on.
3. **INDEX.** Run this step only when `<docs_root>/INDEX.md` exists, this run's section has an `[x]` entry, and it has no entry for `<docs_root>/INDEX.md`. After step 2's STOP and PAUSE checks, dispatch `docs-writer` with the block of `### The INDEX dispatch`. Append an entry with the slug `index`, the action `update`, the path `<docs_root>/INDEX.md`, the reason `documents written in this section` and empty hints, marked by the return:
   - `written` → `[x]`, without a review; commit it with the INDEX as step 2's **Commit + push** bullet states.
   - Step 2's **Write** `error` route → `[-]` with the cause; log it and commit with `<commit_call> --artifact docs-targets`, logging a refused commit.

   End the phase after this step, run or not.

### The document dispatch

Fill `<action>`, `<slug>`, `<output_path>`, `<reason>` and `<hints>` from the target's entry in `<list>`, and `<names_command>` and `<diff_command>` with the two commands of the target's diff (`## What to survey`), every value in them resolved.

```
mode: update
Target: action: <action>, doc_slug: <slug>, output_path: <output_path>
Reason: <reason>
Entry hints: <hints>
doc_type and doc_title: for action new, choose them from the change; for action update, keep the document's own.
Branch diff: run both commands, the names first.
<names_command>
<diff_command>
Current content, for action update: the file at output_path.
```

### The revision dispatch

Fill `<findings_file>` with `` `docs-reviewer.findings_file` `` of the review that failed, and every other token as `### The document dispatch` states.

```
mode: update
Target: action: <action>, doc_slug: <slug>, output_path: <output_path>
Reason: <reason>
Entry hints: <hints>
doc_type and doc_title: for action new, choose them from the change; for action update, keep the document's own.
Branch diff: run both commands, the names first.
<names_command>
<diff_command>
Current content, for action update: the file at output_path.
findings_file: <findings_file>
```

### The review dispatch

Fill `<findings_path>` with `<state_dir>/docs_catalog/reviews/<slug>/review_<i>.md` and `<iteration>` with `<i>`, the index step 2's **Review** bullet resolves, and every other token as `### The document dispatch` states.

```
mode: update
doc_path: <output_path>
Target: action: <action>, slug: <slug>
diff_ref: run both commands, the names first.
<names_command>
<diff_command>
findings_path: <findings_path>
iteration: <iteration>
```

### The INDEX dispatch

Fill `<output_path>` with `<docs_root>/INDEX.md`, `<written_documents>` with one line per `[x]` entry of this run's section giving its slug, action and path, `<state_dir>` with its configured value, and `<names_command>` and `<diff_command>` with the two commands of the scoped branch diff (`## What to survey`), every value in them resolved.

```
mode: update
Target: action: update, doc_slug: index, output_path: <output_path>
Fold these documents, written in this run, into the map:
<written_documents>
Fold in too any new entry of <state_dir>/docs_catalog/needs_review.md and <state_dir>/docs_catalog/parity_gaps.md, where they exist.
Branch diff: run both commands, the names first.
<names_command>
<diff_command>
Current content: the file at output_path.
```

## Commit mechanics

Commit and push each document as `${CLAUDE_PLUGIN_ROOT}/instructions/docs_orchestration_instructions_autonomous.md` → `## Commit mechanics (single source of truth)` states, with this phase's own paths and subject: the commit call, then the push as its own call, whatever the commit returned. `<commit_call> --artifact docs-targets` pushes itself: issue no push call after it.

**Put a skipped update back.** Before you commit `<list>` with an entry newly marked `[-]` for a writer's `error` route or a refused document commit:

1. Run `git status --porcelain -- <output_path>`. If it prints a line, run `git show HEAD:<output_path>`:
   - It succeeds → write its whole output back to the file with the `Write` tool, byte for byte. Where you cannot read the whole output, leave the file as it is.
   - It fails → the file is new: leave it as it is.
2. Commit `<state_dir>/docs_catalog/needs_review.md` and `<state_dir>/docs_catalog/reviews/<slug>/` as this section states, subject `docs: reviews of <slug>`. Name `<output_path>` in the same call only where step 1 wrote `HEAD`'s content back: naming it in any other case commits the skipped document. Exit 3 is normal. Log any other refusal and go on.
3. Run `git status --porcelain -- <output_path> <state_dir>/docs_catalog/needs_review.md <state_dir>/docs_catalog/reviews/<slug>/`, log every path it prints, and go on.
