### Task 7 — A review generator with a meta-review and a question park: the loop's functions and boundary

**Goal:** Teach the per-entry loop's host side about a generator that is two agents, `branch-reviewer` then `review-plan-reviewer`, and whose questions park the run. This task adds the row parameters, the node, counter, binding and outcome names, the two new function nodes, the widened `commit_review`, and the stopping points.

**Depends on:** Task 4, for `commit_points.commit_review_file(…, plan=, flip=str | None, extra=None)` and for `Bm` being flippable through `flip_ledger_entry`.

**The settled behaviour this file implements.**
- Phase B always writes an index, and the meta-review loop runs before any review commit.
- After the meta `PASS`, `commit_review` commits the index with B.3's call carrying the generating entry's tick: `commit_review_file(plan=<index>, extra=<meta folder>, flip="Bg")`, stating the meta-review folder because the wrapper cannot derive it.
- `meta_flip` then ticks `Bm` alone, as a `ledger-flip` commit.
- Before a review-question park, `commit_questions` makes the same call with no tick (`flip=None`), so `Bg` stays `[ ]`. Exit 3 — nothing new to commit — is no stop.
- The work and its tick land in one commit. Every new function keeps GraphScene's function-node contract: one effect, checked before it acts, safe to run again (`.claude/context/devscene-flow-host.md` → `## Errors`).

**Names this task defines, used by Tasks 1, 9–18.** In `host/entry_loop.py`:
- nodes: `ANSWER_NODE = "answer"`, `REVISE_NODE = "revise"`, `META_NODE = "meta"`, `META_FLIP_NODE = "meta_flip"`;
- `META_COUNTER = "meta"` and `REVIEW_ASK_BINDING = "<review_ask>"`;
- outcomes: `RETURNED_OUTCOME = "returned"`, `QUESTIONS_OUTCOME = "questions"`;
- functions: `COMMIT_QUESTIONS = "commit_questions"`, `FLIP_META_ENTRY = "flip_meta_entry"`.

**Where this task stops.** These belong to later tasks:
- the dispatches' prompts and the reading of the reviewers' returns: Task 10 (`host/loop_prompts.py`);
- where a drive enters: Task 11;
- writing the park: Task 14;
- the graph: Tasks 1 and 9;
- the row itself, `CODE_REVIEW_ROW`: Task 15.

Existing rows keep their behaviour byte for byte: every new field defaults so that `PARITY_ROW` and `ARCHITECTURE_ROW` are unchanged.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`
- `devscene-flow-host/tests/test_entry_loop.py`

**Work:**

- [ ] Add a frozen `MetaReview(agent: str, step: str, entry: str, folder: str, tokens: tuple[tuple[str, str], ...])`:
  - `entry` is the meta-review's ledger entry;
  - `folder` is the `loop_path` template of the folder its findings files go in;
  - `tokens` pairs each `## Setup` placeholder its dispatch block names with its template, as `ReviewGenerator.tokens` does.

  `ReviewGenerator` gains four fields, all defaulted:
  - `phase: str = ""` — the heartbeat's phase field, `""` meaning `LoopRow.row`;
  - `meta: MetaReview | None = None`;
  - `questions_origin: str | None = None` — the origin a question park opens with, `None` when the reviewer's questions never park;
  - `review_noun: str = ""` — the noun the revision and answer prompts name the index by, for example `code-review`.

  Add the names above. Add `review_findings_dir(index: str) -> str` — the rendered index less its `.md`, plus `/` — the folder the wrapper derives from `--plan`.
- [ ] `FUNCTIONS` gains `COMMIT_QUESTIONS: COMMITTED_OUTCOME` and `FLIP_META_ENTRY: COMMITTED_OUTCOME`. `commit_review` on a generator with `meta` passes `extra=loop_path(meta.folder, …)`; with no `meta` it is unchanged. Add `commit_questions`:
  - `Failed("agent", "commit_questions at '<node>': row <row> has no question park")` unless the generator has `questions_origin`;
  - `Failed("agent", "commit_questions at '<node>': no <index> to commit")` when the index is not a file;
  - otherwise `commit_review_file(plan=<index>, extra=<meta folder or None>, flip=None)`, mapped by `commit_outcome(landed_wrong_reason(result, flip=None))`;
  - a `committed` outcome first calls `on_committed(generator.label)`, then narrates `<row>: <label> committed before its questions park: <sha> <subject>`, with `<sha>` `not reported` when none was printed.
- [ ] Add `flip_meta_entry`:
  - `Failed("agent", "flip_meta_entry at '<node>': row <row> has no meta-review")` on a generator with no `meta`;
  - `Failed("agent", "flip_meta_entry at '<node>': <review_entry> is still [ ]")` while the ledger marks `generator.review_entry` open or has no line for it, since `Bm` never ticks ahead of `Bg`;
  - otherwise it ticks `meta.entry` through the existing `_flip`, with no `on_committed` label. It narrates `<row>: ledger entry <entry> ticked: …` as `flip_row_entry` does.
- [ ] `UnitBoundary.seconds`: a pending set of exactly one `Dispatch` at `GENERATE_NODE` or `ANSWER_NODE` is a stopping point. It needs `DISPATCH_SECONDS * 2 + CALL_SECONDS` for a generator with `meta` — the writer then the meta-review — and today's `DISPATCH_SECONDS + CALL_SECONDS` otherwise. Restate the module docstring's rule bullets for every change in this task, in its existing voice.
- [ ] `tests/test_entry_loop.py`, with a `LoopRow` planted in the test carrying a generator with `meta` and `questions_origin`, and a fake wrapper as the existing `commit_review` cases plant one. Cases:
  - `commit_review`'s argument vector carries `--extra <folder> --flip Bg`;
  - `commit_questions`' carries `--extra` and no `--flip`, its exit 3 is `committed`, and its refusals' exact texts;
  - `flip_meta_entry` refuses while `Bg` is `[ ]` and ticks `Bm` once `Bg` is `[x]`;
  - the boundary seconds at `answer` and at `generate` for a meta row;
  - `PARITY_ROW`'s `commit_review` vector carries no `--extra`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop.py` passes.
- The existing `commit_review`, `flip_review_entry` and `flip_row_entry` cases pass unchanged.

**Deviations from plan:**
- **Assumption:** `flip_meta_entry` refuses only on an open `[ ]` mark or no ledger line for `generator.review_entry`, as the plan states; a `[-]` (skipped) mark counts as resolved, as `open_unit` reads `RESOLVED_VALUES`. Reversible: one comparison in `_flip_meta_entry`.
- The test file's fake wrapper gained a branch answering a `--unit review_plan_file` call with no `--flip` (the return block less `ledger_flipped:`), needed by the `commit_questions` cases; every existing call path is unchanged.
