### 2. The ledger protocol still says a task run's session resumes at the fixes the flow host hands it

**File:** `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.7 Resume-from-ledger (every fork, on every (re-)entry)` — "**A task run's session never resumes from the ledger by itself.**"

The paragraph reads: "It takes none of the steps above: it resumes at the fixes the flow host hands it, and at nothing else." This branch removed that hand-over: no call of a task run hands the session anything, and the fork that sent a task run's session to this file is deleted. The task prompt asks that nothing still says the session of a task run makes these fixes. The story index's scope register left this file as `no-change`, for its ledger run mode only.

The same deletion made the file's opening sentence wrong. It speaks of "the autonomous forks", and only the fork of the user-review fixes is left.

This is a Should Fix, not a Must Fix: the only session that still reads this file is a user-review round's, and the next paragraph tells that one where it resumes.

**Fix:**

1. In section 1.7, delete the whole paragraph that opens "**A task run's session never resumes from the ledger by itself.**", with the blank line after it. Keep the paragraph on a user-review round's session that follows.
2. In the file's opening paragraph, change "the pause/resume protocol of the autonomous forks" to "the pause/resume protocol of the autonomous flows".

No test under `cli/test/` or `devscene-flow-host/tests/` quotes either text (checked with a grep).
