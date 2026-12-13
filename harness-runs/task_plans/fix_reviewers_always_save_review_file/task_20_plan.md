### Task 20 — Read a reviewer's return against the index it saved

**Goal:** `EntryLoopExecutor` accepts a `PASS` with a saved index, accepts a `FAIL` with no Must Fix, and decides from the index's readiness entries, never from the file's existence, whether there is something to fix.

**Depends on:** Task 2 — the graphs route `PASS` and `FAIL` at `generate` to declared nodes and have no `pass_questions` outcome. Tasks 7, 8, 9 and 10 — `findings_file` (architecture, parity, meta-review) and `index_path` (skeptic) are on `PASS` and `FAIL`; `must_fix_count` may be `0`.

**The index shape.** An index with no finding has the `## Phase 2 Readiness — Ordered Fix List` heading and no entry; `records/readiness.py` → `read_readiness` already reads it as `()`, and raises `RecordError` for a file with no such heading.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py`
- `devscene-flow-host/tests/test_loop_prompts.py`

**Work:**

- [ ] One helper for the saved-index checks, used by `_generate` (the path is `result.detail`, the field `findings_file`) and `_verdict` (the path is the document's `index_path`), for `PASS` and `FAIL` alike, with today's messages: blank path `Failed("infra", "<outcome> carries no <field>")`; another path `Failed("agent", "<agent> <outcome> names <named>, not <index>")`; no file `Failed("agent", "<agent> <outcome> named <index> but wrote no file")`. It replaces the `PASS left <index> on disk` and `PASS at revise left no <index> to meta-review` failures. `returned` keeps its own checks unchanged.
- [ ] Then the entries, at `generate` and `answer`, read through `read_readiness` (a `RecordError` is `Failed("agent", <its message>)`):
  - `FAIL` over an index with no entry is `Failed("infra", "<agent> FAIL, but <index> lists no finding")`, so the reviewer is dispatched again a bounded number of times, as `review_files.md` → `## Reading a saved review` treats it;
  - `PASS` over an index with an entry is `Completed("FAIL", <detail>)`, after narrating `<phase>: <agent> returned PASS over <index>, which lists a finding; read as FAIL`, `<phase>` as the heartbeat spells it.

  `revise` takes neither check: both of its verdicts go to `meta`. The `is_tracked` read and its import go: what git tracks no longer decides.
- [ ] On a `verdicts` row, questions make any accepted return `Completed("questions", <detail>)` before the entry checks, at `generate`, `answer` and `revise`. Remove every use of `PASS_QUESTIONS_OUTCOME` here; Task 22 deletes the constant.
- [ ] `_meta`: a blank `detail` on `PASS` or `FAIL` is `Failed("infra", "<outcome> carries no findings_file")`; one naming no file on disk is `Failed("agent", "<agent> <outcome> named <path> but wrote no file")`. Only a `FAIL`'s path is recorded in `ReviewMemory`. Rewrite the module docstring's rule for these three readers.
- [ ] `test_loop_prompts.py`: update the cases whose rule changed — the five that assert `left … on disk` or `pass_questions`, the revise-without-index case, the four over a committed index, and the `FAIL` case whose planted index has no readiness heading. Add: `PASS` with a clean index passes through on both row kinds; `FAIL` with `must_fix_count` `0` over a Should Fix entry passes through; each of the two disagreements; questions on a `PASS` with a clean index give `questions`; a meta `PASS` with no path, with a missing file, and with a saved file.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_prompts.py` passes.
- `git grep -nE "left \{index\}|is_tracked|PASS_QUESTIONS" -- devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` returns no hit.
- The branch-review row's `returned` cases pass unedited.
