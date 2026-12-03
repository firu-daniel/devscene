### Task 3 — Read the worktree's current branch and the open clarification questions

**Goal:** Give the `records` layer the two reads the preflight needs. The first is the worktree's current branch, read as the engine command's step 3 reads it (`git branch --show-current`). The second is the top-level clarification questions that have no answer yet, each with its origin, so a park can be checked before it is written.

**Where this layer stops.** These are record readers: they return values and decide nothing (`.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`). Comparing the branch with the driver's `--branch`, and failing the run on a mismatch, is **Task 8's** (`host/engine_run.py`). Deciding that an open question raised by a setup node means "do not write another park" is **Task 7's** (`host/setup_run.py`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/worktree_branch.py` (new) — `read_current_branch`.
- `devscene-flow-host/src/devscene_flow_host/records/clarifications.py` — `OpenQuestion` and `read_open_questions`.
- `devscene-flow-host/tests/test_worktree_branch.py` (new).
- `devscene-flow-host/tests/test_clarifications.py` — new cases.

**Work:**

- [ ] `worktree_branch.py`: `read_current_branch(repo_root: Path) -> str` runs `git -C <repo_root> branch --show-current` as a fixed argument vector (follow `records/round_evidence.py`'s `_git` for the subprocess shape) and returns its trimmed stdout. Its errors:
  - An empty answer, a detached HEAD, raises `RecordError(f"{repo_root}: HEAD is detached; no current branch")`.
  - A non-zero exit raises `RecordError(f"{repo_root}: not a git working tree ({<first stderr line>})")`.
  - An `OSError` launching `git` propagates unchanged (`.claude/context/devscene-flow-host.md` → `## Errors`).

  The module docstring opens with *"The rule:"*, names the command's step 3 (`plugin/commands/branch-start-plan-autonomous.md` → step 3) as the reader it reads like, and lists under *"Deliberately not covered"* that comparing the branch is the caller's.
- [ ] `clarifications.py`: add a frozen `OpenQuestion(index: int, question: str, raised_by: str | None)`, with `question` repo-relative. Add `read_open_questions(repo_root, state_dir, branch) -> tuple[OpenQuestion, ...]`: every top-level `question_<n>.md`, `<n>` all digits, with **no** sibling `answer_<n>.md` regular file, in ascending numeric `<n>`. Its origin is read exactly as `read_answered_pairs` reads one, reusing `_raised_by`. A missing clarifications directory is `()`. Extend the module docstring's rule with it.
- [ ] `test_worktree_branch.py`: plant a repository under `tmp_path` with `git init -b feat_x` and one commit. Assert, with literal values:
  - the branch reads as `"feat_x"`;
  - after `git checkout --detach`, the exact detached-HEAD `RecordError` message;
  - a plain `tmp_path` subdirectory with no `.git` gives a `RecordError` whose message starts with `"<dir>: not a git working tree ("`.

  The header opens with *"The rule this file exists to enforce"*.
- [ ] `test_clarifications.py`: one case planting answered and unanswered questions with `Raised by:` lines, asserting `read_open_questions` returns only the unanswered ones, in numeric order, with their origins. Plant one case each of: an unanswered question with no `Raised by:` line (`raised_by=None`); an `answered/` subdirectory, which is never read; and a missing directory, which gives `()`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_worktree_branch.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_clarifications.py` pass.
- `records/worktree_branch.py` imports neither `graphscene` nor `host` (the `devscene-flow-host-graphscene-outside-records` contract).
