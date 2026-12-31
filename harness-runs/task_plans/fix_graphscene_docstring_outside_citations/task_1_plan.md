### Task 1 — Make GraphScene's docstrings self-contained and test for outside citations

**Goal:** No docstring or comment in GraphScene's source or tests cites a file outside `graphscene/`, each rewritten docstring states its own reason, and a test fails when such a citation is added.

**Constraints:**

- GraphScene's behaviour does not change: under `graphscene/src/`, edit docstring text only.
- `.claude/context/graphscene.md` quotes some of these docstrings. Keep these phrases as they are: in `breaker.py`, "Its limit is set at construction and nowhere else"; in `set_execution.py`, "If `execute_set` is cancelled"; in `test_run_mode.py`, "through `asyncio.run`"; and every "The rule:" and "Deliberately not covered" opening.

**Where this task stops.** The new test reads a tree of files as text, so it owes a `treeGuards` entry in `devscene.config.json`. **Task 2** adds it; do not edit that file here.

### Targets

- `graphscene/src/graphscene/engine/set_execution.py` — module docstring.
- `graphscene/src/graphscene/engine/safety.py` — module docstring.
- `graphscene/src/graphscene/engine/breaker.py` — module docstring.
- `graphscene/tests/facade/test_run_mode.py` — module docstring.
- `graphscene/tests/facade/test_execution_rules.py` — module docstring.
- `graphscene/tests/test_outside_citations.py` (new) — the check.
- `graphscene/README.md` — the two statements that name the package-wide tests.

**Work:**

- [ ] **Engine docstrings.** Remove each `docs/flow-graph-walker.md` citation:
  - `set_execution.py`, the bullet on a pass with a `Retry` and no `Redispatch`: replace the citation with the reason. The breaker counts only sets that had an `undelivered` result, and an `infra` failure is already bounded by its node's own `max_attempts`, so it adds no strike; the retried node has recorded nothing yet, so the pass is not a delivered set and does not reset the strikes.
  - `safety.py`: delete the sentence "This is the order of … **On the script-driven path.**". The docstring already states the order in full, and the cited passage gives no further reason.
  - `breaker.py`: replace "equal to the pilot's three undelivered sets (…)" with what the default means: the third consecutive undelivered set trips the breaker. The cited passage gives no reason for the number, so state none.
- [ ] **Test docstrings.** In `test_run_mode.py` and `test_execution_rules.py`, end the sentence at "as a caller does", dropping the `.claude/context/graphscene.md` → `## Tests` citation. In `test_execution_rules.py`, also drop "they reproduce the engine-owned control cases of `cli/test/planning-driver-control.test.mjs`" (that suite no longer exists) and "Each case is named after its pilot case", keeping the list of behaviours, the `StubExecutor` and the `backoff_seconds=0` statement.
- [ ] **`test_outside_citations.py`: the scanner.** Write `scan(root: Path) -> tuple[list[Path], list[str]]`, `root` being the package root (the directory holding `src/` and `tests/`). It visits every `.py` file under both, in sorted order, and returns the files visited and one `<path relative to root>:<line>: cites <token>, outside the package` line per violation, `<line>` being the line the token is on. In each file:
  - It reads the docstrings of modules, classes, functions and async functions (`ast`) and every comment (`tokenize`). Every other string literal is ignored, because test data names files such as `findings/review_0.md`.
  - It flags every `http://` or `https://` URL, once, and does not match the URL's text again as a path.
  - It flags a path-like token that does not resolve inside the package when the token contains a `/` and ends in a file extension, or when it is a bare file name ending in a document extension (`.md`, `.markdown`, `.rst`, `.txt`). Any other bare file name (`walk.json`, `devscene.config.json`) is not a citation. A leading `.` belongs to the token, as in `.claude/context/x.md`.
  - A token resolves when, after an optional leading `graphscene/` is removed, it names an existing file under `root`, `root/src/graphscene` or `root/tests`, and the resolved path is still inside `root`, so `../docs/x.md` never resolves.
- [ ] **`test_outside_citations.py`: the header and cases.** Open the module docstring with "The rule this file exists to enforce", then a "Deliberately not covered:" list: a document named without a path or extension, a path holding a placeholder or a glob, a string literal that is not a docstring, and files that are not Python. The file scans itself, so its own docstrings and comments carry no example of an outside path; keep those in the planted string literals. Cases are plain functions annotated `-> None`, planting a small package under `tmp_path` and asserting the exact violation text:
  - one per clause: an outside `.md` path in a module, a class, a function and an async function docstring; one in a comment; a URL ending in `.md`, giving exactly one violation; an outside path that is not a document (`cli/test/x.test.mjs`); a bare outside `.md` name; a `../` path to a file that exists outside the planted root; and a token on a later line of a multi-line docstring, asserting its line number;
  - one clean package with no violation: an inside path with and without the `graphscene/` prefix, one relative to `src/graphscene`, a bare `README.md` that exists at the root, a bare `walk.json`, and an outside `.md` path in an ordinary string literal;
  - the real package, its root taken from `__file__`: assert that a source module and this test file are both among the files visited, then that there are no violations, with the violations joined as the assertion message.
- [ ] **`graphscene/README.md`.** Add `test_outside_citations.py` to the package-wide tests listed in the `tests/` row of `## What it is`. In `## The boundary`, extend the sentence that names `tests/test_boundary.py` and `tests/test_layers.py` to say that `tests/test_outside_citations.py` keeps docstrings and comments in the source and tests free of citations of documents outside the package, and change "both rules" to match.

**Verification:**

- `bash scripts/python-service.sh --package graphscene test tests/test_outside_citations.py tests/facade/test_run_mode.py tests/facade/test_execution_rules.py` passes: the files this task creates or edits.
- The type check passes, with `ruff` and `mypy` `strict` covering the new test.
- `grep -rnE 'flow-graph-walker|\.claude/|planning-driver-control|pilot' graphscene/src graphscene/tests --include="*.py"` prints no hit outside `graphscene/tests/test_outside_citations.py`, where hits are planted string literals only.
- `git diff graphscene/src` shows changes inside module docstrings only.
