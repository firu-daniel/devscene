# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_6_plan.md` — the `docs.root` reader does not say whether a bash reader exists.** `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` requires a record reader's docstring to name its bash reader, or to state there is none and whose shape it follows. The task only asks for the keys to be counted and named. A search of `cli/templates/scripts` for `docs.root` found no reader, so ask the docstring to say that and to name `schemas/devscene.config.schema.json` as the shape.
2. **`task_9_plan.md` — the artifact kind is not given a `Final`.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: *"A host module names the artifact kind it commits as a `Final`"*, as `host/clarification_digest_step.py` → `CLARIFICATION_DIGEST_ARTIFACT` does. Ask for `DOCS_TARGETS_ARTIFACT: Final = "docs-targets"` in `host/docs_survey_step.py`.
3. **`task_7_plan.md` — a second way to resolve the branch's base.** `records/unit_commits.py` → `read_branch_commits` already falls back from `origin/<default_branch>` to `<default_branch>` and returns the ref it used as `BranchCommits.base`. `.claude/context/conventions.md` → `### Where a new responsibility goes` says to import the owner rather than add a copy. Use that value, or have the task say why `git rev-parse --verify` is needed instead.
4. **`task_13_plan.md` — the README's Records paragraph is left out.** `devscene-flow-host/README.md` → **Records.** says `read_config` reads `defaultBranch`, `stateDir`, `scriptsDir`, `phases` and `layers` *"only"*. Task 6 adds `docs.root`, and no task corrects that sentence.
5. **`task_15_plan.md` — the verification runs the program behind gate leg `3g`.** `node schemas/validate.mjs validate … task_docs_survey.graph.json` is the command `npm run validate:graphscene-schema` runs, here over one file. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 bars a plan from naming a gate script. It is not graded Must Fix because the command checks one graph and is neither the gate nor a test file. Replace it with a read of the new `-d` entry in `package.json`, and leave the validation to the Run gates phase.

## Nice to Have
1. **`task_8_plan.md` — the cleaning of agent text gets another copy.** The task rebuilds what `host/clarification_digest_step.py` → `_cleaner` does. `.claude/context/conventions.md` → `### Where a new responsibility goes` asks for an owner to be imported rather than copied. Consider one shared `host` helper that both modules call.
