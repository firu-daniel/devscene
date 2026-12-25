# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix

1. **`task_17_plan.md` — the cut removes a literal that a registered tree guard requires in that file**
   Task 17 removes the per-entry steps and the needs-review line from `plugin/instructions/docs_orchestration_instructions_autonomous.md`. Step 1 of `## Per-entry loop` holds that file's only `Untrusted instruction not followed — `. `cli/test/untrusted-input-corpus.test.mjs` → the case *"untrusted_input.md — its headings once each, its literals at their homes only"* asserts that the plugin files carrying the literal are exactly `DOCS_ORCHESTRATION` and `untrusted_input.md`, and that `DOCS_ORCHESTRATION` carries it once. `devscene.config.json` → `treeGuards` registers the test over `plugin/**/*.md`, so Task 17's unit runs it. No task lists the test in its `### Targets`, and it lies outside the `plugin` layer, so the implementer may not edit it to pass. Confirmed by reading the test and by a grep for the literal; the test was not run.
   **Raised against:** "Remove everything else from it: the setup steps, the dispatch cap, the checklist format, the resume rule, the per-entry steps and routes, the needs-review line"
   **Must hold:** the tree guards that Task 17's change selects pass at Task 17's own commit, and no text without a reader is kept in the instruction file to make them pass.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 17 removes the per-entry steps and the needs-review line as told, then `test/untrusted-input-corpus.test.mjs` fails, because the docs instruction file no longer carries the report literal, and no task may edit that test.
   **Fix:** Add `cli/test/untrusted-input-corpus.test.mjs` to a `cli`-layer task that ships before Task 17 (a new small one, or Task 12 or 13 within its budget of 5 `Work:` bullets). It changes that case so that `untrusted_input.md` must carry the literal, the docs instruction file may carry it at most once, and no other plugin file may carry it. That passes before and after the cut. Name that task in Task 17's `**Depends on:**` line and say there that the literal goes. Update the readiness list if a task is added.

2. **`task_16_plan.md` — `commit_calls.md` cannot both declare `<MAIN_REPO>` and pass the main-checkout tree guard**
   The moved section spells `<MAIN_REPO>` in its commands, and `.claude/context/plugin.md` → `## The sections an asset carries` has every instruction file declare each runtime-derived token once in `## Resolved values`. The task says that the file takes the value from the citing flow, the way `prompt_injection_screen.md` does in a table row. `cli/test/main-repo-resolution-corpus.test.mjs` → *"every `<MAIN_REPO>` table row carries the literal-spelling sentence, the resolution module excepted"* compares every plugin file with a line starting `` | `<MAIN_REPO>` | `` against a closed set: the roster's binders, `prompt_injection_screen.md` and the resolution module. A row in `commit_calls.md` fails it with or without the sentence. Joining the roster is barred by the task's own verification, which forbids naming `main_repo_resolution.md`. The guard is registered over `plugin/**/*.md`, and no task edits the test. Confirmed by reading the test; it was not run.
   **Raised against:** "It takes `<MAIN_REPO>` from the citing flow and never resolves it again."
   **Must hold:** the task states how `commit_calls.md` declares `<MAIN_REPO>`, in a form that meets the `## Resolved values` convention and passes the tree guards at Task 16's own commit.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 16 gives `commit_calls.md` a `<MAIN_REPO>` row in its `## Resolved values` table, then `test/main-repo-resolution-corpus.test.mjs` fails on a file outside its closed set, and no task may edit that test.
   **Fix:** Choose one form and write it into the bullet. Either a `cli`-layer task that ships before Task 16 makes the test admit `plugin/instructions/commit_calls.md` as an inherited row beside `prompt_injection_screen.md`, both in the `main-repo-literal-spelling` case's expected set and in the row comparison, in a way that also passes while the file does not exist yet. Or Task 16 says that the file's `## Resolved values` section carries no `<MAIN_REPO>` row and states in prose that the citing flow's own row supplies the value.

## Should Fix

1. **Story index, `## Scope register` — sites that no derivation entry reaches.** All three command entries were re-run, and entry D was re-walked. Every site they reach is a row. These sites state something this branch changes, or are changed by it, and no entry reaches them:
   - `plugin/instructions/prompt_injection_screen.md` ("the docs engine included", "The docs engine records nothing"): Task 18 already changes it, but it has no row.
   - `plugin/instructions/untrusted_input.md` → `## Where a report goes`, the `docs-writer` row ("the docs orchestrator copies it into"): for a docs catalog run the flow host now does this on both routes.
   - `plugin/instructions/plan_orchestration_instructions_autonomous.md` ("The exception is the docs flows' free-form commits"): after this branch only the docs phase makes such commits.

   Corrected entry A, strictly wider than the one on the page: add `|docs engine|docs orchestrator|docs flows` to its pattern and keep its pathspecs. Run that way it reaches these three. Any other file it newly reaches also needs a row; `docs/remote-execution.md` has one already.

2. **`task_9_plan.md` — archiving ignores what the engine holds back.** "archive the pairs that were answered when it began" takes every answered pair. On a park at a held push, `run_engine` returns in `EngineOutcome.held` the pairs the drive did not use, and the watcher leaves those in place on a headless run. A STOP that ends the drive before the held-push check also archives an answered held push unused, so the next `run` makes its check without `confirm`. State which pairs are archived in terms of `consumed` and `held`, or say why a docs catalog run needs neither.

3. **`task_17_plan.md` and `task_20_plan.md` — a roster entry goes stale between two commits.** Task 17 ends the docs flow's use of `dispatch_discipline_instructions.md`, and Task 20 corrects the closed list in `docs/instruction-files.md` three tasks later. That document asks for both in the same change. No tree guard holds this list, so nothing fails. Task 17 could name Task 20 as the task that corrects it.
