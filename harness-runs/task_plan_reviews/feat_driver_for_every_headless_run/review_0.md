# Task plan review — round 0

verdict: PASS
review_mode: full

## Should Fix

- **Scope register gap: the first derivation entry misses undated text that describes a headless launch as one session, or as depending on the key** — story index (`feat_driver_for_every_headless_run_story_plan.md`), with `task_12_plan.md`, `task_17_plan.md`, `task_18_plan.md` and `task_19_plan.md`. No site must change for the work to function, so this is not a Must Fix.
  - No row reaches this file: `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`, at *"a headless session running a fixed orchestration engine"*, *"launches one headless session in it"* and *"launches a headless session whose shell commands run in an OS-level sandbox"*. Add a row; Task 12 is the natural owner.
  - Three sites sit in files that already have a `change` row, but no task's Work names them and no task's own grep prints them:
    - `docs/instruction-files.md` (Task 19): *"so these changes have readers with the key on or off"*.
    - `docs/remote-execution.md` (Task 17): *"launches one session through the watcher's own `spawn_engine`"*.
    - `docs/flow-graph-walker.md` (Task 18): the undated **Not yet run.** paragraph on a docs catalog run's section, *"and an engine session, with the key off, that writes the section and closes with it"*.
  - **Fix:** add this second corpus command beside derivation entry 1 and disposition every file it prints:
    `git grep -l -i -E "with the key (on|off)|one headless session in it|a headless session running a fixed|launches a headless session|launches one session through" -- "*.md" "*.txt" ":!harness-runs" ":!docs/*research*"`
    Then name the three sites in Tasks 17, 18 and 19, and add `with the key (on|off)` to their verification greps.
- **Derivation entry 3 reaches a ledger rule that has no row** — story index. Its decision rule takes any rule that *"states how a run behaviour is switched on"*. The rule under `## Evidence and measurement` that a "not yet measured" feature ships its seam *"opt-in, off by default, behind an environment variable rather than a configuration key"* fits it, and only the `## Unattended control loops` rule is listed. **Fix:** add the row as `no-change`, or narrow the decision rule.
- **The manual step does not re-render the state directory copies** — story index, `Manual setup required:` and register rows 32 to 38. The rows say each `harness-runs/` copy is *"re-rendered from the template after the merge"*, but the step names only `init --upgrade`. `docs/development.md` says that command *"writes the outer-loop scripts and the profile and nothing else"*, and sends any other generated file through one forced self-adopt run. **Fix:** name that second route in the manual step, with the files `docs/development.md` says to restore afterwards.
- **`Top risks:` is four sentences** — story index. The writer's rule is 2 to 3 sentences. **Fix:** merge the first two.

## Nice to Have

- `task_5_plan.md`, second Verification bullet: `git grep -n "HOME: join(" -- cli/test` also prints `cli/test/registry-writer.test.mjs`, which sources the watcher with a moved `HOME` but never launches a run. Say that it needs no edit.
- `task_13_plan.md`, second Work bullet: `pnl_agent_flags` is already gone from the shipped scripts, so the "if … no longer exists" condition can be dropped and `host/agent_flags.py` → `session_args` named directly.
