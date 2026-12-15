### 3. The `cause` field ties a `park_point_landed` cause to a detail-file `**Cause:** ` line no park point writes

**File:** `plugin/agents/layer-implementer.md` (`### Return fields`, the `cause` bullet) — "the same text as the detail file's `**Cause:** ` line"

The branch adds `park_point_landed` to the outcomes the `cause` bullet covers: *"`cause` — `prohibited`, `already_passing` and `park_point_landed` only, required and non-empty: **one line**, … — the same text as the detail file's `**Cause:** ` line."* A `prohibited` or `already_passing` layer writes a `## Disposition` or `## Already passing` record carrying that `**Cause:** ` line. A `park_point_landed` layer writes none. `plugin/instructions/unit_loop_core.md` → `#### The park-point close` says *"Its record. None in the detail file."*, and the admission test in the `outcome` bullet requires that *"this layer changed no file"*. So for this outcome, the bullet points the implementer at a line that does not exist. The bullet's own last sentence, added on this branch, says where the cause actually comes from: the commit on `HEAD` (`git log -1 --format='%h %s' -- <path>`).

Nothing fails as a result. An implementer that follows the closing sentence returns a valid cause. This is an inconsistency, not a failing step, so it is Should Fix.

**Fix:** in the `cause` bullet of `### Return fields`, change

> — the same text as the detail file's `**Cause:** ` line.

to

> — for `prohibited` and `already_passing`, the same text as the detail file's `**Cause:** ` line.

Leave the rest of the bullet as it is, including its closing `park_point_landed` sentence.

Verification: no test file is created or edited; the full suite runs in the Run gates phase.
