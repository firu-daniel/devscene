### 2. Two reader docstrings cite the task fork for a lookup that this branch removed from it

**File:** `devscene-flow-host/src/devscene_flow_host/records/clarifications.py` (module docstring) — "`pairs_naming` reads as the autonomous fork's"; and `devscene-flow-host/src/devscene_flow_host/records/review_park.py` (module docstring) — "reads as the autonomous fork's `<park_answer_lookup>` row does"

Both docstrings say what their reader reproduces by pointing at the `<park_answer_lookup>` row of `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract`. This branch set that row to `none`. The `grep -rlF` command it held is now stated only in `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Mode contract — bindings`, as `docs/instruction-files.md` says ("The Phase G answer lookup is stated in one fork"). A reader who follows either docstring finds `none`, which contradicts what the function does.

These are docstrings, so this is not a Must Fix. Confirmed by reading both forks' rows.

**Fix:** point both at the user-review fork and its exact heading. Change no code.

In `clarifications.py`, replace

```
top level and under `answered/` together, else `0`. `pairs_naming` reads as the autonomous fork's
`<park_answer_lookup>` row does (`plugin/instructions/plan_orchestration_instructions_autonomous.md`
→ `## Mode contract`): every `question_<n>.md` directly under the directory and under its
```

with

```
top level and under `answered/` together, else `0`. `pairs_naming` reads as the autonomous
user-review fork's `<park_answer_lookup>` row does
(`plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Mode contract —
bindings`): every `question_<n>.md` directly under the directory and under its
```

In `review_park.py`, replace

```
reads as the autonomous fork's `<park_answer_lookup>` row does
(`plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract`), through
```

with

```
reads as the autonomous user-review fork's `<park_answer_lookup>` row does
(`plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Mode contract —
bindings`), through
```
