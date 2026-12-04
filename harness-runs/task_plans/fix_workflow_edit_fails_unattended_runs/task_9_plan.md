### Task 9 — Correct the adopter docs that say a workflow-editing run fails

**Goal:** Bring the two current-behaviour statements in `docs/` that say a run whose task edits `.github/workflows/` is marked `failed` at its first push in line with what the plugin now does: a planned workflow change is a workflow park point, the run parks with the exact change, the owner applies and pushes it by hand, and the run resumes and checks it — while a change that reaches the push anyway still fails the run, because the guard is unchanged.

**Depends on:** Tasks 1, 2 and 4, whose behaviour this task documents and does not change:

- **Task 2** — `plugin/agents/task-plan-writer.md` → `## Process` step 5, the **`**Workflow edits:**`** item: a change under the repository root's `.github/workflows/` is never a task target; it is planned as a workflow park point, its own readiness entry after the tasks it needs, whose per-task file states the exact change under `### Workflow change (applied by hand)` and changes no file.
- **Task 1** — `plugin/agents/layer-implementer.md` → **A workflow park point, in every mode.**: the implementer writes nothing, returns `implemented` once the change is on the branch tip, and otherwise a `blocker` opening `workflow park point: `.
- **Task 4** — `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `` ### `<escalate>` — the clarification reroute `` → **A workflow park point.**: the run parks with a question carrying the per-task file's section verbatim and the hand route — in a local run, check the branch out in the main checkout, commit the change on top of its tip, push it by hand and switch the main checkout back off the branch before answering; in a job, commit on the branch in any checkout and push it by hand — and the resumed run re-checks the tip.

This is a catch-all task and ships last because it describes what the six `plugin` tasks built; it does not touch `devscene.config.json` (Task 8) or the static check (Task 7).

### Targets

- `docs/remote-execution.md` — `## 11. Security`, the bullet opening *"Workflow edits are supervised-only, in every unattended run"*.
- `docs/github-issue-trigger.md` — `## 4. What the labeller vouches for`, the bullet opening *"**A task that edits `.github/workflows/*` cannot push that edit with the job's own token.**"*

**Work:**

- [ ] `docs/remote-execution.md` → `## 11. Security`: after the bullet's statement of the refusal and its two reasons, add that a plan never puts such an edit in a task's commit: it gives the change a step of its own, and the run parks at that step with the exact change for the owner to apply and push by hand, then resumes and checks it on the branch tip, in a local run and in a job alike; keep the existing sentence that a commit which still reaches the push fails the run, now framed as what happens when one does. Cite the three plugin anchors above by repo-relative path plus heading or label.
- [ ] `docs/github-issue-trigger.md` → that bullet: replace *"A run started from an issue whose task edits one is marked `failed` at its first push, with a `Push refused` annotation …"* with the park-point behaviour for a planned edit, keeping the `failed`-at-first-push outcome and its `Push refused` annotation as the behaviour of an edit that reaches the push anyway; keep the S1 measurement and the pointer to `remote-execution.md` → `## 11. Security` as they are.
- [ ] Leave `docs/remote-execution.md` → `### Upgrading`'s *"What it changes for you"* bullet, `docs/github-run-control.md` and every research record unchanged: the story index's `## Scope register` records why each stays.

**Verification:**

- `git diff --stat -- docs` lists the two targeted files and no other, and `git diff -- docs` shows changes inside the two targeted bullets only.
- The new prose names the behaviour in the terms an adopter already has — the run *parks*, a *clarification question*, the *branch tip* — and introduces no plugin-internal label such as *workflow park point* (`harness-runs/lessons.md` → `## Adopter-facing documentation`, *"Name an adopter-facing surface with the term adopters already arrive with"*); a cited plugin anchor's own label, quoted as an anchor, is not prose.
- Each plugin anchor the new text cites resolves: `grep -n 'Workflow edits:' plugin/agents/task-plan-writer.md`, `grep -n 'A workflow park point, in every mode' plugin/agents/layer-implementer.md`, `grep -n 'A workflow park point\.' plugin/instructions/plan_orchestration_instructions_autonomous.md`.
- Read the two edited bullets against the story index's `## Scope register` rows 4 and 6: each now holds for a planned edit and for one that reaches the push, and neither claims a job or a local run behaves differently from the other.
- Neither edited bullet names a command inline: any command an adopter is to run sits in its own fenced block, one per line (`harness-runs/lessons.md` → `## Adopter-facing documentation`).
- `grep -rn 'marked .failed. at its first push' docs` finds no sentence that still applies that outcome to a planned workflow edit.
