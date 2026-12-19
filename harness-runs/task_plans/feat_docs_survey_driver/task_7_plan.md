### Task 7 — Decide from the changed paths whether a branch needs a docs survey

**Goal:** Add `host/docs_survey.py`: the fixed list of paths that need no survey, and the range a survey covers.

**Depends on:** Task 3, which writes the same list and commands in `plugin/instructions/docs_phase_instructions.md`, and Task 6, which adds `HarnessConfig.docs_root: str | None`.

**Constraint.** A branch that changed any path not on the list is surveyed, so a path the code cannot place counts as not on the list.

**Where this task stops.** It reads git and answers. Writing the list, dispatching the agent and committing are Tasks 8 and 9.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey.py` (new)
- `devscene-flow-host/tests/test_docs_survey.py` (new)
- `devscene-flow-host/tests/test_docs_survey_agreement.py` (new)

**Work:**

- [ ] The list, as two `Final` tuples in the instructions' order and spelling. `NO_SURVEY_DIRECTORIES`: `<state_dir>/`, `<docs_root>/`, `<scripts_dir>/`, `.claude/`, `.github/workflows/`. `NO_SURVEY_FILE_NAMES`: `*.test.*`, `devscene.config.json`, `package-lock.json`, `npm-shrinkwrap.json`, `yarn.lock`, `pnpm-lock.yaml`, `bun.lock`, `bun.lockb`, `uv.lock`, `poetry.lock`, `Pipfile.lock`, `Cargo.lock`, `Gemfile.lock`, `composer.lock`, `go.sum`. `needs_survey(names: Sequence[str], config: HarnessConfig) -> bool` is true when any name is neither under a listed directory nor has a listed file name (`fnmatch.fnmatchcase` on the last segment). An empty `names` is false. A directory whose configured value is `None`, empty or `.` covers nothing.
- [ ] `SurveyRange(surveyed: str, names: tuple[str, ...], names_command: str, diff_command: str)`, frozen, and `read_survey_range(repo_root: Path, config: HarnessConfig, branch: str) -> SurveyRange`. `surveyed` is the full id from `git rev-parse HEAD`. The base is `origin/<default_branch>`, or `<default_branch>` when `git rev-parse --verify --quiet <ref>^{commit}` refuses the first. The names are `git diff --name-only --no-renames -z <base>...<surveyed> -- ':(top,exclude)<state_dir>/*<branch>*' ':(top,exclude)<state_dir>/docs_catalog/reviews/*'`, split on NUL and decoded with `os.fsdecode`. Both command strings are the instructions' whole-branch pair with every value filled, built from argument tuples with `shlex.join`; `names_command` leaves out `-z`, which only this code needs. Run git through `records/unit_commits.py` → `run_git`. A refused call, and neither base existing, is a one-line `RecordError` naming the command and git's first stderr line.
- [ ] `test_docs_survey.py`, over real repositories under `tmp_path`: only listed paths; one unlisted path among listed ones; no change; a product file moved into `.claude/`, which needs a survey; a nested `uv.lock`; a docs root of `None` and of `.`; the fallback to the local base; neither base existing; the branch's own run artifacts left out; a file name with a non-ASCII character.
- [ ] `test_docs_survey_agreement.py`, in the manner of `tests/test_statistics_agreement.py`. The backticked bullets under `### Paths that need no survey` equal the two tuples, in order. The whole-branch pair in the instructions, its `<state_dir>`, `<branch>`, `<default_branch>` and `<end>` filled, equals `names_command` and `diff_command`. Each check has a planted case, a copy under `tmp_path` with one entry changed, that must be reported. A section yielding no bullet or no command is a mismatch, never a pass.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_agreement.py` passes.
