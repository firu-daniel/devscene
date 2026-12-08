### Task 6 — One reader for a meta-reviewed generator's returns: `returned`, or `PASS` / `FAIL` with questions

**Goal:** `EntryLoopExecutor` reads the skeptic's returns through the same reader that reads `branch-reviewer`'s, parameterised by the generator, so the skeptic row needs no second reader.

**Why the two readers in `host/loop_prompts.py` do not fit today.**
- `EntryLoopExecutor._writer` serves every generator with a `meta`, but accepts only `branch-reviewer`'s `returned` with `index_path`.
- `_generate` serves `PASS` / `FAIL`, but only on a generator with no `meta`, has no questions route, and takes the index from `Completed.detail`, which is the return's `findings_file` (`host/session_stream.py` → `DETAIL_FIELD`).
- `skeptic-reviewer` returns `PASS` or `FAIL`, either with an optional `questions` array, and names its index as `index_path` (with `must_fix_count`) on `FAIL` only (`plugin/schemas/skeptic-reviewer.return.json`; `plugin/agents/skeptic-reviewer.md` → `### Return fields`). Its `FAIL` carries no `findings_file`, so `detail` is `None`: the index is read from the return document, as `_writer` reads `index_path` (`harness-runs/lessons.md` → *"Before code consumes a field of another component's type, read how that type's existing consumers use it"*).

**The design.** A new `ReviewGenerator` field, `verdicts: bool = False`: `True` when a meta-reviewed generator's reviewer returns `PASS` / `FAIL` rather than `returned`. `_writer` stays the one reader for every generator with a `meta`; `verdicts` selects how it reads. `_generate`, for the no-`meta` rows `A1.5` and `A2`, is unchanged. A new outcome constant `PASS_QUESTIONS_OUTCOME: Final = "pass_questions"` in `host/entry_loop.py`, beside `QUESTIONS_OUTCOME`, is the graph's outcome for questions on a `PASS` that wrote no index (Task 1's graph routes it to `<review_ask>`; `QUESTIONS_OUTCOME` goes to `commit_questions`, which fails `no <index> to commit` without an index).

**The reader on a `verdicts` generator, at `generate`, `answer` and `revise`** — with `<index>` the rendered `row.index`, `<agent>` the dispatch's agent, and `questions` the return document's string items of `questions` (absent or not a list is none):
- A non-`Completed` result passes through. After any `Completed`, the questions are recorded in `ReviewMemory` (an empty tuple when none), as `_writer` records them today.
- `FAIL`: a string, non-blank `index_path` in the document, else `Failed("infra", "FAIL carries no index_path")`; made repo-relative, not `<index>` → `Failed("agent", "<agent> FAIL names <named>, not <index>")`; `<index>` not a file → `Failed("agent", "<agent> FAIL named <index> but wrote no file")`. Then questions → `Completed(QUESTIONS_OUTCOME, result.detail)`, else the result.
- `PASS` at `generate` or `answer`: `<index>` a file → `Failed("agent", "<agent> PASS left <index> on disk")`. This holds whether or not git tracks it: the skeptic never removes a finding (`skeptic-reviewer.md` → **Re-dispatch with answers.**), so a `PASS` over a committed `FAIL` index is the dispatch's own failure, which escalates naming `generator.label` and whose answer reaches the next dispatch. Otherwise questions → `Completed(PASS_QUESTIONS_OUTCOME, result.detail)`, else the result.
- `PASS` at `revise`: the core reads a re-dispatch's `PASS` back into C2.2's loop, so the index must be there for the meta-review: `<index>` not a file → `Failed("agent", "<agent> PASS at revise left no <index> to meta-review")`. Otherwise questions → `Completed(QUESTIONS_OUTCOME, …)`, else the result.
- Any other outcome passes through.
- The Pass 2 reconciliation narration stays on the `returned` path only.

**Where this task stops.** The constant, the field and the reader, with their unit tests. These belong to other tasks; do not edit their files:
- the row that sets `verdicts=True`: Task 8 (`host/loop_rows.py`);
- the graph that routes `pass_questions`: Task 1; the canonical block: Task 7;
- the park `act_on_loop_exit` writes on `<review_ask>`, which already handles an interrupt at any node and is unchanged.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py` — `PASS_QUESTIONS_OUTCOME`, `ReviewGenerator.verdicts`, the class docstring
- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` — `EntryLoopExecutor._writer` and the module docstring's reader bullets
- `devscene-flow-host/tests/test_loop_prompts.py`

**Work:**

- [ ] `entry_loop.py`: add `PASS_QUESTIONS_OUTCOME` after `QUESTIONS_OUTCOME`; add `verdicts: bool = False` as `ReviewGenerator`'s last field and describe it in the class docstring. `FUNCTIONS` is unchanged.
- [ ] `loop_prompts.py`: give `_writer` the `verdicts` branch exactly as **The reader on a `verdicts` generator** states, leaving the `returned` branch byte-identical in behaviour and messages. Import `PASS_QUESTIONS_OUTCOME` from `host/entry_loop.py`. Update the module docstring's `returned` bullet into one bullet for both readings, worded as above.
- [ ] `test_loop_prompts.py`: with a planted meta-reviewed `LoopRow` whose generator has `verdicts=True`, a case per clause above, each asserting the exact result: `generate` `FAIL` naming the written index; `FAIL` with questions → `questions` and the items recorded; `FAIL` with no `index_path`, naming another path, and naming an unwritten index; `PASS` with no index → `PASS`; `PASS` with questions → `pass_questions` and the items recorded; `PASS` at `answer` with the index on disk → the failure; `revise` `PASS` with the index → `PASS`, without it → the failure, with questions → `questions`. Plus one case that a `branch-reviewer` `returned` on the existing row still reads as before. Every expected value is a literal written from these rules.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_prompts.py` passes.
- `grep -n "PASS left\|PASS at revise left no" devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` finds both messages, and the `returned` branch's messages are unchanged in `git diff`.
