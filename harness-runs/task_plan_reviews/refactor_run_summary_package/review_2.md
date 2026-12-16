# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **Story index (`refactor_run_summary_package_story_plan.md`) → `## Scope register`, row 25, and `task_9_plan.md`: no `layers` entry on this branch means no layer document states the command for the new guards.** This round leaves the `layers` entry out (`task_16_plan.md` → **Where this layer stops.**). As a result, `devscene-run-report/` files stay with the catch-all `general` layer for the whole branch, not only until Task 16. `<test_file_cmd>` is read from the dispatched layer's document or the catch-all's (`${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## Resolved values`). The catch-all's document, `.claude/context/conventions.md`, gives the Python form only by reference: *"in a Python layer it goes through `scripts/python-service.sh`, in the form that layer's document gives"*. So a later catch-all unit that edits `devscene-run-report/src/**` (in this plan, only a review-fix unit, since no task after Task 9 does) takes point 7's skip for `tests/test_boundary.py` / `tests/test_layers.py` and does not run them. Gate 13m still runs them in every Run gates round. Row 25's reason, *"whose one-file command is that package's `python-service.sh` row"*, sets that against `harness-runs/lessons.md` → `## Tests and tree guards`, but the rule asks for *"the single-file command of every layer whose files its `covers` glob matches"*, and here that layer is `general`. Fix the reason so it states the gap, and name the missing command in the `undescribed-layer` entry as something the maintainer's document must state.
2. **Story index → `## Scope register`: the corpus-files command still misses the backtick-only spelling of the two-member claim (disposition ii; carried over from round 1).** Re-running with the wider pattern `graphscene.{0,2} and .{0,2}devscene-flow-host` reaches these sites, which no current row covers:
   - `docs/cli.md`, the paragraph naming *"its members `graphscene` and `devscene-flow-host`"*. It is separate from row 17's table row.
   - `.claude/context/conventions.md` → `## Shared code, and where it lives`. This is a conventions-document site, so it takes `no-change` plus `stale-rule`.
   - `docs/development.md` → **Gate 13**, *"`graphscene` and `devscene-flow-host` are members of the uv workspace"*. Task 16's `Work:` already changes it.

   Corrected derivation entry: add that alternative to the existing `-E` pattern. Separately, the procedure entry's rule *"names … a port's outputs"* also reaches `harness-runs/lessons.md` → `## Ports and parallel implementations`, *"A client-visible divergence from the implementation being ported is justified only by …"*. That rule has no row.
3. **`task_4_plan.md`, `task_5_plan.md` — the no-change path names `implemented` where `${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → `### Return fields` uses `park_point_landed` (carried over from round 1).**

## Nice to Have
1. **`task_1_plan.md`** — *"A reviewer grading this unit against `## The internal layers` should treat the deviation as recorded there."* This is addressed to a reviewer, not the implementer. It traces to `branch-reviewer.md`'s rule that a falsified conventions rule is a `corpus_staleness` entry, *"never a finding"*, so it passes the laundering check, but it does not belong in a task file read by an implementer.
