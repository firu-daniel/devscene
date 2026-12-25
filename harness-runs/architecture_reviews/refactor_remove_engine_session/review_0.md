# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_15_plan.md` — a Verification bullet asks the unit to run a gate script** — `harness-runs/task_plans/refactor_remove_engine_session/task_15_plan.md`. Rule violated: `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, points 1 and 4.
   `scripts/check-command-spelling.sh` is gate 6d: `scripts/run-gates.sh` runs it in its `6d)` arm, and `commands.test` (`bash scripts/test.sh`) runs `scripts/run-gates.sh`. Point 4 lets no `**Verification:**` bullet name a gate script. Its one allowance is the unit's own new or edited test file, and this script is a gate, not a test file, so editing it in the task does not license the run. The gate runs in Phase G.
   **Raised against:** "`bash scripts/check-command-spelling.sh` exits 0."
   **Must hold:** no Verification bullet, Work bullet or sub-step of Task 15 asks for a run of `scripts/check-command-spelling.sh` or of any other script `scripts/run-gates.sh` runs as a gate.
   **Class:** Wrong build
   **Failure:** If the implementer carries out Task 15's Verification bullet "`bash scripts/check-command-spelling.sh` exits 0", then the unit runs gate 6d outside Run gates, a run the test-run rule forbids to every unit.
   **Fix:** delete that bullet and verify the exemption table by reading. For example: `bash -n scripts/check-command-spelling.sh` exits 0; `grep -nE "cli/templates/scripts/autonomous-watcher.sh|docs/watcher.md" scripts/check-command-spelling.sh` finds no `EXEMPTIONS` entry; each remaining entry's text is found on exactly one line of the file it names; and a `git grep` for a bare `/branch-` spelling in `cli/templates/scripts/autonomous-watcher.sh` and `docs/watcher.md` has no hits. State that gate 6d itself is graded at Run gates.

## Should Fix
1. **`task_4_plan.md` — two `cli/src` sites still say the watcher launches the sessions.** `cli/src/core/mainRepoAnchor.ts`'s mirror list says `spawn_engine`'s export "sets it for every session the watcher launches", and `cli/src/generators/permissionProfile.ts` renders "which the watcher sets for every session it launches" into the profile's `_README`. Neither file is a target of any task, and neither contains the words "engine session", so Task 4's grep does not reach them. The mirror entry also names `spawn_engine`, while the watcher's own comment places the two exports in `session_env`, which Task 2 keeps. Add the first file to Task 4's targets. The second is a rendered string, not a comment, so it needs its own bullet and a check of whether a rendered copy, such as `examples/notes-app/.claude/settings.autonomous.json`, carries it (`.claude/context/conventions.md` → `## Documents of record`).
2. **`task_9_plan.md` — the reason for owing no `treeGuards` entry is open to question.** The rewritten `gate-launcher-entry-points.test.mjs` holds a rule over seven plugin files. `unit_loop_core.md` → `## The test-run rule` point 8 exempts a test reading "one fixed file", and the tree has precedent both ways: `workflow-park-point-corpus.test.mjs` and `probe-becomes-test-corpus.test.mjs` read named files and are registered one entry per file, while `conventions-provenance-line.test.mjs` reads three fixed files and is not. Without an entry, a later plugin edit that brings the launcher back shows only at Run gates. Either name the task that registers it, with one entry per file read, or keep the exemption and cite the precedent it follows.

## Nice to Have
1. **`task_15_plan.md` — name the anchor text in `docs/instruction-files.md` that Task 7 makes stale.** `### Sanctioned cross-fork anchors`, class (i), says `plan_orchestration_instructions_autonomous.md` names the planner's section "in the **Headless / watcher entry point** bullet". Task 7 removes that bullet, and Task 15's closing grep list does not include the phrase.
