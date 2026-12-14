### Task 7 — Extract the machine-path rewrite into `host/machine_paths.py` and let no path survive it

**Goal:** Give the rewrite of machine paths its own module, and make its result always safe to commit.

**Why its result must change.** Today `host/observations.py` refuses to commit when a path is still there after the rewrite, for example `<worktree>x`, and restores the old file. Once the file is written during the whole run, that refusal would block every later commit. So the rewrite must leave nothing behind.

**Where this task stops.** `Observations` keeps its present flush, calling the new module. Task 8 rewrites the class.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/machine_paths.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/observations.py`
- `devscene-flow-host/tests/test_machine_paths.py` (new)
- `devscene-flow-host/tests/test_observations.py`

**Work:**

- [ ] **The move.** `Needle`, `NeedleKind`, `machine_needles`, `rewrite_machine_paths`, their helpers and their constants move to `host/machine_paths.py`, with the part of the docstring that states their rule. `observations.py` imports them.
- [ ] **Resolved forms.** `machine_needles` also takes each root's resolved path (`Path.resolve()`) when it differs, so `/var/…` is not rewritten inside `/private/var/…`. The longest needle still goes first.
- [ ] **Leftover needles.** A needle still present after the rewrite is replaced by `MACHINE_PATH_LABEL`, the literal `(machine path)`.
- [ ] **Any other absolute path.** A new `scrub_absolute_paths(text: str) -> str` handles paths under no needle, such as a temporary directory. A `/` at the start of a line or after a delimiter, opening a path of two or more segments, becomes the path's last segment followed by ` (machine path)`. A single segment, such as `/devscene:branch-answer`, and a URL, whose `//` follows `:`, are left alone. It is a separate function because only the driver's own text passes through it, never text an engine session wrote.
- [ ] **The tests.** The rewrite cases move to `tests/test_machine_paths.py`, with new cases for each rule above. The case in `test_observations.py` that expected a refusal for `<worktree>x` now expects the file committed with the label.

**Verification:**

- `tests/test_machine_paths.py` and `tests/test_observations.py` pass.
- A case holds a text carrying the worktree, the main checkout, the home directory, a path under a temporary directory and a URL, and asserts the whole result as one literal.

**Deviations from plan:**

- **Assumption:** "after a delimiter" in `scrub_absolute_paths` means the rewrite's `_DELIMITERS` and also `(`, `[`, `{`, `<`, `=`, `:` and `|`. `_DELIMITERS` lists only what may follow a path, so with it alone `(/tmp/a/b)` and `--out=/tmp/a/b` would survive. Reversible: one constant, `_PATH_OPENERS`.
- `test_each_needle_is_rewritten` stays in `tests/test_observations.py`: it drives `flush` and proves each root reaches the rewrite in its own role. The other rewrite cases moved.
