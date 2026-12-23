### 1. A committed target list that is not UTF-8 is ticked off instead of handed to the engine session

**File:** `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py` (`DocsSurveyFunctions._decide`) — "committed = await asyncio.to_thread(committed_text, self._repo_root, self._rel)"
**Class:** Wrong behaviour
**Failure:** If the run driver runs `check_docs_survey` over a committed target list that holds a byte that is not UTF-8, then it answers `not_surveyed`, the graph ticks `Dd`, and the targets earlier sections left open are never written, where the task prompt has the engine session take the list over.

The task prompt says of "a committed target list that cannot be read": "The driver still hands both to the engine session." The branch's documents say the same: `cli/templates/state-dir/docs_catalog/README.md` ("when the driver cannot read the committed list"), `docs/config.md`, `schemas/devscene.config.schema.json` and `plugin/docs/AUTONOMOUS_FLOW.md` ("the committed list cannot be read").

`_decide` calls `committed_text` outside the `try` that turns a `RecordError` into `_unreadable`. `committed_text` raises `RecordError("…: not UTF-8 text")`, which reaches `_check`'s `except Exception` and becomes `NOT_SURVEYED_OUTCOME`. In `task_docs_survey.graph.json` that outcome goes to `tick`; `listed` goes to `survey_end` with `Dd` open. The read was already outside the `try` before this branch.

Confirmed by a probe, `bash scripts/python-service.sh --package devscene-flow-host probe <file>`, over the step suite's planted run: a committed list whose earlier section has no `- result:` line gave `listed`; a committed list with an open earlier target and a trailing `\xff` byte gave `not_surveyed`, with the line `D: the docs survey was not made: …: not UTF-8 text`.

**Fix:**

1. In `_decide`, move the read into the `try`:

   ```python
   since: str | None = None
   try:
       committed = await asyncio.to_thread(committed_text, self._repo_root, self._rel)
       if committed is not None:
           survey = parse_docs_targets(committed, self._path)
           if isinstance(survey, NothingToDocument):
               return Completed(NOTHING_OUTCOME)
           earlier = earlier_sections(committed, self._path)
           if isinstance(survey, DocsTargets):
               return Completed(OPEN_OUTCOME)
           if earlier:
               since = earlier[-1].surveyed
   except RecordError as error:
       return self._unreadable(str(error))
   ```

   The rest of `_decide`, from "if committed is None or since is None:", stays as it is. A failed `git` call in that read is a `RecordError` too, so it is now handed off as well.

2. In the module docstring, open item 2 of `check_docs_survey` with: "A list at `HEAD` that cannot be read, one that is not UTF-8 text included, and a section at `HEAD` that does not parse, this run's or one before it, are each `UNREADABLE_LINE` and `LISTED_OUTCOME`: the engine session continues the list." Keep the item's last sentence, about an empty survey.

3. In `devscene-flow-host/tests/test_docs_survey_step.py`, beside `test_an_earlier_section_that_does_not_parse_is_listed`, add:

   ```python
   def test_a_committed_list_that_is_not_utf_8_is_listed(tmp_path: Path) -> None:
       run = _Run(tmp_path)
       run.change("src/a.py")
       run.plant(_EARLIER_OPEN, committed=True)
       raw = _EARLIER_OPEN.encode("utf-8") + b"\xff\n"
       run.list.write_bytes(raw)
       commit(run.worktree, [run.list], "plant a list that is not UTF-8")
       assert run.check() == Completed("listed")
       assert run.lines == [
           f"D: the committed docs target list does not parse: {run.list}: not UTF-8 text"
       ]
       assert run.observed == ""
       assert run.list.read_bytes() == raw
   ```

   Import `commit` from `round_fixtures` if the file does not already.

4. Four sentences give a section that does not parse as the only reason a list cannot be read. Add the second reason to each:
   - `devscene-flow-host/README.md`, "the committed list cannot be read, because this run's section or one before it does not parse, and the docs phase is found off" → "the committed list cannot be read, because it is not UTF-8 text or this run's section or one before it does not parse, and the docs phase is found off".
   - `devscene-flow-host/README.md`, **The phase table.**, "for a committed list in which this run's section or one before it does not parse" → "for a committed list that is not UTF-8 text or in which this run's section or one before it does not parse".
   - `docs/watcher.md`, "the committed list cannot be read, because this run's section or one before it does not parse" → "the committed list cannot be read, because it is not UTF-8 text or this run's section or one before it does not parse".
   - `docs/flow-graph-walker.md` → `### Phase D — the docs row after another run's survey`, the bullet **`Dd` stays open in two cases only**: the same change as in `docs/watcher.md`.

Run `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_step.py`.
