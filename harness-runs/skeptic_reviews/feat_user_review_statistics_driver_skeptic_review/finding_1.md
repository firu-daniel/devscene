### 1. The observations and digest modules each gained a sentence that the session's ledger-entry rule already makes redundant

**File:** `plugin/instructions/improvement_observations_instructions.md` (`## The script-driven path — what the run driver writes`) — "The driver runs this step for no round."; and `plugin/instructions/clarification_digest_instructions.md` (`## The script-driven path — what the run driver writes`) — "It writes no digest for a user-review-fix round."
**Class:** Broken contract
**Failure:** If the fixes fork's engine session loads `plugin/instructions/improvement_observations_instructions.md` or `plugin/instructions/clarification_digest_instructions.md` at Phase D, then it reads "The driver runs this step for no round." or "It writes no digest for a user-review-fix round.", which changes nothing it does.

Task 7 added both sentences. In both sections, the paragraph after the sentence decides what the session does, by the ledger entry alone:

> In the engine session, the ledger entry the activating Override names — `Do` in the task flow — decides what you do:
> - **The entry resolved** — skip this whole step …
> - **The entry open** — run the step as this file states. …

On a round, the activating Override names `R5o` (Override I) or `R5c` (Override J). The session runs the step when that entry is open and skips it when it is resolved, whoever resolved it. Whether the run driver ever runs the step for a round changes neither branch of that rule.

Neither sentence carries a fact the session needs for any other instruction in the section either:
- In the observations module, the driver sections the session must leave untouched or deduplicate against are named by the sentence before it: "the driver creates the intake file, adds to it while it drives, and commits it when each drive ends".
- In the digest module, a **driver block** is left as it stands whichever flow wrote it.

So each sentence is a **Prose volume** addition to an instruction file, the class this review's `### Must Fix triggers` grades Must Fix. It is also the class code-review Finding 2 removed from Override G: *"State a new behaviour once, in the section that decides it, and cite it from everywhere else"* (`harness-runs/lessons.md` → `## Agent prose`).

The precedent does without such a sentence. Before this branch, the task flow's text in both modules named only the entry (`Do`, `Dc`), and never which flows the driver skips.

**Fix:** delete the two sentences, and nothing else. No instruction replaces either one.

1. In `plugin/instructions/improvement_observations_instructions.md` → `## The script-driven path — what the run driver writes`, delete the final sentence of the first paragraph, ` The driver runs this step for no round.`, with its leading space. The paragraph then ends `… on a task run, the closing label `# Task run (Phase D)` comes after the last of them.`
2. In `plugin/instructions/clarification_digest_instructions.md` → `## The script-driven path — what the run driver writes`, delete ` It writes no digest for a user-review-fix round.`, with its leading space. The paragraph then reads `On a task run the run driver started, the driver can run this step itself and resolve the ledger entry `Dc`.`

This fix edits no test file, so it runs no test. The tree guards its change selects, per `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, still apply.
