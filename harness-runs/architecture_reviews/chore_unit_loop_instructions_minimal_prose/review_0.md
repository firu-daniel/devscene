# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_1_plan.md` — the Verification asks the unit to run a gate leg, and that leg does not read the file the task edits.** Rule source: `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, points 1 and 4 (*"No `**Verification:**` bullet, finding fix or sub-step names `<test_cmd>`, a gate script, or a test file the unit neither creates nor edits"*).
   `commands.test` is `bash scripts/test.sh`, which runs `scripts/run-gates.sh`. That script runs this exact command as its leg `3a example validates`. The command is also no check of this task's edit: the root `package.json` defines `validate:config` over `-d examples/devscene.config.json`, while Task 1 edits the root `devscene.config.json`. A malformed `treeGuards` entry there would still pass. Confirmed by reading both scripts and `package.json`; the command was not run.
   **Raised against:** "`npm run validate:config` passes."
   **Must hold:** No `**Verification:**` or `**Work:**` bullet in Task 1 asks for a command that `scripts/run-gates.sh` runs as a gate leg, and the check on the `treeGuards` edit reads the root `devscene.config.json`.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 1's bullet "`npm run validate:config` passes", then the unit runs gate leg 3a, which the test-run rule forbids, and the pass reports on `examples/devscene.config.json`, so the edited `devscene.config.json` goes unchecked.
   **Fix:** Replace the bullet with checks on the edited file: `jq empty devscene.config.json` exits zero, and `git diff HEAD -- devscene.config.json` shows only two added `treeGuards` entries, each with exactly the keys `test` and `covers`, `covers` being `docs/instruction-files.md` and `test` being `test/agent-return-schemas.test.mjs` in one and `test/main-repo-resolution-corpus.test.mjs` in the other.

## Should Fix
1. **`chore_unit_loop_instructions_minimal_prose_story_plan.md` — `**Owed after the merge, by hand.**` leaves out statements in `.claude/context/plugin.md` that this branch makes stale.** The move of the rosters to `docs/` is licensed by the task prompt's `## Decided` and by `harness-runs/lessons.md` → `## Agent prose`, so the placement itself is no violation. The owed list gives replacement rules but does not name each statement they replace. A person working from it could miss these:
   - `## The sections an asset carries`: the `## Unsolicited dispatch guidance` bullet says the roster section *"also states its exclusions"*, which Task 10 cuts.
   - `## Cores, forks and the single-owner rule`: the commit-step bullet identifies the flows outside the families as those `mode_contract.md` → `## Which files use this` *"does not list"*, and Task 6 removes that list.
   - `## Registries — a name routed to an implementation`: the bullets naming `## Which files use this`, `### Sanctioned cross-fork anchors`, each module's `## Who may cite this`, and `## Activation`.
   - `## What accompanies a new unit of each kind`: the instruction-core row (*"its entry in `## Which files use this`"*) and the shared-module row (*"Its `## Who may cite this` roster naming every citer"*).

   The replacement rule should also say that `finding_grades.md`, `plan_review_rounds.md`, `prompt_injection_screen.md`, `review_files.md` and `untrusted_input.md` still carry their own rosters, so a new citer of one of them joins the list in that file.
2. **`task_13_plan.md` — one phrase is fixed only because a test comment quotes it.** `**Fixed text.**` keeps the `**Idempotency:** re-flipping an already-…` words *"which a test comment quotes"*. The task prompt's `## Decided` says a comment that quotes a phrase is not a reason to keep it. Name the agent that needs the wording, or let the wording change and give the comment's update a `cli` task. This is a plan-structure point noted in passing, not a layering violation.

## Nice to Have
1. **`task_1_plan.md` — wrong count.** **Where this task stops.** says *"Task 3 points three tests at the rosters written here"*. Task 3 edits two tests.
