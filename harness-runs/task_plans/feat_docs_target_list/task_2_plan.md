### Task 2 — Record, tick and resume the docs phase from a committed target list

**Goal:** Rewrite `docs_phase_instructions.md` so that the phase commits its survey as a list before the first document, commits each document with its target's tick, closes a failed target with its cause, and continues from the list on every re-entry.

**Depends on:** Task 1, which adds the artifact kind used here. `<commit_call> --artifact docs-targets` commits exactly `<state_dir>/docs_catalog/<branch>_doc_targets.md` under `chore: Record docs targets for <branch>`.

**Where this task stops.** It edits one file. Task 3 updates the two forks, the ledger module and the flow document. Task 5 builds the run summary's reader of the format below. The docs catalog run, the two docs agents and their return schemas do not change.

**Constraints that bind this task:**

- The phase is best-effort: no failure in it blocks, parks or escalates.
- The file's opening **Skip this phase unless `phases.docs` is `true`** line stays first, so an off phase reads and writes no list.
- The file's reader is the orchestrating agent. Write direct instructions only: no rationale, no description of scripts, no mention of the summary reader or the run driver.

### The list — the contract

Path: `<state_dir>/docs_catalog/<branch>_doc_targets.md`. The instruction file must show this format verbatim:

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

- `<run>` is read from the flow-progress ledger's header: `task` for `(engine: task)`, `user_review round <n>` for `(engine: user_review, round <n>)`.
- `surveyed` is `HEAD` from a bare `git rev-parse HEAD` issued before the survey.
- `output_path` is repo-relative. The one other value is the literal `none`, written only on a `[-]` entry for a missed document that names no single file.
- A survey entry takes every field from its target, `hints` from `entry_hints`. Any entry changed to `[-]` keeps its other lines and gains the `cause` line.
- A new section goes at the end of the file. An earlier section is never deleted.
- `[ ]` is open; `[x]` is written and committed; `[-]` is skipped, with its cause, and never tried again. A line break inside a value becomes a space.

### Targets

- `plugin/instructions/docs_phase_instructions.md`

**Work:**

- [ ] **The list and resuming.** Add a section with the contract above, and the steps every entry into the phase takes before anything else:
  1. With the list on disk, run `git status --porcelain -- <list>`. If it prints a line, a session ended between an edit and its commit. For each entry that is `[x]` on disk but not in `git show HEAD:<list>`, issue that target's document commit again. For any other difference, issue `<commit_call> --artifact docs-targets`. `<commit_call>` is the calling fork's binding.
  2. If the list has a section for this `<run>`, do not survey. Compute the scoped branch diff for that section (next bullet), then go to its first `[ ]` entry, or to the INDEX step when it has none.
  3. Otherwise go to the survey. Sections of other runs never count as this run's list.
- [ ] **What to survey** (replaces `## Auto-skip`). Two commits bound the range, so that a resumed session gets the range the section's survey covered:

  | | `<end>` | `<base>` |
  |---|---|---|
  | Before this run's survey | the `HEAD` commit id that the new section records as `surveyed` | the `surveyed` commit of the list's last section |
  | This run's section exists | that section's own `surveyed` commit, never `HEAD` | the `surveyed` commit of the section just before it |

  - No `<base>` section, or `git merge-base --is-ancestor <base> <end>` exits non-zero: the whole branch, with the two existing `git diff … origin/<default_branch>...HEAD` commands, `<end>` in place of `HEAD`.
  - Otherwise, every change the branch made in between, hand-made commits included and commits merged in from the default branch left out: names from `git log -c --name-only --format= <base>..<end> --not origin/<default_branch> -- <the same two exclusions>`, content from `git log -c -p --format=%h <base>..<end> --not origin/<default_branch> -- <the same two exclusions>`.

  Either pair is **the scoped branch diff** that the survey gets, and every writer and reviewer (`diff_ref`) dispatch of the section except a **carried target's**. Each of those, in the session that moved the target and in a resumed one, gets the whole-branch pair of the first bullet above instead, `<end>` being this section's `surveyed` commit. Two kinds of entry in this run's section are carried targets, both recognised from the list alone:
  - its slug is in an earlier section as `[-]` with the cause `moved to <run>`, for this `<run>`;
  - its reason is `reported as missed by the review of <slug>`, and that `<slug>` is itself a carried target.

  Delete *"or the run's known diff"*. Keep the non-product path test, applied only before this run's survey; when it holds, or no name is printed, write and commit a section with `result: none` and the reason `no product-code changes`, log it, and end the phase. Keep the `origin/<default_branch>` fallback sentence byte for byte.
