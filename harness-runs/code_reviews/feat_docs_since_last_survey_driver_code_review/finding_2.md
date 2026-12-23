### 2. The docs target list's change map omits the since-last-survey commands and the takeover rules

**File:** `docs/instruction-files.md` → `### The docs target list` — "A change to `### Paths that need no survey` or to the whole-branch commands"

This section tells a maintainer which files a change to `plugin/instructions/docs_phase_instructions.md` also reaches. The branch adds two such links and the section names neither:

- `records/survey_range.py` → `read_survey_range` now builds the since-last-survey commands too, and `tests/test_docs_survey_agreement.py` holds them equal to the instructions. The bullet names only the whole-branch commands.
- `host/docs_target_edits.py` now carries out **Carry open entries over.** and decides which targets are carried (`with_taken_over`, `taken_over_slugs`), with two literals taken from the instructions: `MOVED_CAUSE` (`moved to <run>`) and `MISSED_REASON` (`reported as missed by the review of <slug>`). `host/docs_next_target.py` picks each document's commands from that. Nothing in the section says so.

The architecture review's second planning round recorded the same gap under `## Incidental findings (not gating)`. It is a Should Fix because the section only describes what a change reaches, and the suites named above fail if a command or a literal drifts.

**Fix:**

1. In the bullet, replace "or to the whole-branch commands** also reaches" with "or to the commands of `## What to survey`, the whole-branch pair and the since-last-survey pair,** also reaches". The rest of the bullet stays.

2. Add this bullet directly after it:

   ```markdown
   - **A change to `## Loop` step 1's "Carry open entries over.", or to the two conditions of a carried target in `## What to survey`,** also reaches `devscene-flow-host/src/devscene_flow_host/host/docs_target_edits.py` (`with_taken_over`, `taken_over_slugs`, `MOVED_CAUSE`, `MISSED_REASON`), with `devscene-flow-host/tests/test_docs_target_edits.py`, and `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py`, which gives a carried target the whole-branch pair, with `devscene-flow-host/tests/test_docs_next_target.py`.
   ```
