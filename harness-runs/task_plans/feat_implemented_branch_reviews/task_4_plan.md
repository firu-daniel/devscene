### Task 4 — Read `defaultBranch` into `HarnessConfig` and name the review rows' ledger entries

**Goal:** The two record facts the review rows need: the configured `defaultBranch`, which the reviewers' dispatch block passes as `diff_base: origin/<default_branch>`, and the ledger ids the two rows own, declared once in the module that reads the ledger.

**Story-wide constraint this task acts on.** The host reads no `parity.*` key: the reviewers resolve `<reference_impl>` and `<parity_vocabulary>` themselves. A reader returns values and decides nothing (`.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`).

**Where this task stops.** It adds the field and the constants. Their consumers are later tasks: `default_branch` is read by Task 8's prompt builder; the ids by Task 5 (`commit_points.flip_ledger_entry`), Task 12 (`host/loop_rows.py`) and Task 15 (`host/phases.py`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/config.py`
- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/tests/test_config.py`

**Work:**

- [ ] `records/config.py`: `HarnessConfig` gains `default_branch: str`, placed after `scripts_dir` with no default; `read_config` sets it from `defaultBranch`, whose absent / `null` / empty / `"null"` refusal stays exactly as it is. A `defaultBranch` present but not a string is a `RecordError` worded `<path>: defaultBranch is not a string`, in the shape of the `stateDir` and `scriptsDir` messages. Update the docstring rule (*"reads four keys … and refuses a configuration with no `defaultBranch`"* → five keys, `defaultBranch` kept as `hr_config_load` keeps it).
- [ ] `records/ledger.py`: beside `IMPLEMENTATION_ENTRY`, add `PARITY_REVIEW_ENTRIES: Final = ("A1.5g", "A1.5f")` and `ARCHITECTURE_REVIEW_ENTRIES: Final = ("A2g", "A2f")` — each the generating entry then the fix entry — with a one-line comment naming them the ids `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` gives Phase A1.5 and Phase A2.
- [ ] `tests/test_config.py`: `read_config(…).default_branch == "main"` for the suite's existing `{"defaultBranch": "main"}` plant; a `{"defaultBranch": 5}` plant raises `RecordError` with the exact message; the frozen-dataclass case covers the new field.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_config.py` passes.
- `grep -rn 'HarnessConfig(' devscene-flow-host/src devscene-flow-host/tests` names only `read_config`'s own construction.
