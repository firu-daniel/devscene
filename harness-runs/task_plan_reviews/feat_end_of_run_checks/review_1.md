# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_6_plan.md` — the fixture ignores none of the files the harness ignores.** `observed_run.py` plants no `.gitignore`, so `harness-runs/.flow_walker_state/` and `harness-runs/clarifications/` count as committable there. A question that quotes the check's output holds the home path, so the planted check keeps failing on the question file after the tree is repaired, and the step's own record file is committed as part of a fix. Say that a run with checks configured also plants the ignore rules `init` writes for those two directories. The same holds for the repositories `test_end_of_run_step.py` builds in `task_5_plan.md`.
2. **`task_5_plan.md` — which workflow files are put back is ambiguous.** "put such a path back to its bytes at `HEAD`" can be read as every changed file under `.github/workflows/`, including one already uncommitted before the fix. Limit it to the fix's files, the paths whose fingerprint differs from the record's. Say also what happens to a workflow edit the owner left uncommitted after a park: as written it is reverted at the start of the next drive, so the question should warn that an uncommitted one is lost.
3. **`task_8_plan.md` — "`bash -n` accepts each of the four scripts" cannot be run as a command of its own.** An unattended run refuses a free-standing `bash -n` (`docs/development.md` → **Why a gate, and not a `bash -n` by hand.**), and this review's own call was refused the same way. The unit's `bash scripts/typecheck.sh` parses every shell script with `bash -n`, so name that run as the evidence instead.
4. **`task_5_plan.md` — a file that selects a filter driver can park without a way out.** The commit wrapper refuses such a path, so the step parks with the commit question. If the owner then commits it by hand through a filter that stores other bytes, as Git LFS does, the raw bytes on disk still differ from `HEAD` and from the record, so the next drive finds the path again and parks again. This was found by reading `commit-on-branch.sh` (**NO FILTER DRIVER RUNS**) and Task 3's fingerprint rule, not by running it. State how that park ends, or that the step does not support such a path.

## Nice to Have
1. **`task_4_plan.md`, `task_5_plan.md`, `task_6_plan.md`** — `run_script` and `run_end_of_run_step` are coroutines (the first handles `asyncio.CancelledError`), but their signatures are written without `async` on both sides.
2. **`task_5_plan.md`** — "After a landed commit, `passed` clears the record" does not say that `passed` also clears a record when there was nothing to commit, which is the state its own test "a commit landed but its record not cleared" starts from.
