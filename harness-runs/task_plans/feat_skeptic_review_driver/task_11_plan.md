### Task 11 — Hold a review park's pairs only while its generating entry is open

**Goal:** Once `C2g` is `[x]`, no answered review-question pair of the skeptic row is held on a park, so a pair can be neither re-dispatched nor held at the top level forever across drives.

**Why the skeptic's `PASS` route needs this.** A review park pair is pending while no `Park answer consumed:` line of the index's **committed** version names its answer file, and a missing committed index names none (`records/review_park.py` → `pending_review_answers`). Phase B always commits an index, so its pairs stop being pending once the review lands. On the skeptic's `PASS`-with-questions route there is never an index: the pair is consumed — named on the drive's `consumed:` line, for the watcher to archive — when the `C2g` flip lands after its delivery (`host/entry_loop.py` → `flip_review_entry` calls `on_committed` with `generator.label`; `host/loop_answers.py` → `ReviewAnswers.review_committed`). But it stays *pending* for ever after. Two readers act on pending pairs:
- `host/loop_entry.py` → `decide_loop_entry` takes `StartLoop(ANSWER_NODE)` only while the generating entry is open, so a resolved `C2g` never re-dispatches the answer. Nothing changes there but its docstring.
- `host/engine_run.py` → `_held` adds every pending pair of every row with a `questions_origin` to a park's `held:` line, whatever the ledger says. A later park in any row would then name an already-consumed pair as held, and the watcher would leave it at the top level for a re-run that never comes. This is the fix.

**The rule.** In `_held`, a row's `pending_review_answers` pairs are added only while that row's `generator.review_entry` is open, or has no line, in `read_ledger_entries` — the same test `decide_loop_entry` makes before it reads the pairs. Answered escalations (`UnitAnswers.kept()`) are unchanged. For Phase B nothing changes in practice: once `Bg` is `[x]` its committed index already consumes every pair.

**Where this task stops.** These belong to other tasks; do not edit their files:
- removing an untracked index before an answer dispatch: Task 12 (`host/loop_run.py`);
- the end-to-end drive of the `PASS`-with-questions route: Task 13.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `_held` and the module docstring's `held` sentence
- `devscene-flow-host/src/devscene_flow_host/host/loop_entry.py` — docstring only
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `engine_run.py`: apply **The rule** in `_held`, reading the ledger once per call through `records/ledger.py` → `read_ledger_entries` and treating `RESOLVED_VALUES` as resolved. Reword the module docstring's `held` sentence and `EngineOutcome`'s docstring to say the review pairs are those of a row whose generating entry is still open.
- [ ] `loop_entry.py` docstring: the open-question bullet's *"An unanswered review question, raised by `<flow> questions_push`, is caught here"* also names a question raised by `<flow> generate` or `<flow> answer` — a reviewer's `PASS` carrying questions, which parks with no commit. Add that a resolved generating entry never reaches the answer entry, so a pair still pending against a missing index is never re-dispatched. No code changes.
- [ ] `test_engine_run.py`: one case over a planted branch whose clarifications hold an answered `Review park: <skeptic index>` pair, no index, and a drive that parks: with the row's generating entry `[x]` the outcome's `held` omits the pair; with it `[ ]` it includes it. Build the table and graphs as the suite's existing `_held` or park cases do, and assert literal indices.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes, the new case included.
  - **Deviations from plan:**
    - **Assumption:** `_held` reads `read_ledger_entries` only when `ledger_path` is a file, and treats a missing ledger as having no line for the generating entry (open). A setup-row park happens before the ledger exists (`test_a_missing_prompt_parks_at_the_setup_row_before_the_ledger_is_read`), where an unguarded read would raise `RecordError` on a park. Reversible: one conditional in `_held`.
