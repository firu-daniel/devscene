### Task 6 — Read what git tracks and a review index's pending park answers

**Goal:** Two record readers the branch review row needs.
- One answers whether git tracks a path, and what a path holds at `HEAD`.
- One answers which answered review-question pairs are still pending for a review index.

"Pending" is read exactly as the core's engine session reads it (`plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` → **A resumed session.**). A pair is pending when it is complete — a `question_<n>.md` with its `answer_<n>.md` in the same directory, at the top level of `<state_dir>/clarifications/<branch>/` or under its `answered/` archive — and its question file names the index on a line `Review park: <index path>`. Its `answer_<n>.md` name must also end no path on a `Park answer consumed:` line of the index's **committed** version. Match the file name, never the path, since the watcher's archive moves pairs and `<n>` is never reused. A missing committed index names no answer file. The engine session's lookup is `plan_orchestration_instructions_autonomous.md` → `<park_answer_lookup>`: `grep -rlF --include='question_*.md' 'Review park: <index path>' <state_dir>/clarifications/<branch>/`.

**Where this task stops.** Both modules are readers in the `records` layer. They return values and decide nothing, and they never import `graphscene` (`.claude/context/devscene-flow-host.md` → `## The internal layers`). These belong to later tasks:
- deciding the drive's entry from the pending pairs: Task 11 (`host/loop_entry.py`);
- delivering them in the reviewer's prompt and consuming them: Tasks 10 and 12;
- removing an untracked index: Task 8 (`host/stale_review.py`), which calls `is_tracked`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/review_park.py` (new)
- `devscene-flow-host/tests/test_git_tracked.py` (new)
- `devscene-flow-host/tests/test_review_park.py` (new)

**Work:**

- [ ] `records/git_tracked.py`, read as `records/worktree_status.py` reads git — one fixed argument vector, no shell, `git -C <repo_root>`:
  - `is_tracked(repo_root, rel) -> bool` is true when `git ls-files -- <rel>` prints any line, so a folder counts as tracked when any file under it is.
  - `committed_text(repo_root, rel) -> str | None` is `None` when `git ls-tree --name-only HEAD -- <rel>` prints nothing. Otherwise it reads `git show HEAD:<rel>`'s stdout as **bytes**, never `text=True`, and decodes them as UTF-8. A decode failure is `RecordError(f"{repo_root / rel}: not UTF-8 text")`, raised `from None`, as `records/index_evidence.py` and `records/clarifications.py` → `read_pair_text` do. So a committed index that is not UTF-8 reaches `review_park.pending_review_answers` and its callers (Tasks 11 and 18) as the one anticipated failure `.claude/context/devscene-flow-host.md` → `## Errors` names, never as a `UnicodeDecodeError`.
  - A non-zero exit is a `RecordError` naming the command and git's first stderr line. An `OSError` launching git propagates.
  - The docstring states the rule, including both unreadable shapes `committed_text` can meet: a non-zero git exit, and committed bytes that are not UTF-8, each a `RecordError` with a one-line message naming the cause. It also states *"Deliberately not covered"*: a path outside the repository, and a `HEAD` that does not exist.
- [ ] `records/review_park.py`:
  - `REVIEW_PARK_PREFIX: Final = "Review park: "` and `PARK_ANSWER_CONSUMED_PREFIX: Final = "Park answer consumed: "`.
  - A frozen `ReviewParkPair(index: int, question: str, answer: str)` with both paths repo-relative.
  - `review_park_pairs(repo_root, state_dir, branch, index_path)`: every complete pair at the top level and under `answered/` whose question file has a line, trailing CR stripped, equal to `REVIEW_PARK_PREFIX + index_path`. Use `records/clarifications.py` → `ANSWERED_DIRECTORY` and its directory layout rather than restating them. Ascending by `<n>`.
  - Read each question file's text through `records/clarifications.py` → `read_pair_text(repo_root, rel)`, never a second `read_text`. A question file that is not UTF-8 is therefore that function's `RecordError(f"{path}: not UTF-8 text")`, `path` being `repo_root / rel`, and it propagates uncaught (`.claude/context/conventions.md` → **Before adding a copy of anything, grep for it.**).
  - `consumed_answer_names(text: str | None) -> frozenset[str]`: the basename of every comma-separated item on every line opening `PARK_ANSWER_CONSUMED_PREFIX`, each item stripped.
  - `pending_review_answers(repo_root, state_dir, branch, index_path)`: `review_park_pairs` less every pair whose `answer_<n>.md` basename is in `consumed_answer_names(committed_text(repo_root, index_path))`.
  - Its module docstring opens with what the module reads: the question and answer files under `<state_dir>/clarifications/<branch>/` and its `answered/` archive, and the committed review index. It then holds:
    - *"The rule:"* — a pair is pending exactly as stated in the Goal. It names what the rule reads as: `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `<park_answer_lookup>` and `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` → **A resumed session.**;
    - *"Deliberately not covered:"* — at least these: deciding the drive's entry from the pairs (`host/loop_entry.py`, Task 11); delivering the pairs in the reviewer's prompt and consuming them (`host/loop_prompts.py`, Task 10, and `host/loop_answers.py`, Task 12); archiving the pairs, which is the watcher's job.
- [ ] `tests/test_git_tracked.py`, under `tmp_path` with a real `git init` repository:
  - a committed file is tracked and its committed text returned;
  - an untracked file is not tracked and has no committed text;
  - a folder holding one tracked file is tracked;
  - a modified tracked file returns the committed text, not the working copy's;
  - a non-repository `repo_root` is a `RecordError`, with its message asserted;
  - a committed file holding non-UTF-8 bytes (e.g. `b"\xff\xfe"`) has `committed_text` raise `RecordError`, its message asserted literally as `f"{tmp_path / <rel>}: not UTF-8 text"`, `<rel>` being that file's repo-relative path.
- [ ] `tests/test_review_park.py`, every expected value a literal written from the rules above:
  - a top-level pair and an `answered/` pair naming the index both pending;
  - a question naming another index excluded;
  - a question with no answer excluded;
  - a pair whose answer name is on the committed index's consumed line, under a different directory, excluded;
  - a consumed line present only in the working copy, not committed, does not exclude;
  - no committed index excludes nothing;
  - ascending order;
  - a non-UTF-8 `question_<n>.md` beside its `answer_<n>.md` is a `RecordError`, its message asserted literally as `f"{tmp_path / <rel>}: not UTF-8 text"` with `<rel>` the question file's repo-relative path.
- [ ] Each of the two new test files, `tests/test_git_tracked.py` and `tests/test_review_park.py`, opens with the module docstring *"The rule this file exists to enforce"* that `.claude/context/conventions.md` → `## The testing bar` requires. It states the rule of the module it tests. This is one docstring per file, not one per case.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_git_tracked.py` and `… test tests/test_review_park.py` pass.
- Neither new module imports `graphscene` or anything under `devscene_flow_host.host`.
