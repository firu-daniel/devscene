`fix_workflow_edit_fails_unattended_runs` makes an unattended run handle a planned CI workflow edit without failing. Today such a run always fails at that task's push, and the work in that task's commit is lost with the runner.

**Severity:** Medium.

## Problem

`push-branch.sh` refuses to push any commit that touches `.github/workflows/`, because a workflow edit is supervised-only. Nothing upstream of the push knows that rule:

1. **The conventions documents don't state it.** `/devscene:analyze` writes `.github/workflows/` into a layer's scope (in the adopter below, the `general` layer in `.claude/context/conventions.md` → `## Layers`). It doesn't say that an unattended run can't push an edit there. So the planner treats `checks.yml` like any other file in the layer.
2. **The task plan writer and reviewer don't catch it.** The plan put the CI steps inside a task, and the reviewer passed it.
3. **The failure only shows up at the push, after the task's work is done.** The run ends `failed`. The refused commit lives only in the runner's checkout and is gone when the job ends.

## Evidence (firu-daniel/devscenestudio, CLI 0.7.1, 2026-12-04)

- Run branch `renderer_guards_window_studio_lint_ban_no_fixture_code_in_th`, its pull request in that repository, Actions run `47318217686`. Tasks 1 and 2 pushed. Task 3's plan said "`.github/workflows/checks.yml`: add four steps", and its commit was refused: `push-branch.sh: refusing to push: the commits to send change a file under .github/workflows/, and a workflow edit is supervised-only; nothing was pushed`, first path `.github/workflows/checks.yml`. `status.json`: `status: failed`, `decision: stop`.
- Recovery: Task 3 was redone and pushed by hand, then the run was resumed with a direct `devscene-run.yml` dispatch (`action=run`, `resume=pause`, `chain=0`, Actions run `47325388089`). That works on a `failed` bundle (the job logs "resumes after a job that did not pause … no pause note"). The `@dev-scene resume` control verb refuses `failed`, though, so the Actions form is the only route, and the failure comment doesn't mention it.
- The adopter recorded a stopgap lesson in `devscene/lessons.md` (`## Run scope`) and plans to move it into its conventions document.

## Leads

_Starting points, not requirements. The planning session decides what holds. Found on a remote run from the run's `harness-state` artifact, its job log and the pull request timeline; re-verify against the current code._

- **Conventions documents.** When a layer's scope covers `.github/workflows/`, `/devscene:analyze` (conventions writer and reviewer) writes the supervised-only rule into the document that owns that layer, as a rule of its own. It isn't a pointer to the lessons ledger. The rule: an unattended run never commits a workflow edit; the task commits everything else, then the run parks with a clarification question that carries the exact workflow change, the owner applies and pushes it by hand, and the run resumes on the answer and checks the pushed change on the branch tip.
- **Planning.** The task plan writer plans any `.github/workflows/` change as such a park point, and the task plan reviewer fails a plan that puts one in a task's commit.
- **Optional.** The `failed` comment for a push refused over workflow edits names the way on: push the change by hand, then dispatch the run workflow with `resume=pause`.
