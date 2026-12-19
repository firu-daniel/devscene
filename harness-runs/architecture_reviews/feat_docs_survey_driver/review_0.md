# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_5_plan.md` — the target list's text is rendered in `records`, from strings in code** — cites `.claude/context/devscene-flow-host.md` → `## Shared code and constants` (*"Prose a `host` step writes or sends — a park body, an agent prompt, a ledger or digest block — is a `.md` template in a `<area>_templates/` directory beside its module"*) and `## The internal layers`, and `harness-runs/lessons.md` → `## Code structure` (*"Never hold it as string literals joined in code"*).
   The task puts `SurveyTarget`, `targets_section`, `nothing_section` and `with_section` in `records/docs_targets.py` and names no template file. Their output is a committed markdown document: a title, a section heading, the `surveyed` / `result` / `reason` lines and the entry blocks. Two rules are broken:
   - The document's text belongs in `.md` package data beside a `host` module. The ledger (`host/ledger_creation.py` with `host/ledger_templates/task.md`) and the digest (`host/clarification_digest.py` with `host/digest_templates/block.md`) are both built this way.
   - `records` reads records into plain values. Besides that it holds only the helpers a writer applies before it writes: `replace_file`, the machine-path rewrite and `one_line` (`records/__init__.py`). Composing the record is the writer's work, and the writer here is the `host` step of Tasks 8 and 9.
   **Raised against:** "Add the builders, in the format of `plugin/instructions/docs_phase_instructions.md` → `## The target list`"
   **Must hold:** `records/docs_targets.py` only reads and parses the list and owns the literals it matches. The list's text is composed by a `host` module from `.md` templates in a `<area>_templates/` directory beside it, read through `importlib.resources`, with only the substituted values in code.
   **Class:** Broken contract
   **Failure:** If the implementer follows the "Add the builders" bullet of Task 5, then `records/docs_targets.py` renders a committed markdown document from string literals in the layer that only reads records, and no template file exists under `host/`.
   **Fix:** In `task_5_plan.md`:
   - Keep the reader, `parse_docs_targets`, `has_survey_section` and the constants in `records/docs_targets.py`.
   - Move `SurveyTarget` and the three builders, with their `ValueError` checks, to a new `host` module, for example `host/docs_target_list.py`. Give it templates such as `host/docs_survey_templates/section_targets.md`, `target.md` and `section_none.md`, a template-directory `Final`, and its own test file. Add all of these to `### Targets`. Keep the round-trip case in that suite.
   - Import the list's shared literals from `records/docs_targets.py`.

   Then carry the move through the files that name the builders:
   - `task_8_plan.md` and `task_9_plan.md`: the **Depends on** entries.
   - `task_13_plan.md`: "`records/docs_targets.py` reads and builds the list", and the module list.
   - `task_16_plan.md`: "the format's reader and builder is now …".
   - `task_14_plan.md`: `devscene-run-report/tests/` may import only `devscene_flow_host.records` (`.claude/context/devscene-run-report.md` → `## What it may depend on`), so its two new cases commit the driver's list as literal text. The flow host's round-trip case proves that the builders produce that text.

## Should Fix
1. **`task_6_plan.md` — the `docs.root` reader does not say whether a bash reader exists.** `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` requires a record reader's docstring to name its bash reader, or to state there is none and whose shape it follows. The task only asks for the keys to be counted and named. A search of `cli/templates/scripts` found no reader of `docs.root`, so ask the docstring to say that and to name `schemas/devscene.config.schema.json` as the shape.
2. **`task_9_plan.md` — the artifact kind is not given a `Final`.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: *"A host module names the artifact kind it commits as a `Final`"*, as `CLARIFICATION_DIGEST_ARTIFACT` does. Ask for `DOCS_TARGETS_ARTIFACT: Final = "docs-targets"` in `host/docs_survey_step.py`.
3. **`task_7_plan.md` — a second way to resolve the branch's base.** `records/unit_commits.py` → `read_branch_commits` already falls back from `origin/<default_branch>` to `<default_branch>` and returns the ref it used as `BranchCommits.base`. `.claude/context/conventions.md` → `### Where a new responsibility goes` says to import the owner rather than add a copy. Use that value, or have the task say why `git rev-parse --verify` is needed instead.
4. **`task_13_plan.md` — the README's Records paragraph is left out.** `devscene-flow-host/README.md` → **Records.** says `read_config` reads `defaultBranch`, `stateDir`, `scriptsDir`, `phases` and `layers` *"only"*. Task 6 adds `docs.root`, and no task corrects that sentence.
5. **`task_15_plan.md` — the verification runs gate 3's driver.** `node schemas/validate.mjs validate … task_docs_survey.graph.json` is the script behind gate leg `3g`. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 bars a plan from naming a gate script. It is not graded Must Fix because the command checks one file, not the gate, and earlier plans in `harness-runs/task_plans/` carry the same bullet. At least one implementer (`feat_skeptic_review_driver` Task 1) declined to run it on this ground. Replace it with a read of the `-d` entry in `package.json`, and leave the validation to the Run gates phase.
