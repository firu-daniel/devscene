### Task 3 — Scope the "Run gates never run unsandboxed" claim in docs/cli.md to profile-run sessions

**Goal:** `docs/cli.md` → `## 6. The failure modes the permission profile encodes` → **What a host needs.** says "and Run gates never run unsandboxed", and a few sentences later "no gate runs unsandboxed". Read on their own, those sentences say every gate run is sandboxed. Supervised flows have always run their gates in-session under the session's own settings, and after Task 1 so does an autonomous engine started by hand. Make the paragraph say what it means: a run under the generated permission profile never runs its gates unsandboxed, and a session under its own settings never issues the launcher.

**Depends on:** Task 1, which binds `<gate_launcher>` by entry point in `plugin/instructions/plan_orchestration_instructions_autonomous.md` and `plugin/instructions/user_review_fixes_instructions_autonomous.md` (`## Mode contract — bindings`): the launcher on the headless / watcher entry point, `none` on the manual / interactive one. Under `none`, the core's `### G.1 Run the gates` runs `run-test-suite.sh` in the session. This task cites that row and does not restate its reasoning. The launcher itself and its refusal lines are unchanged on this branch. Every launcher refusal this paragraph lists still escalates, and that stays as written.

**How this task's implementer reads the conventions.** This is the catch-all `general` task, so read every configured layer's conventions document. The ones this edit depends on are `.claude/context/conventions.md` → `## Documents of record` (a `docs/` change states what it rests on) and the lessons ledger's `## Adopter-facing documentation` rules: this paragraph is adopter-facing, so add no command inline, and use the surface's adopter-facing name, "started by hand", next to the corpus term "manual / interactive entry point".

### Targets

- `docs/cli.md` → `## 6. The failure modes the permission profile encodes`, the paragraph opening `**What a host needs.**`.

**Work:**

- [ ] Change "and Run gates never run unsandboxed" so it says that a run under the generated permission profile never runs its gates unsandboxed. Change "and no gate runs unsandboxed", in the sentence "Each refusal is the round's end: Phase G escalates it, and no gate runs unsandboxed.", the same way. Every refusal the paragraph lists is a launcher refusal, and only a profile run issues the launcher.
- [ ] After that sentence, add one sentence: a session under its own settings, whether a supervised flow or an autonomous engine started by hand (its manual / interactive entry point), never issues the launcher, because its `<gate_launcher>` binding is `none`, and Phase G runs the gates in that session through `run-test-suite.sh` with whatever sandbox those settings give it. Cite `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract — bindings` repo-relative, as this file cites plugin paths elsewhere. Change nothing else in the paragraph, the platform list and the install command's fenced block included.

**Verification:**

- Re-run the story index's `## Scope register` derivation entry D4: `git grep -n -i -E 'never runs? unsandboxed|do not run here unsandboxed|runs only sandboxed' -- . ':!harness-runs'`. Every hit in `docs/cli.md` now sits in a clause scoped to a profile run or to a launcher refusal, and every file it prints is ⊆ the register's rows.
- The cited fork and heading exist: `grep -n '^## Mode contract — bindings' plugin/instructions/plan_orchestration_instructions_autonomous.md` prints one line, and that section's `<gate_launcher>` row carries `**Manual / interactive entry point:** `.
- `git diff --stat` for this task lists only `docs/cli.md`, and the diff touches only the **What a host needs.** paragraph.
