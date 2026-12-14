### Task 10 — Add the digest step's functions: write, commit and tick

**Goal:** Give the digest graph its three functions, so the step always ends with its entry ticked and never stops the run over a digest it could not write or commit.

**Depends on:**

- Task 1, the graph's functions and outcomes: `write_clarification_digest` → `written`, `nothing` or `not_written`; `commit_clarification_digest` → `committed` or `not_committed`; `tick_clarification_digest` → `committed` or `landed_wrong`.
- Task 5, `records/ledger.py` → `CLARIFICATION_DIGEST_ENTRY` (`"Dc"`), which `flip_ledger_entry` accepts.
- Task 7, `read_question_files(repo_root, state_dir, branch) -> tuple[QuestionFile, ...]` and `committed_bytes(repo_root, rel) -> bytes | None`.
- Task 8, `scrub_absolute_paths(text, *, roots=None)`.
- Task 9, `host/clarification_digest.py` → `append_blocks(existing, questions, clean) -> str`.

**The models to follow.** `host/statistics_step.py` → `StatisticsFunctions._commit` for the commit, and `host/observations_step.py` for the module's shape. The commit wrapper already has the kind `clarification-digest`, which stages `<stateDir>/clarification_digests/<branch>.md` alone.

**Where this task stops.** The walk and its park are Task 11's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/clarification_digest_step.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/atomic_file.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/observations.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_ticks.py`
- `devscene-flow-host/tests/test_clarification_digest_step.py` (new)

**Work:**

- [ ] **The shared pieces.** Move `host/observations.py` → `_replace`, the atomic file write, into `host/atomic_file.py`, and have both modules call it. `entry_ticks.py` → `PUSH_PROBLEMS` gains `Dc`: `A clarification-digest commit could not be pushed`.
- [ ] **`write_clarification_digest`.** It reads the question files and the digest on disk, both with `surrogateescape`, and writes the result of `append_blocks` when it differs. `clean` is `rewrite_machine_paths` with this run's `machine_needles`, then `scrub_absolute_paths` with the names directly under `/` as `roots`. The needles' log goes nowhere, because `Observations.start` has already logged a dropped one. It answers `written` when the file exists and differs from `committed_bytes`, so a digest an interrupted drive left uncommitted is committed too; otherwise `nothing`, creating no file or directory. Any `Exception` is one `D: the clarification digest was not written: <cause>` log line, one `silent-failure` observation and `not_written`.
- [ ] **`commit_clarification_digest`.** One `commit_artifact_retrying` call with the kind `clarification-digest`, `flip` `Dc` and the push, judged by `landed_wrong_reason`. A `CommitPointError`, `RecordError` or `OSError`, or a commit that landed wrong, is `D: the clarification digest was not committed: <cause>`, one `silent-failure` observation and `not_committed`. A tracked digest is then put back to its committed bytes, because `refresh-branch.sh` refuses a dirty tracked file; an untracked one stays. A failure to put it back is logged and changes nothing else.
- [ ] **`tick_clarification_digest`.** `tick_entry` over `Dc`, with `commit_failure` for an error, as the observations tick does. `ClarificationDigestFunctions` is the `FunctionHost`, taking the machine's home directory beside its siblings' arguments. `CLARIFICATION_DIGEST_FUNCTIONS` maps the three names to `written`, `committed` and `committed`. An unknown function is a `LookupError`. Every quoted cause is one line.
- [ ] **The tests**, with a commit wrapper stub as in `tests/test_observations_step.py`: a digest written, then written again unchanged; no question file, so no file and `nothing`; a digest already committed, `nothing`; one left uncommitted, `written`; paths under the worktree, the main checkout, the home directory and `/private` or `/tmp` gone from the file, with `/api/v1/users` kept; an unreadable or unwritable directory, skipped for root; a landed, a refused and a wrongly landed commit; a tracked digest put back and an untracked one kept; a tick that lands, one already `[x]`, and one refused; a failed push, logged and observed; the table equal to the shipped graph's `vocabulary.functions`.

**Verification:**

- `tests/test_clarification_digest_step.py` passes.
- Read off the diff: `host/observations.py` still writes through a temporary file in the same directory, with mode `0o644` and the temporary file removed on failure, and no observations suite is among the changed files.

> Assumption: a block already in the file is never rewritten, not even one an engine session wrote with a path of this machine in it. The prompt asks for existing blocks to stay unchanged and for no machine path in what the driver writes; the path rule is applied to the text the driver adds. Reversible: one call on the existing text.
