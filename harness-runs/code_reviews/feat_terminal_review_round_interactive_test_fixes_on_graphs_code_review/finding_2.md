### 2. The session's part names a note about "a session's notes" that no call prints

**File:** `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` (`## The session's part`, step 3) — "or a session's notes, an earlier session's included, were not taken over"
**Class:** Broken contract
**Failure:** If the session of a typed user-review round loads `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`, then it reads "or a session's notes, an earlier session's included, were not taken over", which changes nothing it does.

Step 3 lists which `note:` lines the session shows the user at the round's end. The branch reworded the entry on the improvement observations so that it also asks for a line saying that a session's notes "were not taken over". No such line exists. The observations step (`devscene-flow-host/src/devscene_flow_host/host/observations_step.py`) prints two lines that touch the notes:

- `NOT_WRITTEN_LINE`, "D: closing observations not written: {cause}", which is also what a notes file that cannot be read produces. The entry's "they were not written" already covers it.
- `NOTES_KEPT_LINE`, "D: the session's notes were taken over but not removed: {cause}", which says the opposite of the added clause.

The clause is also hard to follow now that no session writes notes: "a session's notes, an earlier session's included" suggests that this session has some.

**Fix:** replace the bullet with:

```markdown
      - About the improvement observations: they were not written, not committed, not pushed or not put back.
```

This was confirmed by reading: a `git grep` for "not taken over" and "taken over but not removed" over `cli/test`, `devscene-flow-host`, `plugin`, `docs/cli.md` and `docs/instruction-files.md` finds the first in this file alone, and no test that pins it.
