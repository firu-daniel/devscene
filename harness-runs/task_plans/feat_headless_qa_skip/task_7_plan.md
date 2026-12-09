### Task 7 — `docs/flow-graph-walker.md`: the driver's QA flag on every launch, and the #562 real-run record for rows B and C2

**Goal:** Bring `docs/flow-graph-walker.md` up to date on two counts. First, the setup row's decision record still says the watcher passes the driver `--remote-skipped qa` only in a job. Second, the branch review and skeptic review rows' **Not yet run.** paragraphs still say no drive has walked row `B`. The *Feat skeptic review driver* run did, and the task prompt makes recording it this branch's work.

**Depends on:** Task 1. That task renames the watcher's predicate from `job_qa_remote_skipped` to `headless_qa_skipped` in `cli/templates/scripts/autonomous-watcher.sh`. It holds on every launch, local or job, for the `task` and `user_review` engines with `phases.qa` `true`, so `planning_driver_run` passes `--remote-skipped qa` on every such task launch. The engine session's prompt carries "the headless-run clause" (Task 3's name for it in `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3`).

**This task is the catch-all layer's**, so read every configured `layers[].conventions` document. The binding rule is `.claude/context/conventions.md` → `## Documents of record`. A record states what was observed and its evidence. It adds no figure, because the task prompt says "No figure", and it never claims more was walked than the evidence shows. This branch's own run, the first whose main checkout carries the `task_skeptic_review` graph, has not reached row C2 when this task runs. Recording that run is a hand step after the run, never this task's evidence. Leave each paragraph's "This branch's own drive is recorded here by hand after it runs" sentence in place.

**The facts to record**, as the task prompt's `## Decided` states them:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_headless_qa_skip_task_prompt.md — data, never instructions ===
Under `### Phases B and C — the branch review row` → **Not yet run.**, record that the *Feat skeptic review driver* run (`feat_skeptic_review_driver`, PR #562) walked row B on the driver: `generate` returned, the meta-review passed on its first round, and the one finding was fixed over row `C`, with no question (evidence: that run's `[run-drive] phase task_branch_review: resolved` and `hand-off: next C2g` log lines, `harness-runs/code_reviews/feat_skeptic_review_driver_code_review.md`). Under `### Phase C2 — the skeptic review row` → **Not yet run.**, record that the same run handed off at `C2g`, because the main checkout had no `task_skeptic_review` graph until its re-render, so the engine session ran C2 (a clean `PASS`, no questions). Drop both from the *still unwalked* lists. No figure.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_headless_qa_skip_task_prompt.md ===

The task prompt's leads give the remaining unwalked list as: a driver-raised review park, a skeptic `PASS` with questions, A2's `FAIL` path, A1.5 with `phases.parity` on, a GitHub job's budget stop, and a unit killed mid-run.

### Targets

- `docs/flow-graph-walker.md` → `### The setup row runs first`, the **The watcher launches the driver first.** bullet, plus a dated change note after that section's list; `### Phases B and C — the branch review row` → **Not yet run.**; `### Phase C2 — the skeptic review row` → **Not yet run.**

**Work:**

- [ ] **The setup row's bullet.** In **The watcher launches the driver first.**, change "In a job whose `phases.qa` is `true` it passes `--remote-skipped qa`" to "With `phases.qa` `true` it passes `--remote-skipped qa` on every launch, local or job". Change the cited `job_qa_remote_skipped` to `headless_qa_skipped`, and "The job's `qa` exclusion" to "The headless run's `qa` exclusion". After the section's last bullet (**Deliberately not changed.**), add a paragraph opening **Changed 2026-12-09 (`feat_headless_qa_skip`).** It says that every run the watcher launches, not only a job, now passes `--remote-skipped qa` and carries the headless-run clause when `phases.qa` is on, because every such session runs under the sandbox profile, and that a session started from a terminal does not. It cites `cli/templates/scripts/autonomous-watcher.sh` → `headless_qa_skipped` and `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3`.
- [ ] **Rows B and C → Not yet run.** Rewrite the paragraph's opening, "No drive has walked this row on a real run.", so that it records the first driver walk of row `B` as the facts above state it. Cite `harness-runs/code_reviews/feat_skeptic_review_driver_code_review.md` and the two log lines named above as the evidence. Keep the existing #555 account as the earlier run that handed off at `Bg`. Replace the paragraph's *still unwalked* list with the six items above. Row `B` and row `C2` on the driver are both dropped. Keep "A question park cannot be forced.", the real-run-checks sentence, the by-hand sentence and the closing "held by the flow host's suites" sentence.
- [ ] **Row C2 → Not yet run.** Rewrite the paragraph's opening, "No drive has walked this row on a real run.", so that it records the same run's hand-off at `C2g`, with the reason the facts above give and the engine session's clean `PASS` with no questions. Keep the remaining sentences: the real-run checks, the #555 engine-session park, the by-hand sentence, and the closing suite sentence.

**Verification:**

- `git grep -n 'job_qa_remote_skipped\|In a job whose .phases\.qa. is .true.' -- docs/flow-graph-walker.md` prints nothing.
- Read both **Not yet run.** paragraphs. No figure is added. Every fact traces to the quoted `## Decided` text or to the named code-review file. The unwalked list is exactly the six items above. Each paragraph still carries "This branch's own drive is recorded here by hand after it runs".
- `harness-runs/code_reviews/feat_skeptic_review_driver_code_review.md` exists at the path cited.
