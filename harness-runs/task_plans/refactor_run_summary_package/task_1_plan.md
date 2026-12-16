### Task 1 — Move replace_file, the machine-path functions and one_line down into the flow host's records layer

**Goal:** Move three standard-library helpers from the flow host's `host` layer into its `records` layer, unchanged, then re-point every importer:

- `host/atomic_file.py` (`replace_file`);
- `host/machine_paths.py` (`Needle`, `machine_needles`, `rewrite_machine_paths`, `scrub_absolute_paths` and their constants);
- `one_line`, today a function inside `host/observations.py`, into a new module of its own, `records/text.py`.

The run summary's writer is leaving for a new package, `devscene-run-report`, that may import the flow host's `records` and nothing else of it. These three are the only flow host code outside `records` that the writer needs.

**Placement against the `records` layer's charter.** `.claude/context/devscene-flow-host.md` → `## The internal layers` gives `records` one job: its row reads *"The repository's records read into plain values; it answers no GraphScene protocol"*, and the placement rule below the table reads *"Reading a record into a value is `records`"*. `replace_file` writes a whole file, and `rewrite_machine_paths`, `scrub_absolute_paths` and `one_line` rewrite text before it is written. None of the three reads a record into a value, so this move goes beyond that charter. It **widens** the `records` layer to also hold the standard-library helpers that a record writer applies. The widening is required by the task prompt's boundary, under which the new package may import the flow host's `records` and nothing else of it, so a helper the writer shares with the flow host can live nowhere else and still keep one home. The import rule does not change: *"this layer imports the standard library and `devscene_flow_host.records` only, never `graphscene`"* (`devscene-flow-host/src/devscene_flow_host/records/__init__.py`), and each of the three imports only the standard library. This task does not edit the conventions document. The widened charter is recorded in the story index's `## Scope register` as a conventions-document statement this branch falsifies, disposition `no-change`, and raised as a `stale-rule` entry for a supervised `/devscene:analyze` re-run or a hand edit. Its only in-package record is the `records/__init__.py` docstring sentence below.

Moving `one_line` rather than copying it keeps one home for the newline-flattening rule (`.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"*). After this task, `one_line` has exactly one definition, in `records/text.py`.

**Where this layer stops.** No behaviour changes. The flow host's README rows that name these modules (`## The layers`, `## What it reads, answers and keeps`) are Task 11's. `docs/flow-graph-walker.md` is Task 17's. Tasks 7 and 8 import `devscene_flow_host.records.atomic_file`, `devscene_flow_host.records.machine_paths` and `devscene_flow_host.records.text` into the new package. No task edits `.claude/`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/atomic_file.py` → `devscene-flow-host/src/devscene_flow_host/records/atomic_file.py` (moved).
- `devscene-flow-host/src/devscene_flow_host/host/machine_paths.py` → `devscene-flow-host/src/devscene_flow_host/records/machine_paths.py` (moved).
- `devscene-flow-host/src/devscene_flow_host/records/text.py` (new).
- `devscene-flow-host/tests/test_text.py` (new).
- `devscene-flow-host/src/devscene_flow_host/host/observations.py`, which loses its `one_line` definition and imports it.
- `devscene-flow-host/src/devscene_flow_host/records/__init__.py` — docstring.
- Every flow host module and test that imports any of the three, derived below. Expected for `atomic_file` and `machine_paths`: `host/observations.py`, `host/run_reports.py`, `host/run_summary.py`, `host/clarification_digest_step.py`, `host/node_sessions.py`, `commands/run_summary.py`, `commands/run_driver.py`, `tests/test_machine_paths.py`, `tests/test_run_summary.py` and `tests/test_run_reports.py`. Expected for `one_line`: `host/clarification_digest_step.py`, `host/closing_observations.py`, `host/node_sessions.py`, `host/observations_step.py`, `host/run_reports.py`, `host/run_summary.py` and `host/statistics_step.py`.

**Work:**

- [ ] `git mv` each of the two modules from `host/` to `records/`. Keep every line of both bodies. The only change is in `atomic_file.py`'s first docstring line, which names its writers by kind rather than by file: *"`replace_file`, the whole-file write that a record writer uses, in this package and in `devscene-run-report`."*
- [ ] `records/text.py`: `one_line(text: str) -> str`, its body moved verbatim from `host/observations.py` (`return text.replace("\r", " ").replace("\n", " ")`). Its module docstring states *"The rule:"* — a value is flattened to one line, a carriage return and a newline each becoming one space, so a value written into a one-line record entry or log line cannot break it — and *"Deliberately not covered"*: any other control or separator character (a tab, ` `) is kept. Delete the definition from `host/observations.py` and import it there from `devscene_flow_host.records.text`. With it, `tests/test_text.py`, its docstring opening with *"The rule this file exists to enforce"*: `"a\r\nb"` gives `"a  b"`, `"a\nb\rc"` gives `"a b c"`, and a string with no line break, a tab included, comes back unchanged. Every expected value is a literal.
- [ ] `records/__init__.py` docstring: after *"into plain values."* add one sentence: *"It also holds the standard-library helpers that a writer of such a record applies before it writes: `replace_file` (`records/atomic_file.py`), the machine-path rewrite (`records/machine_paths.py`) and `one_line` (`records/text.py`)."* The `The rule:` line is unchanged.
- [ ] Derive the importers with `git grep -n -E 'atomic_file|machine_paths|one_line' -- devscene-flow-host/src devscene-flow-host/tests`. In each hit:
  - change `devscene_flow_host.host.atomic_file` to `devscene_flow_host.records.atomic_file` and `devscene_flow_host.host.machine_paths` to `devscene_flow_host.records.machine_paths`;
  - where `one_line` is imported from `devscene_flow_host.host.observations`, import it from `devscene_flow_host.records.text` instead, and keep the module's other names, such as `Observations`, imported from `host.observations`;
  - keep each import block in `ruff`'s `I` order.

  A docstring that cites `host/machine_paths.py` or `host/atomic_file.py` by path is re-pointed to `records/` in the same pass.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_text.py`, then `… test tests/test_machine_paths.py`, `… test tests/test_run_summary.py` and `… test tests/test_run_reports.py` pass. These are the test files this task creates or edits.
- `git grep -n -E 'host[./](atomic_file|machine_paths)|host\.observations import .*one_line' -- devscene-flow-host/src devscene-flow-host/tests` finds nothing.
- `git grep -n 'def one_line' -- devscene-flow-host/src` prints exactly one line, in `records/text.py`.
- `git diff -M --stat` shows both moved modules as renames, and `git diff -M` shows no changed line in either body other than `atomic_file.py`'s first docstring line.

**Deviations from plan:**
- Plan specified `git mv` for the two modules; the layer implementer's contract forbids `git mv` / `git add` / `git rm`, so each was written at its `records/` path with the file tools and the old path removed with a plain `rm`. The commit step stages both halves; `git diff --no-index` of old against new showed `machine_paths.py` byte-identical. Until staged, the `git diff -M` rename check cannot be run as written.
- Plan specified `atomic_file.py`'s new first docstring line as one line; at 113 characters it breaks `ruff`'s `line-length = 100` (`devscene-flow-host/pyproject.toml` → `[tool.ruff]`, rule `E501`), so the same sentence is wrapped over two lines. The body's diff is therefore those two lines rather than one.
- The `records/__init__.py` sentence is wrapped to fit the same 100-column limit; its words are the plan's.
