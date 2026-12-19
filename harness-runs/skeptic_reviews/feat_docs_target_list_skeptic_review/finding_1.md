### 1. A refused document update stays in the working tree after its target is closed, so a PAUSE is ignored and a later commit picks the update up

**File:** `plugin/instructions/docs_phase_instructions.md` (`## Loop` step 2, the **Commit + push** bullet) — "change the entry to `[-]` with the cause `commit refused — <error line>`"
**Class:** Wrong behaviour
**Failure:** If the docs orchestrator closes a target as `[-]` after the commit of its update to an existing document was refused twice, then the document stays changed in the run copy, a PAUSE raised during the rest of the phase is not honoured, and the next `--unit` commit made in that run copy commits the update although the list says it was skipped.

The bullet marks the entry `[-]`, commits the list alone and goes on. Nothing says what happens to the document. It stays changed in the working tree, and after a ref lock it is also staged, with the `needs_review.md` and `reviews/<slug>/` files the same call named: `cli/templates/scripts/commit-on-branch.sh` → "no commit made, and the given paths are left staged". The same gap exists on the **Write** bullet's `error` route when a writer changed its document but its third return still failed the check, and on step 3's `error` route for the INDEX.

Two results follow:

- **A PAUSE is ignored.** `plugin/instructions/autonomous_pause_and_ledger.md` → `### 2.2` treats any `git status --porcelain` line not opening with `??` as a tracked change, and for **Dirty-tracked** says "do **NOT** pause yet. Let the loop proceed through the next commit that cleans the tree". The later docs commits name only their own paths, so none of them cleans the tree. The phase runs to its end.
- **The update lands without its tick.** A unit commit stages every changed path (`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_stage_set`). A user-review round that reuses the run copy therefore commits the refused update inside an unrelated fix, while the list keeps the target as `[-]`. The task prompt asks that "no commit holds one without the other". The branch also reaches "branch ready for review" with a dirty tree, against `plan_orchestration_instructions_autonomous.md` → `## Autonomous-fork commit points — the clean-tree invariant (single source of truth)`.

**Scope.** The fix repairs an update to a document `HEAD` already holds, together with the `needs_review.md` and `reviews/<slug>/` files its refused commit named. Two cases are not repaired, and the fix logs what each leaves:

- **A refused document that is new to the branch.** Putting one away needs the file deleted, or unstaged after a ref lock, and an unattended run has no call for either: `git reset`, `git restore`, `git rm` and `git clean` are on the profile's `ask` list, which `dontAsk` refuses, and `git stash push` is refused as described below. Left untracked, the document does not hold up a PAUSE; left staged, it still does. In both cases a later unit commit can still pick it up.
- **A branch ref still locked when the fix runs.** The document is put back, but the commit of the review files is refused as well, so `needs_review.md` and the review files stay staged and still hold up a PAUSE. The list's own commit is refused then too, and the list stays staged. The document itself is clean: the refused call had already staged its restored content.

**Proof.** The gap in the instruction file and its two results were confirmed by reading the files named above; no docs phase was run. The fix's sequence was executed: `bash scripts/scratch-run.sh harness-runs/scratch/skeptic_put_back_probe_2.py` ran the shipped `commit-on-branch.sh` in throwaway repositories, each an ordinary checkout and neither a run copy nor a remote job. Except in the third case, it first made the document commit fail twice on a locked branch ref. It then ran the steps below, with no `git add`, and the list commit, `--artifact docs-targets`. Writing `HEAD`'s content back after a ref lock left `MM docs/a.md`; the step 2 call that names the document cleared it:

| Case | Whole-tree `git status --porcelain` afterwards |
|---|---|
| Lock gone, `needs_review.md` already in `HEAD` | no output |
| Lock gone, `needs_review.md` new | no output |
| Document changed by a writer that ended in `error`, no review yet | no output; the step 2 commit exited 3 |
| Lock still held | the list, `needs_review.md` and the review file staged; the document clean |
| Document new to the branch, lock gone, not named in step 2 | `A  docs/a.md` |

In the three cases that end with no output, the commits hold only the list and the review files, never the document.

That the calls are open to an unattended run was confirmed by reading:

- `cli/templates/claude/settings.autonomous.json` allows "Bash(git status:*)" and "Bash(git show:*)", and its `Edit` allow entries cover files in the run copy.
- The commit is the same wrapper call the docs phase already issues for each document. `docs/sandbox-verification.md` row CS6 records that call landing a commit in a job-shaped session on macOS, where a raw `git add` was refused. That is why the fix stages nothing itself.

`git stash push` is not a usable route, although the profile allows "Bash(git stash:*)". The sandbox is a second layer, and it write-denies the run copy's `.git/HEAD`, `.git/refs/heads` and `.git/packed-refs`, so the call is expected to be refused there (`cli/src/generators/writeProtection.ts` module header; `docs/sandbox-record.md` → "Ref-moving git calls in a run copy are refused, by design."). Both sources call that refusal derived, not measured.

**Fix:** edit only `plugin/instructions/docs_phase_instructions.md`. Add this at the end of `## Commit mechanics`:

```markdown
**Put a skipped update back.** Before you commit `<list>` with an entry newly marked `[-]` for a writer's `error` route or a refused document commit:

1. Run `git status --porcelain -- <output_path>`. If it prints a line, run `git show HEAD:<output_path>`:
   - It succeeds → write its whole output back to the file with the `Write` tool, byte for byte. Where you cannot read the whole output, leave the file as it is.
   - It fails → the file is new: leave it as it is.
2. Commit `<state_dir>/docs_catalog/needs_review.md` and `<state_dir>/docs_catalog/reviews/<slug>/` as this section states, subject `docs: reviews of <slug>`. Name `<output_path>` in the same call only where step 1 wrote `HEAD`'s content back: naming it in any other case commits the skipped document. Exit 3 is normal. Log any other refusal and go on.
3. Run `git status --porcelain -- <output_path> <state_dir>/docs_catalog/needs_review.md <state_dir>/docs_catalog/reviews/<slug>/`, log every path it prints, and go on.
```

These steps cover step 2's **Write** and **Commit + push** bullets and step 3's `error` route, so those need no edit. `needs_review.md` is committed, not put back, because a copy new to the branch has no committed content to return to and would stay staged. Its lines for the skipped update keep the open findings on record beside their review files.
