# The `devscene-run-report` layer

> **Read this when:** the change lands under `devscene-run-report/` — the package `devscene_run_report`, its `pytest` suite or its `pyproject.toml`. **Skip when:** it lands in another layer; recording an agent's report is `.claude/context/devscene-flow-host.md`'s. Cross-layer rules are `.claude/context/conventions.md`, which this document assumes has been read.

## What this layer is, and what it is not

- What this package owns, and what stays in the flow host, are `.claude/context/conventions.md` → `## The layers`'s. Here: **a reader another consumer needs goes in `devscene_flow_host.records`, never in `devscene_run_report.records`** (`.claude/context/conventions.md` → `### Where a new responsibility goes`).
- How adopters reach the package, and the shipped workspace layout it rides on, are `.claude/context/conventions.md` → `## The layers`'s.
- **Source lives under `devscene-run-report/src/devscene_run_report/`, tests under `devscene-run-report/tests/`** (`devscene-run-report/pyproject.toml` → `[tool.hatch.build.targets.wheel]`). File names follow the **Python source module** and **Python test suite** rows of `.claude/CLAUDE.md`.

## The internal layers

| Layer | Path | Holds | May import |
|---|---|---|---|
| `commands` | `devscene-run-report/src/devscene_run_report/commands/` | The command line over the summary: the argument check, the root, the exit status | `render`, `records`, `devscene_flow_host.records`, the standard library |
| `render` | `devscene-run-report/src/devscene_run_report/render/` | Rendering the task run's section and each user-review round's from its template, appending it to the summary file, and putting back a summary that could not be committed | `records`, `devscene_flow_host.records`, the standard library |
| `records` | `devscene-run-report/src/devscene_run_report/records/` | The readers only the summary uses, reading a run's records into plain values | `records`, `devscene_flow_host.records`, the standard library |

