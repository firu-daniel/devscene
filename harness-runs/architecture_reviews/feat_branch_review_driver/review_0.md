# Architecture review — round 0

verdict: FAIL
review_mode: full

Reviewed the index's `## Context` and all 22 task files against `.claude/context/conventions.md`, `.claude/context/cli.md`, `.claude/context/plugin.md`, `.claude/context/devscene-flow-host.md`, `.claude/context/graphscene.md` and `.claude/context/docs-retrieval.md`. I checked these against the tree:
- Every target lands in the layer its `_(layer: …)_` tag names.
- Every new import points down. `records/git_tracked.py` and `records/review_park.py` import only `records`. `host/stale_review.py`, `host/loop_exits.py`, `host/loop_run.py`, `host/engine_run.py` and `host/loop_prompts.py` import `records` and other `host` modules. Nothing in `records` imports `graphscene`.
- `host/loop_rows.py` keeps to its two imports.
- A git reader in `records` has precedent (`records/worktree_status.py`, `records/worktree_branch.py`, `records/round_evidence.py`), and no existing module already runs `ls-files` or `show HEAD:`.
- The new-graph and new-engine-row accompanying sets are owned: Tasks 1, 7, 9, 16 and 19, and `engine_run.py` → `_ROW_RUNNERS` already covers every `LOOP_ROWS` flow.
- No `**Verification:**` bullet asks for a forbidden test run.

## Must Fix
1. **`task_6_plan.md` — `records/review_park.py` is a record reader with no `RecordError` shape and no `RecordError` case** — `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A record reader*.
   `review_park_pairs` reads every `question_<n>.md` under `<state_dir>/clarifications/<branch>/` and its `answered/` archive as text. The task names no unreadable shape and no exception for it, and `tests/test_review_park.py`'s case list has no `RecordError` case. The record-reader row requires "a `RecordError` case per unreadable shape asserting the exact message". Its sibling reader over the same files already defines that shape: `records/clarifications.py` → `read_pair_text` raises `RecordError(f"{path}: not UTF-8 text")`. A second, unspecified read of the same files also breaks `.claude/context/conventions.md` → **Before adding a copy of anything, grep for it.**
   **Raised against:** "`review_park_pairs(repo_root, state_dir, branch, index_path)`: every complete pair at the top level and under `answered/` whose question file has a line, trailing CR stripped, equal to `REVIEW_PARK_PREFIX + index_path`."
   **Must hold:** Task 6 states how `records/review_park.py` treats a question file it cannot read as text, through the same `RecordError` shape `records/clarifications.py` already raises for those files. `tests/test_review_park.py` asserts that message exactly.
   **Class:** Broken contract
   **Failure:** If `layer-implementer` builds `records/review_park.py` and `tests/test_review_park.py` from Task 6's Work as written, then the diff has no `RecordError` case for an unreadable question file. That is the accompanying item `.claude/context/devscene-flow-host.md` requires of a record reader. The non-UTF-8 behaviour is left to whatever `Path.read_text` raises, a `UnicodeDecodeError` rather than a `RecordError`.
   **Fix:** In Task 6's `records/review_park.py` bullet, read each question file's text through `records/clarifications.py` → `read_pair_text`, so a non-UTF-8 or unreadable file is its `RecordError`. Add one case to `tests/test_review_park.py`'s list: a non-UTF-8 `question_<n>.md` beside its answer is a `RecordError` whose message is asserted literally.

2. **`task_6_plan.md` — `records/review_park.py`'s docstring is not specified as the layer's module docstring** — `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, rows *A module under `devscene-flow-host/src/devscene_flow_host/`* and *A record reader*; `## Shared code and constants` → *"A module states the rule it holds in its docstring, under "The rule:", and lists what it deliberately leaves out under "Deliberately not covered""*.
   For `records/git_tracked.py`, Task 6 specifies the rule and a *"Deliberately not covered"* list. For `records/review_park.py` it says only that the docstring names two core rules by heading. A new module owes:
   - *"The rule:"*;
   - a *"Deliberately not covered"* list;
   - as a record reader, the reader it reads as.

   That reader is the engine session's lookup, `plan_orchestration_instructions_autonomous.md` → `<park_answer_lookup>`, which Task 6's Goal quotes.
   **Raised against:** "Its docstring names the two core rules it reads as, by heading."
   **Must hold:** Task 6 requires `records/review_park.py`'s module docstring to carry *"The rule:"*, the reader it reads as (`<park_answer_lookup>` and **A resumed session.**), and a *"Deliberately not covered"* list.
   **Class:** Broken contract
   **Failure:** If `layer-implementer` writes `records/review_park.py`'s docstring as Task 6 specifies it, then the module lands with no *"Deliberately not covered"* list and no *"The rule:"* paragraph, both of which `.claude/context/devscene-flow-host.md` requires of every new module in the package.
   **Fix:** Replace the bullet with one requiring the docstring to open with what the module reads, then hold:
   - *"The rule:"*, naming `<park_answer_lookup>` and `## Review questions — every one parks` → **A resumed session.** as what it reads as;
   - *"Deliberately not covered:"*, listing at least deciding the drive's entry from the pairs (`host/loop_entry.py`), and delivering and consuming them (`host/loop_prompts.py`, `host/loop_answers.py`).

