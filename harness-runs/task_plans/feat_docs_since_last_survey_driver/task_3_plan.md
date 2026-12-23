### Task 3 — Move open targets into a run's section and tell which were taken over

**Goal:** Add the pure text edit that moves every target an earlier section left open into a run's own section, and the rule that tells which targets of that section were taken over.

**Depends on:** Task 2, which gives `earlier_sections(text, path, *, run=TASK_RUN) -> tuple[SurveySection, ...]` in `records/docs_targets.py`: the survey sections before the run's own, in file order. A `SurveySection` has `run`, `line` (its heading's index in `text.split("\n")`), `surveyed` and `targets` (`DocsTarget` values, `()` for `result: none`).

**Where this task stops.** It edits text it is given and does no I/O. Writing the list is Task 5's, rebuilding it from `HEAD` is Task 6's, and choosing each document's range is Task 4's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_target_edits.py`
- `devscene-flow-host/tests/test_docs_target_edits.py`

**Source:** `plugin/instructions/docs_phase_instructions.md` → `## Loop` step 1, **Carry open entries over.**, and `## What to survey`, the two conditions of a **carried target** (read only; this branch does not change it).

**Work:**

- [ ] Add `with_taken_over(text: str, docs_root: str, *, run: str = TASK_RUN) -> str`. The text must already hold `run`'s section, else a `ValueError`. For every `[ ]` entry of every earlier section, in file order:
  - Add it to the run's section as `[ ]`, with its action, path, reason and hints as they stand, unless that section already holds its slug under any mark. The slug alone decides, as in the instructions. Copy the entry's own lines less a `cause:` line, so an entry with an empty reason is still moved.
  - Change it in its own section to `[-]` with the cause `moved to <run>`, whether or not it was added. Its other lines stay.

  An added entry goes before the section's first entry for `<docs_root>/INDEX.md`, and an added entry for that path goes last. A section with `result: none` that receives an entry gets `- result: targets` and loses its section-level `- reason:` line; one that receives none keeps both. Every byte outside these edits is kept, and an added line takes the line ending of the section's heading. Applying the edit twice gives the text of applying it once.
- [ ] Add `section_text(text: str, *, run: str = TASK_RUN) -> str | None`: the run's section from its heading up to the next `## ` line or the end, with no trailing line break, `None` when the text has none.
- [ ] Add `taken_over_slugs(earlier: Sequence[SurveySection], section: DocsSection, *, run: str = TASK_RUN) -> frozenset[str]`: the slugs of `section`'s entries that were taken over. One is taken over when either holds:
  - an earlier section has the slug as `[-]` with exactly the cause `moved to <run>`, for this `run`;
  - its reason is exactly `MISSED_REASON` for a slug that is itself taken over, followed through any number of steps. Two entries that name each other end the search.
- [ ] Name the cause as one `Final`, `MOVED_CAUSE = "moved to {run}"`, beside `MISSED_REASON`. Let the private helpers find a section by its heading's position, so they serve an earlier section and any `run`; the public functions that edit only the task run's section keep their signatures and results. Update the module docstring: the new functions, and that these rules hold for any run.
- [ ] `test_docs_target_edits.py`: add cases with whole-text literals:
  - two earlier sections with open, written and skipped entries: the open ones move, the others stay byte for byte;
  - a slug both sections name gives one entry, the new one, and the earlier one is still marked;
  - one slug open in two earlier sections gives one entry;
  - the index stays last, both when the run's section holds it and when it is the entry taken over;
  - a `result: none` section with and without an entry to receive;
  - an entry with no reason line, `\r\n` line ends, and a text with no final line break;
  - a second application changes nothing;
  - `run=review_round_run(2)` over a task section and a round 1 section;
  - `taken_over_slugs` for each condition, a chain of two missed documents, two entries that name each other, a cause that names another run, and a missed document of a target not taken over;
  - `MOVED_CAUSE` with `<run>` and `MISSED_REASON` with `<slug>` filled in are both in the instructions document, each between backticks.

**Verification:**

- `tests/test_docs_target_edits.py` passes, its existing cases unchanged.
- In every result of `with_taken_over`, no slug is `[ ]` in more than one section, and every slug that was open before is held by the run's section.

**Deviations from plan:**

- **Assumption:** an entry line under a `result: none` section, which the reader ignores and no writer produces, is neither moved nor compared by slug. Such a line in the run's own section is read again once that section becomes `result: targets`. Reversible: it is one condition in `_section_at`, and the module docstring names the case as not covered.
