### 2. The supervised fix-plan hand-off still says a gate that passed first time leaves no folder

**File:** `plugin/instructions/user_review_fix_plan_writing_instructions.md` (``### `<terminal_handoff>` — Present for approval, then stop``, step 9) — "where neither exists (both gates passed first time), say nothing"

Step 9 tells the orchestrator to name the plan-gate findings folders that exist, so the user commits them with the fix plan. It then explains an absent folder this way:

> Check which of the two are present and list only those; where neither exists (both gates passed first time), say nothing — an absent folder is a normal outcome, not a defect.

That contradicts the saving rule this branch gives one owner, `plugin/instructions/review_files.md` → `## The saving rule`: a review that ran saves its file whether it passed or failed. Both gates here are plan-round gates, which write their round file on `PASS` too (`plugin/instructions/plan_review_rounds.md` → `## The round file`). The architecture gate always runs, so after convergence its folder always exists. The parity folder is absent only when `phases.parity` is `false`.

The task prompt requires the instructions that read each listed reviewer's return to state the same saving rule, and the user-review fix plan review is in its table. The sentence was missed because no pattern in the story plan's derivation entry A matches its wording.

This is a Should Fix: the step's action, checking which folders exist and listing those, still gives the right list. Only the stated reason is false, though it presents a missing architecture-gate file as normal when it would mean the gate saved nothing.

**Fix:** in step 9, replace

```
Check which of the two are present and list only those; where neither exists (both gates passed first time), say nothing — an absent folder is a normal outcome, not a defect.
```

with

```
Check which of the two are present and list only those: a gate that ran saved a file even when it passed, so only the parity folder may be absent, when `phases.parity` is `false`.
```

Do not cite `review_files.md` from this file: a new citer would also have to join that module's `## Who may cite this` roster, and the sentence does not need it.

The file is covered by the `plugin/**/*.md` entries of `devscene.config.json` → `treeGuards`.
