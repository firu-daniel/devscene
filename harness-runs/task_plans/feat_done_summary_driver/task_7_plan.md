### Task 7 — Add the completion check over the ledger and the live phase settings

**Goal:** Implement `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.8`'s completion check as a host function the run-complete step can call. It returns which ledger entries, other than `D` itself, are still `[ ]`, and which `phases.*` values the ledger's recorded `- phases:` line disagrees with, naming the entries each disagreeing flag gates.

**Story-wide facts this task acts on.**
- §1.8's predicate: every phase entry other than the terminal entry `D` is `[x]` or `[-]`, **and** the recorded `phases:` line matches the live `devscene.config.json`. On a disagreement, the check names the entry ids the edited flags gate, exactly as it names an unresolved `[ ]`.
- Only a failed completion check leaves `D` open. The step that calls this (Task 10) parks on a failure. This module decides nothing about parking or wording a park.
- The check reads the ledger on disk. It runs as the last row of a drive, after every earlier row's tick commit has landed (a tick that does not land parks its own row), so the file on disk is the committed ledger §1.8 names.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/completion_check.py` (new).
- `devscene-flow-host/tests/test_completion_check.py` (new): the accompanying test the layer's conventions require of a new module.

**Work:**

- [ ] `completion_check.py`: a `host` module whose docstring states its rule under *"The rule:"* and cites §1.8, with *"Deliberately not covered"*: parking, its wording and the tick.
  - `@dataclass(frozen=True) class PhaseDisagreement`, fields `phase: str`, `recorded: bool | None`, `live: bool | None`, `entries: tuple[str, ...]`.
  - `@dataclass(frozen=True) class CompletionCheck`, fields `unresolved: tuple[tuple[str, str], ...]` (id and entry text, in ledger order) and `disagreements: tuple[PhaseDisagreement, ...]` (in `records/config.py` → `PHASES` order), with a `passed` property true exactly when both are empty.
- [ ] `completion_check.py` → `check_completion(repo_root: Path, state_dir: str, branch: str) -> CompletionCheck`:
  - Read `records/ledger.py` → `read_ledger_entries` and `read_ledger_entry_texts`, `read_recorded_run_mode`, and `records/config.py` → `read_config(repo_root).phases`.
  - `unresolved` is every entry whose mark is not in `RESOLVED_VALUES`, `RUN_COMPLETE_ENTRY` excluded.
  - A disagreement is every `PHASES` name whose recorded value (`None` when the line lacks the name) differs from the live one (`None` when unresolvable). Its `entries` are `host/ledger_creation.py` → `SEEDED_BY_PHASE["task"][name]`, never a second list.
  - Any `RecordError` propagates.
- [ ] `completion_check.py` → `completion_detail(check: CompletionCheck) -> str`: one line per unresolved entry, `- <id> — <entry text>`. Then one per disagreement, `- phases.<name>: recorded <true|false|absent>, live <true|false|unresolvable> — gates <ids joined by ", ">`, joined by `\n`, with no trailing newline. Put every literal in a module-level `Final`.
- [ ] `tests/test_completion_check.py`, opening with *"The rule this file exists to enforce"*, over a ledger and `devscene.config.json` planted under `tmp_path`. Copy the task template's entry lines from `tests/test_ledger.py`'s planted template, or plant your own literal. Cases:
  - Every entry resolved and `D` open, with phases matching: `passed`.
  - `Ds` open: `unresolved == (("Ds", <its text>),)`.
  - `P0` open (the screen entry no row owns) is named too.
  - `D` alone open is not named.
  - Recorded `docs=false` with live `docs: true`: one disagreement whose `entries == ("Dd",)`.
  - Live `qa` unresolvable (a non-boolean): `live is None`, `entries == ("P2", "E")`.
  - A ledger whose `## Run mode` block has no `- phases:` line: `read_recorded_run_mode` returns an empty `phases` mapping and raises nothing, so the result is one disagreement for each `PHASES` name whose live value is boolean, each with `recorded is None`; its `completion_detail` line reads `recorded absent`.
  - A malformed `- phases:` value (for example `docs=maybe`): `check_completion` raises the reader's `RecordError`, its exact message written as a literal (it propagates, never caught).
  - `completion_detail` over one unresolved entry and one disagreement: the literal two-line text.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_completion_check.py` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- `grep -n '"P2"\|"Dd"\|"E"' devscene-flow-host/src/devscene_flow_host/host/completion_check.py` prints nothing: the gated ids come from `SEEDED_BY_PHASE`.
