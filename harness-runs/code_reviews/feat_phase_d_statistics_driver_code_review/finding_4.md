### 4. The docs phase's list of endings leaves out a survey that finds nothing to write

**File:** `plugin/instructions/docs_phase_instructions.md` (`## Where it runs & the non-blocking rule` → **Ledger.**) — "on every ending: docs committed, auto-skipped, or failed and logged."

The bullet says to flip the entry "on every ending" and then lists three. `## Loop` step 1 has a fourth: an `outcome` of `targets_none` logs the reason and ends the phase, with nothing committed, nothing auto-skipped and nothing failed. The ledger template's own wording for `Dd` covers it: "docs committed, nothing to write, or failed with the cause logged" (`plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`). "On every ending" still gives the right instruction, so this is wording only.

**Fix:** use the template's terms, which cover the auto-skip and `targets_none` alike. Replace

```
on every ending: docs committed, auto-skipped, or failed and logged.
```

with

```
on every ending: docs committed, nothing to write, or failed and logged.
```
