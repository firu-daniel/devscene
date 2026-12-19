### 1. The observations file states two of its rules twice

**File:** `plugin/instructions/improvement_observations_instructions.md`
- `## Where it runs & the non-blocking rule` — "- **Best-effort — never a gate.** Log any failure and go on to the D.2 Done summary"
- `## Optimization observations — trip-wires, not reflection` — "These entries do not count towards the cap of 5. Write at most one per trip-wire."

**Class:** Broken contract
**Failure:** If the orchestrator of an unattended run loads `improvement_observations_instructions.md` at Phase D, then it reads "**Best-effort — never a gate.** Log any failure and go on to the D.2 Done summary, after the revert, re-stage and report duties `## Commit mechanics` names." and "These entries do not count towards the cap of 5.", which change nothing it does, because rules 4 and 3 of the same file already say both.

This branch rewrote both sentences, and each now repeats a rule in `## What the orchestrator may log — rules`:

- Rule 4: "**Never a gate.** Log any failure of this step and go on to the D.2 Done summary, after the revert, re-stage and report duties `## Commit mechanics` names."
- Rule 3: "Trip-wire entries, worked out at Phase D, do not count."

`.claude/context/plugin.md` → `## Writing agent prose` says *"Each rule is stated once."* The task files that made these edits name no reader who needs the second copy.

The copies to keep are rules 3 and 4. Two start commands read that section alone at session start, a fork cites rule 3 by its number, and the rule numbers must not change.

**Fix:**

- [ ] In `## Where it runs & the non-blocking rule`, delete this whole bullet. Leave the heading as it is, because the two start commands cite it:

  ```markdown
  - **Best-effort — never a gate.** Log any failure and go on to the D.2 Done summary, after the revert, re-stage and report duties `## Commit mechanics` names.
  ```

- [ ] In `## Optimization observations — trip-wires, not reflection`, replace the closing line

  ```markdown
  These entries do not count towards the cap of 5. Write at most one per trip-wire.
  ```

  with

  ```markdown
  Write at most one entry per trip-wire.
  ```

Change nothing else. The two other sentences on the cap stay: they cover gate-run entries and dispositioned units, which rule 3 does not name.
