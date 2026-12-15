### Task 7 — Read every question file of a branch, and a file's committed bytes

**Goal:** Give the digest step its two record readers: the branch's question files with their answers, wherever they sit, and what a path holds at `HEAD` as bytes.

**How the files sit.** A park is `<stateDir>/clarifications/<branch>/question_<n>.md`, and its answer is `answer_<n>.md` in the same directory. Once a resumed run has exited, the watcher moves both into `answered/` beside them. An index is never reused across the two places. When the prompt-injection screen discards an answer, it moves the question into `answered/` with no answer beside it.

**Where this task stops.** The readers return values and decide nothing. What a missing answer means, and how a block is written, is Task 9's. The existing readers in both modules keep their behaviour.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/clarifications.py`
- `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`
- `devscene-flow-host/tests/test_clarifications.py`
- `devscene-flow-host/tests/test_git_tracked.py`

**Work:**

- [ ] **The question files.** `read_question_files(repo_root, state_dir, branch) -> tuple[QuestionFile, ...]`, in ascending numeric index, over the top level and `answered/` together. `QuestionFile` is a frozen dataclass: `index: int`, `question: str` and `answer: str | None`, both repo-relative paths; `text: str` and `answer_text: str | None`; `raised_by: str | None`, read as the other readers read it. An answer counts only when it is a regular file beside its question. A missing directory yields `()`.
- [ ] **Bytes that are not UTF-8.** This reader decodes with `surrogateescape`, so such a file is kept byte for byte instead of failing the whole digest. The other readers still raise `RecordError` for it.
- [ ] **One index in both places.** The channel forbids it. The top-level file is taken, so an index never yields two entries. State it in the docstring.
- [ ] **The committed bytes.** `committed_bytes(repo_root, rel) -> bytes | None` in `git_tracked.py`: what `HEAD` holds, `None` when it holds no such path. `committed_text` is built on it and keeps its result and its messages.
- [ ] **The docstrings and tests.** The module docstring of `clarifications.py` says that this reader opens answer files, so only the Phase D step calls it. Tests: numeric order across both directories; a pair at the top level, a pair archived, and an archived question with no answer; a non-UTF-8 answer that round-trips to the same bytes; a name that is not all digits left out; a missing directory; `committed_bytes` for a tracked file, a non-UTF-8 one and an untracked one.

**Verification:**

- `tests/test_clarifications.py` and `tests/test_git_tracked.py` pass.

**Deviations from plan:**

- **Assumption:** a `question_<n>.md` that is not a regular file is left out of `read_question_files`, where `read_answered_pairs` and `read_open_questions` keep it with no origin: `QuestionFile.text` is a required `str` and such an entry has no text. Reversible: one condition in a reader nothing calls yet.
