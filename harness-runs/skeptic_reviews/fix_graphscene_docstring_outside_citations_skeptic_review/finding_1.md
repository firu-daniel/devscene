### 1. The scanner misses an outside path at the edge of a bold phrase

**File:** `graphscene/tests/test_outside_citations.py` (`_outside_citations`) — "emphasis = _EMPHASIS.fullmatch(token)"

`_TOKEN` takes `*` into a token, and `_EMPHASIS` unwraps only a token that carries the same markers on both sides, which is a path emphasised on its own. When bold spans a phrase, the path at its edge keeps the markers on one side only (`docs/walker.md**`, `**docs/walker.md`). `_EMPHASIS` does not match, `_PLACEHOLDER` then finds the `*`, and the token is skipped as if it held a glob.

**Symptom:** a docstring or comment holding any of these passes the test, although each cites a document outside the package and none holds a placeholder or a glob, so the module docstring's *"Deliberately not covered"* list does not exempt them:

- `**See docs/walker.md**`
- `**docs/walker.md, the second part**`
- `**See ARCHITECTURE.md**`

It is reachable by an ordinary docstring edit: GraphScene's sources are written in Markdown-style prose. Nothing in the package is written this way today, so the real tree is clean and only a later citation would slip through.

A phrase emphasised with a single `*` (`*see docs/walker.md*`) is missed too, but its last token, `docs/walker.md*`, cannot be told from a glob. The fix records that form as not covered instead of flagging it.

This is not code review finding 2, which covered a path wrapped whole in angle brackets or followed by an ellipsis; the code as fixed there still misses every form above.

**Proof:** a probe run with `bash scripts/python-service.sh --package graphscene probe` called `_outside_citations` on each form. The current code returned nothing for all of them.

**Fix:** strip a run of two or more `*` left on one edge of a token, and leave a single `*` alone. All five edits are in `graphscene/tests/test_outside_citations.py`.

1. Add directly after `_EMPHASIS`:

   ```python
   # Markers left at one edge by a bold phrase; a single `*` is left, because it may be a glob.
   _EMPHASIS_EDGE = re.compile(r"^\*{2,}(?=[\w.])|(?<=\w)\.?\*{2,}$")
   ```

2. In `_outside_citations`, add one line directly before `enclosed = _ENCLOSED.fullmatch(token)`:

   ```python
           token = _EMPHASIS_EDGE.sub("", token)
   ```

3. In the module docstring's "Deliberately not covered" list, add directly after "- A path holding a placeholder or a glob.":

   ```
   - A path at the edge of a phrase emphasised with a single `*`, which reads as a glob.
   ```

4. Add one case after `test_an_outside_path_in_angle_brackets_or_before_an_ellipsis_is_flagged`:

   ```python
   def test_an_outside_path_at_the_edge_of_a_bold_phrase_is_flagged(tmp_path: Path) -> None:
       source = '"""**See docs/walker.md**\n\n**docs/x.md, the second part.**\n"""\n'
       _, violations = scan(_plant(tmp_path, source))
       assert violations == [
           "src/graphscene/planted.py:1: cites docs/walker.md, outside the package",
           "src/graphscene/planted.py:3: cites docs/x.md, outside the package",
       ]
   ```

5. In `test_a_path_holding_a_placeholder_or_a_glob_is_not_flagged`, replace the `source` assignment so it also holds a glob ending in one `*` after a word character:

   ```python
       source = (
           '"""Writes `<state_dir>/x.md`, `{state_dir}/x.md`, `docs/*.md` and `cli/test/x.test*`."""\n'
       )
   ```

**What the probe showed of this fix:** the same probe command applied the five edits to an in-memory copy of the file.

- The three forms under **Symptom** and `**See docs/walker.md.**` were flagged.
- `*see docs/walker.md*`, `cli/test/x.test*`, `docs/walker.m*`, `docs/x.md*`, `docs/*.md`, `docs/**`, `**/x.md`, `docs/**/*.md`, `*_plan.md`, `cli/test/x.test.*`, `<state_dir>/x.md` and `{a}/x.md` stayed unflagged.
- Every case in the file passed, the new one and the edited glob case included. The real package had no violation, and neither did the edited file's own docstrings and comments.
- `ruff check` passed. `ruff format` asked for one change, to the layout of the `source` assignment in edit 5, which is shown above as `ruff format` wrote it. `mypy` was not run.
