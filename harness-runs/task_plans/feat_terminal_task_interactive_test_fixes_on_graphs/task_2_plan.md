### Task 2 — Find a finding's file through its list

**Goal:** Let the loop that implements tasks and fixes findings take a unit's detail file from the pointer in its index. The merged list of a failed round numbers its findings afresh, so Finding 2 can point at `finding_t3_1.md`, and no name can be derived from the number.

**Where this task stops.** No row uses the new field yet; Task 3 declares the first one.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/finding_files.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/test_findings.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py`
- `devscene-flow-host/tests/test_finding_files.py` (new)
- `devscene-flow-host/tests/test_test_findings.py`
- `devscene-flow-host/tests/test_loop_prompts.py`

**Work:**

- [ ] `records/finding_files.py` is the one owner of how a finding's pointer resolves to its file, and its docstring says so. Today `host/test_findings.py` → `_pointed_file` and its `_POINTER` pattern do this work; both move here.
  - `pointer_target(line: str) -> str | None` answers the target of a pointer line, `→ [<label>](<target>)`.
  - `pointed_file(repo_root: Path, index: str, target: str) -> str | None` answers the repo-relative file that a target in the repo-relative `index` means, or `None`. The target is tried from the parent of the index's folder, so that it starts with the folder's own name, then from the folder itself, then from the repository root. It must be a file inside that folder, which is the one that holds a `qa_review_<n>.md`.
  - `read_finding_file(repo_root: Path, index: str, finding: str) -> str` answers the repo-relative detail file of the entry `finding`. It reads the lines after the first `### <finding>. ` heading up to the next `## ` or `### ` line. First it looks there for what the review kinds of `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_detail_file` find: the first `.md` path that follows the index's folder, written from the repository root or from the folder's own name. The commit wrapper reads a finding's recorded cause from that file, so the two must agree. Only when there is none does it take the target of the first line that is not blank, which covers the bare form `(finding_t2_2.md)`. Either way `pointed_file` resolves it.
  - Unlike the bash reader it never guesses `finding_<K>.md`. No heading, no pointer, a path that leaves the folder and a path that is no file are each a `RecordError` naming the index and the finding, as are an absent index and one that is not UTF-8.
- [ ] `host/test_findings.py`: `read_test_findings` resolves through `pointer_target` and `pointed_file`, and its present refusals keep their exact messages.
  - `merged_index_text` writes every pointer line from the resolved file, as `→ [<file name>](<folder name>/<path below the folder>)`, whatever form the tester used, so that `ucl_detail_file` finds each one. `TestFinding.pointer` then has no reader and goes.
  - A file whose path below the folder `ucl_detail_file` could not read back (a character outside `A-Za-z0-9._/-`, a `..`, or an ending other than `.md`) is one new `RecordError` of `read_test_findings`, so that the tester's return is refused before the round is merged.
  - In the module's rule, an entry's text is still carried over byte for byte and its pointer line no longer is; the rule on a pointer's target cites the new module.
- [ ] `entry_loop.py`: `LoopRow` gains `detail_in_index: bool = False`, documented in its docstring: with `True` the unit's detail file is the one its index points at, and `detail_file` is `""`.
- [ ] `loop_prompts.py`: `LoopUnit` gains `detail_file: str`, which `loop_unit` fills, from `read_finding_file` for a row with `detail_in_index` and from the row's template otherwise. `LoopPromptBuilder` takes the prompt's `<detail_file>` from there. Because `EntryLoopExecutor.run` resolves the unit before it dispatches, a pointer that cannot be read is `Failed("agent", <the RecordError's message>)` with no agent out, as an unreadable heading is today. State this in the module's rule.
- [ ] Tests:
  - `test_finding_files.py`: `read_finding_file` with a pointer from the repository root, as a session's own list has it, with one from the folder's own name, and with the bare form; one case per refusal with its exact message.
  - `test_test_findings.py`: in `_MERGED`, Finding 1's pointer is `→ [finding_t2_2.md](feat_x_qa_review_2/finding_t2_2.md)`; `read_finding_file` over the merged index, once written, answers the right file for each of its five findings; the expected `TestFinding`s lose `pointer`; one case for the new refusal; the docstring's rule on the pointer line follows the module's.
  - `test_loop_prompts.py`: with `detail_in_index`, the implementer's prompt names the file the index points at, and a pointer to a missing file is the failure above with nothing dispatched. The existing rows' prompts stay byte-identical.

**Verification:**

- The three test files pass.
- No existing `LoopRow` sets `detail_in_index`.
- `git grep -nE "_pointed_file|finding\.pointer" -- devscene-flow-host` prints nothing.