- [ ] **Survey and first commit** (step 1 of `## Loop`).
  - `targets`: write the section, one `[ ]` entry per target, any entry for `<docs_root>/INDEX.md` last. `targets_none`: write it with `result: none` and the writer's reason.
  - Every `[ ]` entry of an earlier section moves into the new section as `[ ]`, its action, path, reason and hints copied, and the new section then has `result: targets`. Where the new targets already hold that slug, keep the new target's entry and add no second one. In both cases mark the entry `[-]` in the old section with the cause `moved to <run>`.
  - Commit with `<commit_call> --artifact docs-targets` before dispatching any writer. Exit 0 and exit 3 go on; on exit 4 issue it once more; on any other exit, or a second 4, undo this edit of the file, log the error line and end the phase.
  - The survey's `error` route writes no section, so a later survey still covers these changes.
- [ ] **Per target** (step 2). Walk the first `[ ]` entry of the section until none is left; keep the STOP and PAUSE checks, the review, and the fix loop with its cap.
  - **Writer failure** on the first dispatch: mark the entry `[-]` with the cause (the `blocker`, the `reason`, or the failed return check), commit with `<commit_call> --artifact docs-targets`, log a refused commit, and go on to the next target.
  - **Missed documents**: for every slug in any review's `` `docs-reviewer.missed_docs` ``, add an `update` entry after the section's last entry but before an INDEX entry, unless the section already has that slug. Its reason is `reported as missed by the review of <slug>`, naming the target whose review returned it, and its hints are empty. Its path is the one file named `<missed slug>.md` under `<docs_root>`; with none or several, add it as `[-]` with the path `none` and the cause `no single document named <missed slug>`.
  - **Commit**: with the document final, change its entry to `[x]`, then make one commit of the document, the list, and any changed `needs_review.md` and `reviews/<slug>/` files, with the existing `docs: <new|update> <doc_title>` subject and `## Commit mechanics`. A document committed as-is with open findings is `[x]` too. Where the call committed nothing, for any reason but exit 3, change the entry to `[-]` with the cause `commit refused — <error line>`, commit the list alone, and go on.
- [ ] **INDEX** (step 3) **and the ledger line.** Run step 3 only when `INDEX.md` exists, this section has an `[x]` entry, and it has no entry for `INDEX.md`. On `written`, append an `[x]` entry, slug `index`, action `update`, path `<docs_root>/INDEX.md`, reason `documents written in this section`, hints empty, and commit it with the INDEX in one commit. On the `error` route, append it as `[-]` with the cause and commit the list alone. In `## Where it runs & the non-blocking rule`, keep the existing **Ledger.** rule, and state that a pause or a stop is not an ending: it leaves the open entries `[ ]` and flips nothing.

**Verification:**

- Read the finished file as a session resuming in each of these states, and confirm it names one next action: no list; this run's section with an open entry; this run's section with none; only another run's section; a tick on disk with no commit; all targets closed but the INDEX not written.
- For the state with an open entry, confirm the file also gives the range to dispatch with, ending at this section's `surveyed` commit: from the previous section's `surveyed` commit when there is one, and the whole branch when this section is the first.
- For a section holding an entry moved from an earlier one, confirm that a resumed session can tell it from the list alone, and that its writer and reviewer dispatches get the whole branch up to this section's `surveyed` commit, while the section's other targets keep the section's range. Confirm the same for an entry whose slug the new survey also returned.
- Every entry the file tells the orchestrator to write has a stated value for the mark, slug, action, path, reason and hints, and for the cause when it is `[-]`.
- In a throwaway repository built under the system temp directory by a probe (`plugin/instructions/probe_route.md` → `## The route`), the two `git log` commands list a file changed by a hand-made commit between `<base>` and `<end>`, and omit both a file that arrived only by merging the default branch and one committed after `<end>`. The planner could not run this, so correct the commands if the probe disagrees. If the probe cannot run, say so in the return.
- Every commit the file describes that adds a document also carries the list.
- The file states each rule once and carries no reason for a rule.

**Deviations from plan:**

- The whole-branch commands are written with `<end>` in place, so the file no longer holds a literal `origin/<default_branch>...HEAD`. `cli/test/diff-base-corpus.test.mjs` → `DIFF_SITE` matches only ranges ending in `HEAD`, so its `fallback-sentence` case no longer selects this file. The sentence is still there byte for byte; only its guard is lost, and the guard file is outside this layer.
- **Assumption:** `<doc_title>` in a document's commit subject is the document's first heading; no survey field carries a title and a resumed session needs one. Reversible: one clause.
- **Assumption:** when the resume step's `docs-targets` commit is refused, it follows step 1's exits if `HEAD` lacks this run's section, and is otherwise logged and passed over; the plan states no route. Reversible: one sentence.
- As planned, the `no product-code changes` ending carries no open entry over: an earlier section's `[ ]` entries stay there until a later run surveys.
