# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_5_plan.md` — the three rounds are called "successive", and they are not.** The bullet "Why 13j got slower" asks for text saying that gate 13j "took longer in each of three successive rounds". Three more committed records lie between the second and the third of those rounds: `feat_docs_catalog_index_driver`, `feat_docs_catalog_run_summary` and `feat_driver_for_every_headless_run`, each with a `task_round_1` in its `harness-runs/run_analytics/<branch>/run-analytics.json`. In merge order, gate 13j recorded 636, 742, 885, 954, 948 and 1,031 s, so the rise is not strict across all six (954 to 948). Write "in each of these three rounds" without "successive", or cite all six records and say that the gate took longer over the period, though not in every round. The other records support the direction. As everywhere in this task, these seconds stay out of the document.
2. **`task_1_plan.md` — a failed lookup under `check` prints more than one line.** The task says a failed lookup prints "one line on stderr". `check` starts the script again for each row and leg, and after a failed lookup no link is on `PATH`, so each of the eight children repeats the lookup and prints its own line. `scripts/typecheck.sh` runs `check` for every unit. Say that this is accepted, or have the parent tell its children that the lookup already failed. In `task_3_plan.md`, "exactly one stderr line about `git`" should then name the sub-commands it covers.
3. **`task_1_plan.md` — a signal sent to the wrapper alone may behave differently.** Today `probe` ends in `exec`, so `uv` itself receives a `TERM`. Run as a child, `uv` can outlive a `TERM` sent only to the wrapper, while the `EXIT` trap removes the link it is using. The task's "a signal ends the other commands as it does today" does not cover `probe`. State the difference as accepted, or forward the signal. Whether an `EXIT` trap alone also delays a `TERM` under macOS's Bash 3.2 was not checked in this review.

## Nice to Have
1. **`task_5_plan.md` — round 2 of `feat_driver_no_session_handoff` is left out.** The first row's command also prints `task_round_2` of that branch, with a full gate 13j. It supports the direction, so the citation can name both rounds.
