# Task plan review — round 1

verdict: FAIL
review_mode: full

Round 0's Must Fix is resolved: `task_2_plan.md` → **What to survey** now gives a resumed session its own section's range.

## Must Fix
1. **`task_2_plan.md` — a target moved from an earlier section is written from a diff that leaves out its change**
   **Survey and first commit** moves an earlier section's open entries into the new section. **What to survey** gives every writer and reviewer dispatch of that section one range, and before the survey that range starts at the last section's `surveyed` commit. The moved target was surveyed from changes at or before that commit, so `<base>..<end>` excludes them by definition. `docs-writer` `mode: update` folds in "exactly what the diff changed", and `docs-reviewer` check 11 grades the document against the same diff. Found by reading the plan against `plugin/agents/docs-writer.md` and `plugin/agents/docs-reviewer.md`; no probe was run.
   **Raised against:** "An earlier section's `[ ]` entries not in the new targets move into the new section as `[ ]`" and "Either pair is **the scoped branch diff** that the survey, and every writer and reviewer (`diff_ref`) dispatch of the section, gets."
   **Must hold:** every writer and reviewer dispatch for a moved target, in the session that moved it or in a resumed one, gets a diff that includes the change the target was first surveyed from, and the instruction file says how a resumed session recognises such a target from the list.
   **Class:** Wrong build
   **Failure:** If the orchestrator moves an open entry into a new section and dispatches `docs-writer` with that section's scoped branch diff, then the writer and the reviewer receive a diff without the change the target exists to document, and the entry is ticked `[x]` over a document that omits it.
   **Fix:** In `task_2_plan.md`, make moved targets an exception to the section's range: dispatch each with the whole-branch pair, `git diff … origin/<default_branch>...<end>`, `<end>` being this section's `surveyed` commit. A moved target is one whose slug an earlier section holds as `[-]` with the cause `moved to <run>` for this `<run>`, so the format needs no new line and Task 5 is unaffected. Add this state to the Verification's range check.

2. **`task_2_plan.md` — a missed document with no matching file has no path to write, and Task 5 refuses the entry**
   The entry form is `` - [-] `<slug>` · <new|update> · <output_path> ``. For a missed slug that matches no file, or several, the **Missed documents** bullet orders a `[-]` entry and gives its cause, but no value for `<output_path>`. `task_5_plan.md` raises a `RecordError` when "a line opening `- [` is not a valid entry", and `_guarded` then makes the whole docs field `Unreadable`. The `reason` and `hints` values of any missed-document entry are not stated either.
   **Raised against:** "with none or several, add it as `[-]` with the cause `no single document named <slug>`"
   **Must hold:** every entry the instruction file tells the orchestrator to write has a stated value for each field of the entry form, and Task 5's reader accepts that form.
   **Class:** Wrong build
   **Failure:** If the orchestrator records a missed slug that matches no single document, then it writes an entry with no `<output_path>`, and `read_docs_targets` raises a `RecordError`, so the summary's Docs line reads `could not be read — …` instead of listing what was written and skipped.
   **Fix:** In `task_2_plan.md`, state the literal to write as the path in that case, such as `none`, and the `reason` and `hints` a missed-document entry carries, such as `reported as missed by the review of <slug>` and nothing. In `task_5_plan.md`, restate that a `[-]` entry's path may be that literal, and add a case for it in `test_docs_targets.py`.

## Should Fix
1. **`task_2_plan.md` — `git merge-base` is not in the unattended profile's allow list.** `cli/templates/claude/settings.autonomous.json` allows `git log`, `git diff`, `git show`, `git rev-parse` and `git rev-list`, sets `defaultMode` to `dontAsk`, and names no `git merge-base`. The plan also does not say what a refused check means. Not confirmed by running it: Claude Code may allow the command as read-only by itself. `git rev-list --count <end>..<base>` answers the same question with an allowed command: `0` means `<base>` is an ancestor of `<end>`.
2. **`task_2_plan.md` — open entries of an earlier section are passed over when the round has no product change.** The `no product-code changes` exit ends the phase before the rule that moves open entries forward. Make that exit conditional on no earlier open entry.
3. **`task_2_plan.md` — a refused document commit leaves the document changed in the working tree.** The entry becomes `[-]` and the walk goes on, but nothing says whether the document is restored, removed or left. The INDEX step can then link it, and a later `--unit` commit, which stages every changed path, can commit it.
4. **`task_2_plan.md` — the re-issued document commit needs a title the list does not hold.** Resume step 1 repeats the subject `docs: <new|update> <doc_title>`, and an entry carries no title. Say where a resumed session takes it from, such as the document's first heading.
5. **`task_6_plan.md` — a verification step needs the story index.** "Each command in the story index's `## Scope register` is run again" sends the implementer outside its own file. Restate the two commands there, or drop the step.

## Nice to Have
1. **Story index, `## Scope register` row 27** covers the template library and its copy `scripts/lib/unit-commit-lib.sh` in one row. The register's form is one row per copy.