(`devscene-run-report/README.md` → `## The layers`; each layer's `__init__.py` docstring → *"The rule:"*.)

- **Imports point down only — `commands` over `render` over `records`** — held by the `devscene-run-report-layers` contract (`devscene-run-report/pyproject.toml` → `[tool.importlinter]`), run by `devscene-run-report/tests/test_layers.py`. The `devscene-run-report-no-graphscene` contract in the same file holds the `graphscene` prohibition of `.claude/context/conventions.md` → `## The layers`.
- **A new module lands in the layer its work belongs to**: reading a record into a value is `records`; the summary's words and writing the file is `render`; argv, the repository root and exit statuses are `commands` (`devscene-run-report/src/devscene_run_report/records/task_run_phases.py` → *"It reads values and decides no wording."*).
- **The package root exports nothing (`__all__: list[str] = []`); every module, test modules included, imports the defining module of what it needs, never the package root** (`devscene-run-report/src/devscene_run_report/__init__.py` → *"each module imports the defining module of what it needs"*).

## What it may depend on

- **The import boundary is `.claude/context/conventions.md` → `## The layers`'s; `devscene-run-report/tests/test_boundary.py` (`scan`) enforces it over every module under `devscene-run-report/src/devscene_run_report/`, and refuses a scene named in `_SCENES` as it refuses `graphscene`.**
- **`[project] dependencies` is exactly `devscene-flow-host`, sourced `{ workspace = true }`** (`devscene-run-report/pyproject.toml` → `[tool.uv.sources]`; `devscene-run-report/tests/test_boundary.py` → `test_the_flow_host_is_the_one_declared_dependency`).
- **Never import a flow-host name from outside `devscene_flow_host.records`; a name this package needs is made reachable from `devscene_flow_host.records` first, a change in the `devscene-flow-host` layer** (`devscene-run-report/tests/test_boundary.py` → `test_rule_b_flags_the_flow_host_outside_records`).
- **The reviewer checks by reading the imports neither gate sees**: a computed module name, a renamed importer, an attribute reached through a root (`devscene_flow_host.host` after `import devscene_flow_host.records`) (`devscene-run-report/tests/test_boundary.py` → *"Deliberately not covered"*).
- **A module under `devscene-run-report/tests/` keeps the same boundary, widened only by the `dev` dependency group and the suite's own support modules; it never imports another package's tests, and copies a helper instead** (`devscene-run-report/tests/repo_fixtures.py` → *"copied because a suite never imports another package's tests"*). `devscene-run-report/tests/test_boundary.py` does not scan `devscene-run-report/tests/`, so the reviewer checks this by reading.
- **Tooling goes in the `dev` dependency group, never in `[project] dependencies`** (`devscene-run-report/pyproject.toml` → `[dependency-groups]`).

## Records, and how one is read

- **A reader fills each field of its result from that field's own sources only; a source raising a `RecordError` or an `OSError` makes only its own field `Unreadable`, carrying the error text** (`devscene-run-report/src/devscene_run_report/records/phase_ledger.py` → `guarded`). A missing ledger makes every phase field `Unreadable` with the ledger's message (`devscene-run-report/src/devscene_run_report/records/task_run_phases.py` → *"a missing ledger makes every field `Unreadable`"*); for a round it is a fault instead, because the section could not be named (`devscene-run-report/src/devscene_run_report/records/review_round_scope.py` → `read_round_number`). The command applies the same rule to the run reports record (`devscene-run-report/src/devscene_run_report/commands/run_summary.py` → `_write`).
- **What the task run's readers and a round's share — `Unreadable`, `guarded`, `read_text`, the skip forms and `PhaseLedger` — is defined in `devscene-run-report/src/devscene_run_report/records/phase_ledger.py` and imported from there** (`devscene-run-report/src/devscene_run_report/records/task_run_review.py` → `from devscene_run_report.records.phase_ledger import`).
- **A round's commits, and what it added to an append-only file, are read only through `devscene-run-report/src/devscene_run_report/records/review_round_scope.py` → `RoundScope`, `added_headings`, `added_entries`, `added_digest_keys`; no other module decides where a round starts** (`devscene-run-report/src/devscene_run_report/records/review_round_scope.py` → *"The rule:"*).
- **Each fact form is a frozen dataclass, a field's possible forms are a `TypeAlias` union beside them, and a reader returns values and decides no wording** (`devscene-run-report/src/devscene_run_report/records/task_run_phases.py` → `ReviewFact`; `devscene-run-report/src/devscene_run_report/records/phase_ledger.py` → `Skip`).
- **Per-branch paths are composed from `devscene_flow_host.records.branch_artifacts`'s names, and ledger entry ids and marks come from `devscene_flow_host.records.ledger`, never restated here** (`devscene-run-report/src/devscene_run_report/records/task_run_phases.py` → *"Every path is composed from"*).
- **A reader's docstring names, for each line form it reads, the agent or instruction document that writes it, and says where no bash reader exists** (`devscene-run-report/src/devscene_run_report/records/task_run_review.py` → *"Each line form read, and its writer"*).
- **A committed artifact is read at `HEAD` through `devscene_flow_host.records.git_tracked` (`is_tracked`, `committed_text`, `committed_bytes`, `committed_file`); git runs through `devscene_flow_host.records.unit_commits` → `checked_git`, or `run_git` where a non-zero exit is an answer; a failed git call is a `RecordError` naming the command and git's first stderr line** (`devscene-run-report/src/devscene_run_report/records/task_run_review.py` → `_dispatch_additions`, `read_delivery`).
- **A text file is read as bytes and decoded UTF-8; non-UTF-8 content is a `RecordError` naming the path; an absent file raises a `RecordError` or an `OSError`, either of which `guarded` turns into `Unreadable`** (`devscene-run-report/src/devscene_run_report/records/phase_ledger.py` → `read_text`; `devscene-run-report/src/devscene_run_report/records/task_run_review.py` → `_text`).
- **The harness configuration is read only through `devscene_flow_host.records.config` → `read_config`, never parsed here, and a key is used as the snake_case attribute of the config it returns (`stateDir` → `config.state_dir`)** (`devscene-run-report/src/devscene_run_report/commands/run_summary.py` → `_write`).

## Rendering and the summary file

- **`render_task_run_section` and `render_review_round_section` are pure; each fills its own template under `devscene-run-report/src/devscene_run_report/render/summary_templates/`, `task_run.md` or `review_round.md`, read through `importlib.resources` → `files("devscene_run_report.render")`, with one value per `{snake_case}` placeholder, keyed in its `values` mapping** (`devscene-run-report/src/devscene_run_report/render/run_summary.py` → `summary_template`, `fill_template`; `devscene-run-report/src/devscene_run_report/render/review_round.py`).
- **Every value, and every list item inside one, is flattened to one line with `devscene_flow_host.records.text` → `one_line`, and the substitution is one pass that never re-reads a value** (`devscene-run-report/src/devscene_run_report/render/run_summary.py` → `fill_template`, `one_line_each`).
- **Every `Unreadable` renders as `could not be read — <cause>`** (`devscene-run-report/src/devscene_run_report/render/run_summary.py` → `UNREADABLE`, `unreadable_text`). Each task-run form's wording follows `plugin/instructions/plan_orchestration_instructions_core.md` → `### D.2 Done summary` (`devscene-run-report/src/devscene_run_report/records/task_run_phases.py` → *"`### D.2 Done summary` words it"*; `devscene-run-report/src/devscene_run_report/render/run_summary.py` → *"each form worded as the task plan's section contract fixes it"*).
- **A form both sections use is a public function of `devscene-run-report/src/devscene_run_report/render/run_summary.py` taking a `Noun`, `run` or `round`; a form only a round has, or words its own way, is in `devscene-run-report/src/devscene_run_report/render/review_round.py`** (`devscene-run-report/src/devscene_run_report/render/run_summary.py` → `phase_form`, `qa_line`).
- **`append_section` writes a section once per heading, `## Task run` or `## User-review round <n>`**: a file already holding a line exactly that heading is left untouched and the held section returned as `unchanged`; otherwise the existing bytes stay an exact prefix (with a `\n` where the file lacks a final one), then one blank line and the section; a new file opens with `SUMMARY_HEADER` (`devscene-run-report/src/devscene_run_report/render/run_summary.py` → `TASK_RUN_HEADING`, `_held_section`; `devscene-run-report/src/devscene_run_report/render/review_round.py` → `round_heading`). **A round's heading line and its `**Outcome:** ` line never change form, because other readers find the section by them** (`devscene-run-report/src/devscene_run_report/render/review_round.py` → *"neither changes form"*).
- **No machine path reaches the file**: the section passes `rewrite_machine_paths` with the caller's needles, then `scrub_absolute_paths` over the names directly under `/`, and is written whole through `devscene_flow_host.records.atomic_file` → `replace_file` (`devscene-run-report/src/devscene_run_report/render/run_summary.py` → `append_section`).
- **`put_back_summary` restores `HEAD`'s bytes before it unstages the path, and leaves a file `HEAD` does not hold on disk** (`devscene-run-report/src/devscene_run_report/render/put_back.py` → *"The bytes go back first"*).
- **This package never commits the summary**: it is committed through `commit-on-branch.sh --artifact run-summary`, whose fixed subject is `.claude/context/conventions.md` → `## Commit-message policy`'s (`devscene-run-report/src/devscene_run_report/commands/run_summary.py` → *"Committing the summary"*).

## Shared code and constants

- **A record's fixed file and directory names, headings, markers and the command's output literals are module-level `Final` constants in the module that reads or writes them** (`devscene-run-report/src/devscene_run_report/records/task_run_review.py` → `ASSUMPTION_MARKER`; `devscene-run-report/src/devscene_run_report/commands/run_summary.py` → `PREFIX`, `USAGE`). A name the flow host's records already own is imported from there (`LEDGER_DIRECTORY`, `REVIEWERS`, `TYPECHECK_NONE`).
- **The summary's per-form wording is written inline in the `render` function that renders that form** (`devscene-run-report/src/devscene_run_report/render/run_summary.py` → `_review`, `qa_line`; `devscene-run-report/src/devscene_run_report/render/review_round.py` → `_fixes`).
- **A module states its rule in its docstring under *"The rule:"*, and what it leaves out under *"Deliberately not covered"*** (`devscene-run-report/src/devscene_run_report/render/run_summary.py`).
- The stack's names and settings, and running every command through `scripts/python-service.sh`, are `.claude/context/conventions.md` → `## The stack, in the words the rules below use`'s; this package's copy is `devscene-run-report/pyproject.toml` → `[tool.ruff]`, `[tool.mypy]`, `[tool.pytest.ini_options]`.

## Errors and output

- **`devscene-run-summary` answers by `devscene-flow-walker`'s scheme: `0` the output; `1` a refusal — any command line other than `write <branch>`, `write-round <branch>` or `put-back <branch>`, `report …` included; `2` a fault — outside a git repository, a `RecordError` from `read_config`, from a round's ledger or from a put-back, any other `OSError`, or an unanticipated exception as `internal error: <type>: <message>`** (`devscene-run-report/src/devscene_run_report/commands/run_summary.py` → *"The rule:"*, `failure`).
- **Every non-zero exit writes exactly one `run-summary: <cause>` line on stderr, a newline in the cause flattened, and nothing on stdout; only `KeyboardInterrupt` and `SystemExit` escape `main`. The checks run in this order: the command line, the root from a bare `git rev-parse --show-toplevel`, the configuration's `stateDir`, then the verb** (`devscene-run-report/src/devscene_run_report/commands/run_summary.py` → `main`, `_Exit`).
- **`write` and `write-round` print `written: <path>` or `unchanged: <path>`, the summary's repo-relative path, then the section verbatim; `put-back` prints `put back: <path>` or `unchanged: <path>` alone** (`devscene-run-report/src/devscene_run_report/commands/run_summary.py` → `_appended`, `_put_back`; `devscene-run-report/README.md` → `## The command line`).
- **Which exit status a failure becomes is the `commands` layer's; `records` and `render` turn nothing into an exit status** (`devscene-run-report/src/devscene_run_report/commands/run_summary.py` → `main`, `failure`, `_Exit`; the `render` and `records` `__init__.py` docstrings → *"The rule:"*).
- **Add no logger: the package writes only the command's stdout and its one stderr line, and discards the machine-needle log** (`devscene-run-report/src/devscene_run_report/commands/run_summary.py` → *"A dropped machine needle: its log is discarded"*, `_needles`).

## Tests — what "done" means here

- **Runner:** `pytest` over `devscene-run-report/tests/`, as module-level `test_*` functions with type-annotated signatures (`devscene-run-report/pyproject.toml` → `[tool.mypy]`). The test-file header, no fixture in the checkout and expected values written literally from the contract are `.claude/context/conventions.md` → `## The testing bar`'s (here: `devscene-run-report/tests/test_run_summary.py` → *"never taken from"*).
- **Every repository a test plants is under `tmp_path`, with `git` run through `devscene-run-report/tests/repo_fixtures.py` → `git` and the machine's git configuration shut out** (`GIT_CONFIG_GLOBAL` at `os.devnull`, `GIT_CONFIG_NOSYSTEM=1`, a fixed identity, no signing) (`devscene-run-report/tests/repo_fixtures.py` → *"The rule this module exists to enforce"*).
- **Substitute for a mock with: `main` driven in process with injected `stdout`, `stderr` and `cwd`; environment variables set through `monkeypatch`; `cli/templates/scripts/commit-on-branch.sh` copied under the fixture's `scriptsDir` to commit** (`devscene-run-report/tests/test_run_summary_command.py` → `_call`, `_repo`). Whether a mocking aid is admitted is `## Not determined` below.
- **A scanner or contract is tested against planted input under `tmp_path`: one case per clause asserting the exact violation text, one clean case, and one case against the real package** (`devscene-run-report/tests/test_boundary.py` → `_plant`, `test_the_real_package_stays_inside_its_boundary`; `devscene-run-report/tests/test_layers.py` → `_VIOLATIONS`).
- **A test here that reads the package tree as text is a tree guard, and its entry is `.claude/context/conventions.md` → `## The testing bar`'s.**
- **One test file on its own**, the path relative to `devscene-run-report/`:

  ```
  bash scripts/python-service.sh --package devscene-run-report test tests/<file>.py
  ```

  (`devscene-run-report/README.md` → `## Running the toolchain`).
- **Lint and typecheck** are `bash scripts/python-service.sh --package devscene-run-report lint` and `… typecheck`; the package is graded by gate 13's legs 13k–13m (`devscene-run-report/README.md` → `## Gating`; `docs/development.md` → **Gate 13**).

## What accompanies a new unit here

| New unit | What must land with it |
|---|---|
| A module under `devscene-run-report/src/devscene_run_report/` | A place in the layer its work belongs to, and a docstring stating its rule and what it leaves out; no registration for `devscene-run-report/tests/test_boundary.py` → `scan`. |
| A new layer, or a changed import rule | Its contract in `devscene-run-report/pyproject.toml` → `[tool.importlinter]`, its planted cases in `devscene-run-report/tests/test_layers.py` → `_CLEAN_PLANT` and `_VIOLATIONS`, its row in `devscene-run-report/README.md` → `## The layers`, and its `__init__.py` docstring rule. |
| A reader, or a new field on one | `Final` name constants in its own module, frozen-dataclass forms, the field read through `guarded`, a docstring naming each line form's writer, and cases in `devscene-run-report/tests/test_<module>.py` for each form and for the field `Unreadable` while the others stay whole. |
| A new line or form in the summary | Its placeholder in the section's template, `task_run.md` or `review_round.md`, its key in that section's `values`, its `Unreadable` rendering, and its literal expected text in `devscene-run-report/tests/test_run_summary.py` or `devscene-run-report/tests/test_review_round_section.py`. |
| A command-line change | Its exit status by the scheme under `## Errors and output`, the same change in `devscene-run-report/README.md` → `## The command line`, and a case in `devscene-run-report/tests/test_run_summary_command.py` or `devscene-run-report/tests/test_review_round_command.py`; a new verb is also named in the header of `cli/templates/scripts/run-summary.sh`. |
| A runtime dependency | The `[project] dependencies` entry, the matching change to `devscene-run-report/tests/test_boundary.py` (`_ALLOWED`, `test_the_flow_host_is_the_one_declared_dependency`) and `devscene-run-report/README.md` → `## What it may depend on`; the re-lock is `.claude/context/conventions.md` → `## What accompanies a new unit of each kind`'s. |
| A test file | The header `.claude/context/conventions.md` → `## The testing bar` requires. |
| A test-support module | Its own `<snake_case>.py` beside the tests, imported by module name, with a docstring stating its rule (`devscene-run-report/tests/repo_fixtures.py`). |

## One example from this layer

> `devscene-run-report/src/devscene_run_report/records/task_run_review.py` → `read_task_run_review` reads each `TaskRunReview` field through `guarded`, so an absent story index makes `manual_setup` `Unreadable` while the other fields still read; `devscene-run-report/src/devscene_run_report/render/run_summary.py` → `_owed_before` renders it as `- **Manual setup:** could not be read — <cause>`.

## Not determined

- Localization, theming and sizing accessors, shared UI components and their directory, an interactive-test attribute convention and its helper, navigation, route or screen registries, storage-key constants, and which store is the source of truth for shared state and how a listener mirrors it: no source in this package states them. What would settle them: a UI or persisted-state surface added to this package, with its rule stated in `devscene-run-report/README.md`.
- Whether a built wheel carries `devscene-run-report/src/devscene_run_report/py.typed` and the templates under `devscene-run-report/src/devscene_run_report/render/summary_templates/`: only `[tool.hatch.build.targets.wheel]` was read. What would settle it: a test or gate that builds the wheel and lists them.
- Whether the `run-summary.sh` header restates the command's output contract, so that a change to the first output line changes it too: the header lies outside this scope. What would settle it: an in-scope source stating the header's obligation.
- Whether a mocking aid may be used in this suite: owned by `.claude/context/conventions.md` → `## Not determined`. What would settle it: the line that entry names.

_Written by `/devscene:analyze` in `existing` mode, merging the previous document, from `devscene-run-report/`: README, pyproject, `src/` module docstrings and code, `tests/` headers and fixtures; plus `docs/development.md` → **Gate 13** and `.claude/context/conventions.md` for vocabulary; edited by hand after the pass, last for a user-review round's section and the `write-round` and `put-back` verbs._
