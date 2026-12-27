### 1. `docs/cli.md` says a refused skip of `R5d` is committed again, but the round asks about the phase again

**File:** `docs/cli.md` (§5, **A user-review round typed in a terminal**, the list under *During the documentation phase*) — "A commit of the ledger that failed, with `R5d` ticked or marked skipped."

The bullet reads: "A commit of the ledger that failed, with `R5d` ticked or marked skipped. Fix the cause, then answer. The round commits the ledger again, and writes no document again." This holds for a refused tick. It does not hold when the refused commit was the one that marks `R5d` skipped.

**Runtime symptom.** The user turned `phases.docs` off in the middle of the round and answered that question. The commit that marks `R5d` skipped is refused, and the round asks about the failed call. The user fixes the cause and answers. The round does not commit the skip: it asks once more whether the documentation phase was meant to be off. Only the answer to that third question skips `R5d`.

**Why it is reachable.**
- `devscene-flow-host/src/devscene_flow_host/host/docs_phase_off.py` (`_settle`) counts the first answer as used once the entry is marked, whether or not the commit lands, so that pair is archived.
- The next `run` takes the uncommitted `[-]` back to `[ ]`: `host/engine_run.py` (`_run_start`) calls `reopen_uncommitted_tick` with `_FIXES_AND_LATER_ENTRIES`, which holds `R5d`, and its default marks include `[-]`.
- `_settle` then finds no skipped entry. The pair left on disk answers the failed call, whose title is not `PHASE_OFF_TITLE`, so it returns `PHASE_OFF_OUTCOME` and the row asks again.

The matching bullet for a task run, which names `Dd`, is not affected: a task run's start does not reopen `Dd`.

**Proof.** A probe over the suites' planted round (`test_terminal_review_docs_interruptions.py` → `_planted`, `_turn_off_and_commit`, and `refuse_commit_of("ledger-flip-R5d", times=1)`), run with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_refused_skip.py`, gave the same questions on both routes:

| Drive | Question it ended with | `R5d` on disk |
|---|---|---|
| 1 | `The docs phase was found off at switched_off` | `[ ]` |
| 2 | `A call failed at switched_off (settle_docs_phase_off)` | `[-]`, not committed |
| 3 | `The docs phase was found off at switched_off` | `[ ]` |
| 4 | none: `R5d` committed as skipped | `[-]` |

A headless round does the same, and the task prompt leaves headless runs unchanged and gives a typed answer "the effect it has in a headless round". So the sentence changes, not the code.

This is a Should Fix: the remedy the bullet gives still works, and the extra question says what to do.

**Fix:** in `docs/cli.md`, replace that one bullet (the one that names `R5d`, not the one that names `Dd`) with:

```markdown
    - A commit of the ledger that failed, with `R5d` ticked or marked skipped. Fix the cause, then answer. With `R5d` ticked, the round commits the ledger again. With `R5d` marked skipped, it first asks again whether the phase was meant to be off; answer as before, and it then goes by the value of `phases.docs`. No committed document is written again.
```

Keep the bullet's indentation. Change no code and no test.
