# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — a resumed session gives the writer and the reviewer the wrong diff**
   The **What to survey** bullet takes the base from the `surveyed` commit of the list's last section, and defines the resulting pair as the diff the survey, the writer and the reviewer all get. That is right before the survey. On a resume, resume step 2 skips the survey and goes straight to the first `[ ]` entry, and the last section is now this run's own. Its `surveyed` is the `HEAD` the survey was taken at, so `<surveyed>..HEAD` holds only the document commits made since, and none of the product change the open targets were surveyed from. `docs-writer` `mode: update` takes the branch diff as an input and folds in "exactly what the diff changed", and `docs-reviewer` grades against `diff_ref`. No bullet says which range a resumed session passes, and the Verification's resume states ask only for a next action. Found by reading the plan against `plugin/agents/docs-writer.md` and `plugin/agents/docs-reviewer.md`.
   **Raised against:** "The base is the `surveyed` commit of the list's last section." and "Either pair is **the scoped branch diff** that the survey, the writer and the reviewer's `diff_ref` get."
   **Must hold:** every writer and reviewer dispatch of a section, in the session that surveyed or in a resumed one, gets the range that section's survey covered, and the instruction file says how a resumed session derives it from the list.
   **Class:** Wrong build
   **Failure:** If the orchestrator resumes at an open entry and computes the scoped branch diff from the last section's `surveyed` commit, then `docs-writer` and `docs-reviewer` receive a diff holding only the phase's own document commits, and the remaining documents are written and graded without the change they exist to describe.
   **Fix:** In `task_2_plan.md`, state the range for both cases. Before a survey: the base is the last section's `surveyed`, up to `HEAD`, as now. When this run's section already exists: the base is the `surveyed` of the section before it, or the whole branch when there is none or it is not an ancestor, and the end is this section's own `surveyed` instead of `HEAD`. This needs no new line in the format, so Task 5 is unaffected. Add to the Verification's resume reading that the session resuming at an open entry names this range.

## Should Fix
1. **`task_2_plan.md` — open entries of an earlier section are passed over when the round has no product change.** The "no product-code changes" exit in **What to survey** writes `result: none` and ends the phase before the **Survey and first commit** rule that moves an earlier section's `[ ]` entries forward. A user-review round after a task run that stopped partway then leaves those targets unwritten. Apply the move before that exit, or make the exit conditional on no open entry.
2. **`task_2_plan.md` — a refused document commit leaves the document changed in the working tree.** The entry becomes `[-]` with `commit refused — <error line>` and the walk goes on, but nothing says what happens to the uncommitted document, which the INDEX step can then link. Say whether it is restored to `HEAD` (or removed when new) or left.
3. **`task_2_plan.md` — the re-issued document commit needs a title the list does not hold.** Resume step 1 repeats the commit with the subject `docs: <new|update> <doc_title>`, and an entry carries only slug, action, path, reason and hints. Say where a resumed session takes the title from, such as the document's first heading.
4. **`task_6_plan.md` — a verification step needs the story index.** "Each command in the story index's `## Scope register` is run again" sends the implementer outside its own file. Restate the two commands in the task file, or drop the step.

## Nice to Have
1. **`task_2_plan.md` — the range can list a file only the default branch changed.** In a throwaway repository, both `git log` commands listed a hand-made commit's file and omitted a file that arrived only by the merge, as the Verification asks. They also listed a file the branch had changed before `<surveyed>` and the default branch changed later, because a clean merge of it differs from both parents. The extra name is harmless to the survey; the probe's reader should not treat it as a failure.