3. **`task_6_plan.md` — `tests/test_git_tracked.py` has no file header** — `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A test file*; `.claude/context/conventions.md` → `## The testing bar` → *"A test file opens with the rule it exists to enforce"*.
   The only header sentence in Task 6 sits under the `tests/test_review_park.py` bullet, and it puts the header on "each case" rather than on the file. The new `tests/test_git_tracked.py` has no header called out.
   **Raised against:** "Each case opens with the rule-this-file-enforces header that `.claude/context/conventions.md` → `## The testing bar` requires."
   **Must hold:** Task 6 requires each of its two new test files, `tests/test_git_tracked.py` and `tests/test_review_park.py`, to open with a module docstring stating *"The rule this file exists to enforce"*.
   **Class:** Broken contract
   **Failure:** If `layer-implementer` writes `tests/test_git_tracked.py` from its bullet in Task 6, then nothing in the plan requires the file-level *"The rule this file exists to enforce"* docstring. The suite lands without the header every test file in this layer must open with.
   **Fix:** Move the header sentence out of the `tests/test_review_park.py` bullet and make it a file-level requirement for both new suites: "Each new test file opens with the module docstring *"The rule this file exists to enforce"* that `.claude/context/conventions.md` → `## The testing bar` requires."

4. **`task_8_plan.md` — `tests/test_stale_review.py` has no file header** — `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A test file*; `.claude/context/conventions.md` → `## The testing bar`.
   Task 8 creates `tests/test_stale_review.py` and lists its five cases. It never calls out the file header the test-file row requires. Tasks 12, 17 and 18 each name it for their new suites.
   **Raised against:** "`tests/test_stale_review.py`, under `tmp_path` with a real `git init` repository and a `LoopRow` planted in the test:"
   **Must hold:** Task 8 requires `tests/test_stale_review.py` to open with the module docstring *"The rule this file exists to enforce"*.
   **Class:** Broken contract
   **Failure:** If `layer-implementer` writes `tests/test_stale_review.py` from Task 8's Work, then the plan requires no *"The rule this file exists to enforce"* docstring. The new suite lands without the header `.claude/context/devscene-flow-host.md` requires of a test file.
   **Fix:** Add to Task 8's `tests/test_stale_review.py` bullet: "It opens with the module docstring *"The rule this file exists to enforce"*, stating the removal rule above."

## Should Fix
- **`task_5_plan.md` — the configuration key's condensed copy moves before its schema description.**
  - **The rule:** `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` item 1 orders a configuration key's four places with the schema first, then `cli/src/config/model.ts`.
  - **What the plan does:** Task 5 rewrites the model's doc comment, *"the schema's description condensed to one line"*. Task 21 changes `schemas/devscene.config.schema.json`'s description at the end of the ship order. Between the two commits the condensed copy states more than its source.
  - **Why it is not a Must Fix:** this is a description, not a change to the key's shape, so no reader breaks.
  - **Fix:** either move the `model.ts` doc-comment edit into Task 21 beside the schema edit, or record in Task 5 why it lands first.
