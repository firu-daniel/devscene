### 1. The §1.3 task-ledger template is markdown held as Python string literals

**File:** `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py` (`_TASK_TEMPLATE`, `LEDGER_TEMPLATES`, `render_ledger`) — `_TASK_TEMPLATE: Final = "\n".join(`

**Problem.** `_TASK_TEMPLATE` holds the whole task-engine flow-progress template — a markdown document copied line for line from `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` → **Task engine** — as a tuple of Python string literals, several of them split across adjacent literals to fit the 100-column line limit, then joined with `"\n"`. The template is data, not code: as literals it neither reads nor diffs as the markdown it renders, and a change to the §1.3 block has to be re-split by hand into string fragments. `LEDGER_TEMPLATES` maps `"task"` to that string, and `render_ledger` reads it through `LEDGER_TEMPLATES[engine]`.

**What was checked, against the user's leads:**

- **A markdown file per engine fits better than JSON** — confirmed. The template is line-based markdown with `<…>` placeholders that `render_ledger` substitutes by plain `str.replace` and line scans; a JSON file would store the same lines as strings again. `SEEDED_BY_PHASE`, `SEEDED_BY_REMOTE`, `REMOTE_SKIPPABLE` and the placeholder constants (`_BRANCH_PLACEHOLDER`, `_PHASE_PLACEHOLDER`, `_REMOTE_PLACEHOLDER`, `_REMOTE_LINE_PREFIX`, `_NO_REMOTE_SKIP`) stay in code: `run_driver.py` imports `REMOTE_SKIPPABLE`, and the placeholders are matched against the template text, not part of it.
- **The file reaches the wheel, `dist/python/` and an adopter's `<scriptsDir>/python/`** — confirmed, with no build or CLI change needed. The precedent is `graphscene/src/graphscene/schemas/flow-graph.schema.json`, a non-`.py` file in the sibling package, read by `graphscene/src/graphscene/adapters/schema.py` → `_validator` through `files("graphscene")`:
  - Wheel: `devscene-flow-host/pyproject.toml` → `[tool.hatch.build.targets.wheel]` `packages = ["src/devscene_flow_host"]` takes every non-ignored file under that directory, exactly as `graphscene/pyproject.toml`'s identical setting ships the schema; `git check-ignore` reports nothing for the new path.
  - `dist/python/`: `cli/src/flowHost/layout.ts` → `isShippedPythonFile` admits every file under `src/` except a `__pycache__` directory's contents and a `*.pyc`, and `cli/src/flowHost/stage.ts` → `stagePythonPackages` copies every admitted file byte for byte.
  - `init`'s copy: `cli/src/generators/flowHostPackages.ts` reads the staged tree through the same `isShippedPythonFile` filter.
  - The existing `cli/test/python-packages-staged.test.mjs` already holds `dist/python/devscene-flow-host` equal to the package's tracked shipped files, so the new file is covered as soon as it is tracked. This finding edits nothing under `cli/`.
- **The byte-equality test compares that file** — confirmed. `devscene-flow-host/tests/test_ledger_creation.py` → `test_the_task_template_is_the_section_1_3_task_engine_block` asserts `LEDGER_TEMPLATES["task"] == _task_engine_block()`, and `_task_engine_block` returns the fenced block's lines joined by `"\n"` with one trailing `"\n"`. The current string ends the same way, because its tuple ends with `""`. So the template file is the block's lines followed by exactly one trailing newline.

**Fix.**

