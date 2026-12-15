# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
- **Scope register, disposition (ii): a site no derivation entry reaches** (story index, `refactor_python_workspace_layout_story_plan.md`). The revision changed the target set, so the derivation duty was re-run in full. Both entries were executed: the command entry verbatim, and the procedure entry's `grep -nE '^## |^- ' harness-runs/lessons.md`, whose decision rule reaches no ledger rule. Every site the command entry reaches is a row (1–21). The gap raised in rounds 0 and 1 is still open. `cli/templates/scripts/README.md` says `flow-host-provision.sh` "builds the flow walker's environment with `uv sync --frozen --no-dev --no-editable`" and that `<scriptsDir>/python/` "carries the two packages it syncs from, `graphscene/` and `devscene-flow-host/`". After Task 6 the script runs `uv lock --check --offline` and then `uv sync --frozen --all-packages --no-dev --no-editable` against the workspace root, beside the root `pyproject.toml` and `uv.lock`. Neither entry reaches the file, and there is no row for it. The sentence describes the tool and gives no step that now fails, so this is not a Must Fix.
  - A corrected derivation entry, strictly wider than the one on the page: add `|no-editable` to the command entry's `-E` alternation. Run today, the added alternative newly reaches `cli/templates/scripts/README.md` alone. Its other hit, `docs/cli.md` → **Building the flow walker's environment is a post-plan step too**, is already row 17.
  - Add a `change` row for the README. Its owner would be Task 6, which owns the script, or Task 5, which already edits `cli/templates/README.md`.

## Nice to Have
- `task_6_plan.md` → `**Verification:**`: the third and fourth bullets still run together on one line ("has no hits.- `bash -n` passes on each edited `.sh`"). Split them.
- Story index, `## Scope register` row 20a: the `Evidence` cell holds the reason the site is a target, not what a derivation matched, because neither entry reaches the site. The reason would sit better in the last column, with the `Evidence` cell reading `—`.
