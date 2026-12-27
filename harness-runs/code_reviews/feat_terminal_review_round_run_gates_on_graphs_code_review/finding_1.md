### 1. Two record readers say they read as a fork row that this branch set to `none`

**Site:**
- `devscene-flow-host/src/devscene_flow_host/records/clarifications.py`, the module docstring — "`pairs_naming` reads as the autonomous"
- `devscene-flow-host/src/devscene_flow_host/records/review_park.py`, the module docstring — "reads as the autonomous user-review fork's `<park_answer_lookup>` row does"

**Problem.** Both docstrings define their reader by the `<park_answer_lookup>` row of `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Mode contract — bindings`. On `origin/dev` that row held the `grep -rlF` command the two readers port. This branch changed the row to `none`, because the flow host now runs the gates of every autonomous round. The citation still resolves, but it now leads to a row that describes no lookup.

`.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` asks a record reader's docstring to name the bash reader it reads as, or to state that there is none and whose shape it follows. Neither docstring does that any more. `docs/instruction-files.md` already says that the lookup itself is `pairs_naming`.

Confirmed by reading both docstrings, the row on this branch and the row on `origin/dev`. No behaviour changes: this is a docstring fix only.

**Fix.**

1. In `records/clarifications.py`, replace this text

   ```
   `pairs_naming` reads as the autonomous
   user-review fork's `<park_answer_lookup>` row does
   (`plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Mode contract —
   bindings`): every `question_<n>.md` directly under the directory and under its
   ```

   with

   ```
   `pairs_naming` has no bash
   reader. It is the lookup of the pending-answer test in
   `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round`:
   every `question_<n>.md` directly under the directory and under its
   ```

   Keep the rest of the sentence, from "`answered/` archive whose bytes contain the given text", as it is.

2. In `records/review_park.py`, replace this text

   ```
   `pairs_naming_index`
   reads as the autonomous user-review fork's `<park_answer_lookup>` row does
   (`plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Mode contract —
   bindings`), through
   `records/clarifications.py` → `pairs_naming` with the index path as its text: one pair per
   ```

   with

   ```
   `pairs_naming_index`
   has no bash reader. It reads through
   `records/clarifications.py` → `pairs_naming` with the index path as its text: one pair per
   ```

   Keep the rest of the sentence, from "question path that lookup yields", as it is.

Change no code and no test.