- [ ] **Create the template file** `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/task.md`.
  - Its content is the lines between the opening `` ```markdown `` fence and its closing `` ``` `` under **Task engine** in `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, copied byte for byte. It ends with exactly one `\n` and has no trailing whitespace on any line. It is byte-equal to today's `_TASK_TEMPLATE`, which the existing byte-equality test already holds to that block.
  - Add no heading, front matter or comment: the file is the template and nothing else.
  - Add no `__init__.py` to `ledger_templates/`: the directory is package data, not a module. The boundary scan and the import-linter contracts read only `.py` files.
- [ ] **Read the file instead of the literals** in `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py`:
  - Delete `_TASK_TEMPLATE` and `LEDGER_TEMPLATES`.
  - Add module-level `Final` constants for the fixed names, which this layer's conventions place in the module that reads them: `LEDGER_TEMPLATE_DIRECTORY: Final = "ledger_templates"` and `LEDGER_TEMPLATE_FILES: Final[Mapping[str, str]] = MappingProxyType({"task": "task.md"})`. Only the task engine has a row, as today.
  - Add `ledger_template(engine: str) -> str`, decorated with `functools.cache`:
    - For an engine not in `LEDGER_TEMPLATE_FILES`, it raises `LookupError(f"no ledger template for engine '{engine}'")`, the message `render_ledger` raises today.
    - Otherwise it returns `(files("devscene_flow_host.host") / LEDGER_TEMPLATE_DIRECTORY / LEDGER_TEMPLATE_FILES[engine]).read_bytes().decode("utf-8")`, with `files` from `importlib.resources`.
    - Read it through `importlib.resources`, never through a repository path or `Path(__file__)`, as graphscene's `_validator` reads its schema. Use `read_bytes().decode("utf-8")` rather than `read_text()`, so no newline translation can make the rendered ledger differ from the file.
  - In `render_ledger`, replace `if engine not in LEDGER_TEMPLATES: raise LookupError(...)` with `template = ledger_template(engine)` at the same position, still before the remote-skipped validation, so the order in which errors are raised does not change. Replace `text = LEDGER_TEMPLATES[engine]` with `text = template`. Nothing else in `render_ledger` or `create_ledger` changes.
  - Rewrite the module docstring's first *"The rule:"* bullet to say what is now true:
    - `LEDGER_TEMPLATE_FILES` maps an engine to its template file under `ledger_templates/` beside this module.
    - Each file is the engine's block from `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, copied line for line, placeholders and parenthetical comments included, with one trailing newline.
    - The file ships as package data, and `ledger_template` reads it through `importlib.resources` byte for byte, never by a repository path.
    - Only the task engine has a row.

    Keep the last clause of the `render_ledger` bullet (*"an engine with no template is a `LookupError`"*), now raised by `ledger_template`.
- [ ] **Point the test at the file** in `devscene-flow-host/tests/test_ledger_creation.py`:
  - Import `ledger_template` in place of `LEDGER_TEMPLATES`.
  - Replace `test_the_task_template_is_the_section_1_3_task_engine_block` with `test_the_task_template_file_is_the_section_1_3_task_engine_block`. It reads `Path(__file__).resolve().parents[1] / "src" / "devscene_flow_host" / "host" / "ledger_templates" / "task.md"` with `read_bytes().decode("utf-8")` and asserts the result equals `_task_engine_block()`.
  - Add `test_the_task_template_is_read_from_the_shipped_file`, asserting `ledger_template("task")` equals that same file's text. This proves the `importlib.resources` read finds the file inside the package.
  - Add `test_an_engine_with_no_template_is_a_lookup_error`, asserting `ledger_template("docs")` raises `LookupError` with the exact message `no ledger template for engine 'docs'` (`pytest.raises(..., match=...)` with the message escaped). The new public function makes this reachable, so remove the `LookupError` clause from the module docstring's *"Deliberately not covered"* list and keep the `ValueError` clause.
  - Update the module docstring's opening sentence: the rule it enforces is now that the template file `host/ledger_templates/task.md` is byte-equal to the task-engine fenced block, and that `ledger_template("task")` returns it. Keep the rest of the docstring.
  - Run this one edited test file.

No other module reads `LEDGER_TEMPLATES` or `_TASK_TEMPLATE`. A grep across `devscene-flow-host/`, `cli/src`, `cli/test` and `scripts` finds them only in `ledger_creation.py` and `tests/test_ledger_creation.py`. `docs/flow-graph-walker.md`'s `write_ledger` paragraph and `devscene-flow-host/README.md`'s `--remote-skipped` row cite `create_ledger` and `REMOTE_SKIPPABLE`, which both stay, so neither changes.
