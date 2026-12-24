### 1. Gate 13 calls three rounds "successive" that are not

**File:** `docs/development.md` → **Gate 13 — the Python packages.**, the run-in **Why gate 13j takes longer than it did.** — "Over three successive rounds, all on 4 workers, gate 13j took longer each time."

The three rounds cited are those of `chore_run_gates_git_and_parallel_tests`, `feat_docs_catalog_driver` and `feat_driver_no_session_handoff`. They did not follow one another. Three more branches were merged between the second and the third, each with a `task_round_1` that ran gate 13j in its committed `harness-runs/run_analytics/<branch>/run-analytics.json`: `feat_docs_catalog_index_driver`, `feat_docs_catalog_run_summary` and `feat_driver_for_every_headless_run`. Over the six records in merge order, the gate did not take longer every time: the fifth is slightly shorter than the fourth. A reader who takes "successive" at its word believes in an unbroken rise that the records do not show. The rise across the three cited rounds is real, so only the word is wrong.

**Fix:** in that sentence, replace

```
Over three successive rounds, all on 4 workers, gate 13j took longer each time.
```

with

```
In three rounds, all on 4 workers, gate 13j took longer each time; other branches' rounds ran between the second and the third.
```

Edit the text in place, on its existing line, and add no line break: `docs/security-research/05-dependencies-and-supply-chain.md` cites later parts of this file by line number. Write no round's duration into the document (`harness-runs/lessons.md` → `## Evidence and measurement`).
