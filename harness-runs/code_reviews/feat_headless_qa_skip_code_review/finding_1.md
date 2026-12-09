### 1. Three "does NOT redefine" / Phase D sentences in the autonomous forks still key Override K on "the remote-job skip"

**File:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` (the `Phases A, A1.5, A2, B, C, C2, E, G, D bodies` bullet) — "carries the remote-job skip (autonomous fork only)"; `plugin/instructions/user_review_fixes_instructions_autonomous.md` (the Phase D paragraph opening "Phase D's `statistics-plan-writer` dispatch") — "block carries the remote-job skip."; and the same file's `Phases A, QA (incl. the E.0–E.4 loop` bullet — "block carries the remote-job skip, and"

This branch renamed both forks' `## Override K — remote-job QA skip (autonomous fork only)` to `## Override K — headless QA skip (autonomous fork only)` and reworded its trigger. Each body now fires on "`remote-skipped: qa`" in the ledger's `## Run mode` block, and every watcher launch, local or job, records that line. The story index's second binding decision says every "remote-job clause" / "remote-job exclusion" in the corpus becomes the headless-run wording. Three sentences that route to Override K were missed, because the derivation grep had no `remote-job skip` term:

- the `plan_orchestration` fork's bullet listing the phases it runs by reference: "…**except** Override K replaces `### D.2`'s QA (Phase E) bullet when the recorded `## Run mode` block carries the remote-job skip (autonomous fork only)."
- the `user_review_fixes` fork's Phase D paragraph: "…and Override K **replaces** its QA (Phase QA) bullet when the round's recorded `## Run mode` block carries the remote-job skip."
- the `user_review_fixes` fork's bullet listing the phases it runs by reference: "…**except** Override K replaces `### D.2`'s QA (Phase QA) bullet when the recorded `## Run mode` block carries the remote-job skip, and `Override L`'s commit after QA.0…"

The orchestrator of a **local** headless run reads all three. Each names the trigger as a *remote job's* skip, which contradicts the Override K body it points to. The body names the authoritative line, so the Done summary still comes out right. That is why this is a Should Fix and not a Must Fix: no step reaches a wrong result. It is still operative routing text that now disagrees with the section it routes to.

**Fix:** in each of the three sentences, replace `the remote-job skip` with the literal the Override K bodies key on:

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`: `when the recorded `## Run mode` block carries the remote-job skip (autonomous fork only)` → `when the recorded `## Run mode` block carries `remote-skipped: qa` (autonomous fork only)`
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`, Phase D paragraph: `when the round's recorded `## Run mode` block carries the remote-job skip.` → `when the round's recorded `## Run mode` block carries `remote-skipped: qa`.`
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`, phases bullet: `when the recorded `## Run mode` block carries the remote-job skip, and` → `when the recorded `## Run mode` block carries `remote-skipped: qa`, and`

Change no other word. Each heading these sentences cite keeps its text.
