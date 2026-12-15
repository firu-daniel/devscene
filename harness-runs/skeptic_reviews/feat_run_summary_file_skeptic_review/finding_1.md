### 1. Commit-point entry 20 gains a rationale clause its reader does not act on

**File:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` (`## Autonomous-fork commit points — the clean-tree invariant (single source of truth)`, entry `20. **The run reports record**`): "which is why step 1 runs before the summary is written"
**Class:** Broken contract
**Failure:** If the autonomous task orchestrator loads `plan_orchestration_instructions_autonomous.md`, then it reads "which is why step 1 runs before the summary is written", which changes nothing it does.

This branch added entry 20 to the commit-point list. Its last sentence ends with a rationale clause:

> **Best-effort and never a gate**: exit 3 is normal, any other exit is logged, and a record a refusal left uncommitted is carried by the next `run-reports` call, which is why step 1 runs before the summary is written.

The orchestrator does not learn the order of Override L's steps from this clause. `## Override L — the run summary file (autonomous fork only)` already fixes it as numbered steps: step 1 (`--artifact run-reports --push`) comes before step 2 (`bash <scripts_dir>/run-summary.sh write <branch>`). The clause only explains why that order was chosen, so the reader does the same thing with or without it. That makes it a **Prose volume** addition to an instruction file: text beyond what the reader must do, the facts it needs to do that, and the edge cases (`.claude/context/plugin.md` → `## Writing agent prose`: "Drop rationale the agent does not act on."). The code review's Finding 3 removed the same kind of clause from the two reviewer definitions. It did not cover this file.

The rest of the sentence stays. The exit-3 rule, the logging rule and the carried-over record are edge cases the orchestrator acts on.

Confirmed by reading only: the entry's text, and Override L's numbered steps 1 and 2 in the same file. A `grep -rn 'which is why step 1'` over the checkout, excluding `harness-runs/`, finds the clause in this one line only, so no test or other file quotes it.

**Fix:**

In `plugin/instructions/plan_orchestration_instructions_autonomous.md`, entry `20. **The run reports record**`, replace:

```
and a record a refusal left uncommitted is carried by the next `run-reports` call, which is why step 1 runs before the summary is written.
```

with:

```
and a record a refusal left uncommitted is carried by the next `run-reports` call.
```

Change nothing else in the entry. This file is covered by the `plugin/**/*.md` tree guards. The fix removes a clause that no test quotes, so it needs no test edit and owes no test run here. The full suite runs in the Run gates phase.
