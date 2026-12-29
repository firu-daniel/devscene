### Task 2 — Find a finding's file through its list

**Goal:** Let the loop that implements tasks and fixes findings take a unit's detail file from the pointer in its index. The merged list of a failed round numbers its findings afresh, so Finding 2 can point at `finding_t3_1.md`, and no name can be derived from the number.

**Where this task stops.** No row uses the new field yet; Task 3 declares the first one.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/finding_files.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py`
- `devscene-flow-host/tests/test_finding_files.py` (new)
- `devscene-flow-host/tests/test_loop_prompts.py`

**Work:**

- [ ] `records/finding_files.py`: `read_finding_file(repo_root: Path, index: str, finding: str) -> str` answers the repo-relative detail file of the entry `finding` of the repo-relative `index`.
  - It reads as the review kinds of `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_detail_file` do, which its docstring names: the lines after the first `### <finding>. ` heading up to the next `## ` or `### ` line, and in them the first `.md` path that follows the index's folder, written in full from the repository root or from that folder's own name. The commit wrapper reads a finding's recorded cause from that same file, so the two must agree. The index's folder is the one that holds a `qa_review_<n>.md`.
  - Unlike the bash reader it never guesses `finding_<K>.md`. No heading, no such path, a path that leaves the folder and a path that is no file are each a `RecordError` naming the index and the finding, as are an absent index and one that is not UTF-8.
- [ ] `entry_loop.py`: `LoopRow` gains `detail_in_index: bool = False`, documented in its docstring: with `True` the unit's detail file is the one its index points at, and `detail_file` is `""`.
- [ ] `loop_prompts.py`: `LoopUnit` gains `detail_file: str`, which `loop_unit` fills, from `read_finding_file` for a row with `detail_in_index` and from the row's template otherwise. `LoopPromptBuilder` takes the prompt's `<detail_file>` from there. Because `EntryLoopExecutor.run` resolves the unit before it dispatches, a pointer that cannot be read is `Failed("agent", <the RecordError's message>)` with no agent out, as an unreadable heading is today. State this in the module's rule.
- [ ] `test_finding_files.py`: one case per form above, a session's own list whose pointer is written from the repository root among them, and one per refusal with its exact message.
- [ ] `test_loop_prompts.py`: with `detail_in_index`, the implementer's prompt names the file the index points at, and a pointer to a missing file is the failure above with nothing dispatched. The existing rows' prompts stay byte-identical.

**Verification:**

- The two test files pass.
- No existing `LoopRow` sets `detail_in_index`.
