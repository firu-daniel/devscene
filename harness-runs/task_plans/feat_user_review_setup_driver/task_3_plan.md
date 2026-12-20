### Task 3 — Run the UI-test plan update in every round, and the QA run only where a browser works

**Goal:** Make the user-review fixes flow update and commit the UI-test plan in a headless round too, while the QA run stays skipped there.

**Depends on:** Task 2, which defines the two ledger entries this flow flips. `RU` is the UI-test plan update. It is seeded `[-]` only when `phases.qa` is `false`. `R4` is the QA run. It is seeded `[-]` when `phases.qa` is `false` or the ledger's `remote-skipped:` line names `qa`.

**Constraints.** The engine session runs the update, whoever started the round. The update needs no dev server and no browser. The semi-autonomous flow runs the same core and keeps no ledger, so the core must state both gates without one. Keep the headings `## Phase QA — UI-test augment + QA loop`, `### QA.1+ Run the QA loop (Phase E, E.0–E.4)` and `## Override L — commit the QA.0 UI-test plan augment (autonomous fork only)`: other files cite them.

### Targets

- `plugin/instructions/user_review_fixes_instructions_core.md`
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/commands/branch-start-user-review-fix-autonomous.md`

**Work:**

- [ ] Core, `## Phase QA`: give each half its own gate.
  - **QA.0**, renamed `### QA.0 Update the UI-test plan`, runs whenever `phases.qa` is `true`, read from the ledger's `phases:` line where the flow keeps one. It is never skipped because the round is headless. It keeps today's dispatch prompt and outcome routes, and starts no dev server and no browser.
  - **QA.1+** is skipped when `phases.qa` is `false`, when `R4` is `[-]`, and on `no_ui`. A session that did not run QA.0 itself reads `no_ui` from `RU` `[x]` with no `<ui_test_index>` on disk.
  - Move the `<round>` resolution from QA.0 to the start of QA.1+, since only the QA run uses it, and correct the core's other mentions of where `<round>` is resolved.
- [ ] Core, `### D.2 Done summary`: add a bullet, **UI-test plan (QA.0)**, ahead of the QA bullet. Its arms: updated for this round's fixes, with the writer's `tests_count`; nothing to add; no plan, the branch renders no UI (`no_ui`); phase not enabled, with the authority the QA bullet names. Where the flow keeps no ledger, `git status --short -- <ui_test_index> <ui_test_files_dir>`, run right after the writer returns and before any commit, tells updated from nothing to add: any line means updated. A flow that keeps a ledger may have committed the update in an earlier session of the round, so its driving fork gives the rule instead (Override L, below), and the core says so.
- [ ] Fork, `## Override G`: add `RU` to the entries it flips and to the completion check's list. Flip it alone after QA.0 ends in `returned` (after `## Override L`'s commit) or `no_ui`. On `questions` or `blocker` it stays `[ ]` and the round parks; a resume runs QA.0 again with the answer. `R4` flips after the QA run passes or on `no_ui`. Neither is flipped when seeded `[-]`. Where `R4` is `[-]`, Phase QA ends at QA.0, so its dispatch-additions record is written before the `RU` flip; otherwise it stays before the `R4` flip.
- [ ] Fork, `## Override K` and `## Override L`.
  - Override K still replaces only the QA bullet, and its line still sends the reader to `/devscene:branch-qa-test <branch>` from a terminal. Where the branch has no UI-test index, it says instead that there is nothing to run because the branch renders no UI.
  - Override L adds how every session of this fork fills the new plan bullet at D.2, the one that ran QA.0 included, in place of the core's `git status` rule. In `git log --format=%s`, read newest first down to the first `chore: Add flow-progress ledger for <branch>`, a `chore: Add UI-test plan for <branch>` line means updated, even when this session's own QA.0 run changed no file: an earlier session may have committed the update and then parked on the writer's questions. None, with an index on disk, means nothing to add. No index means `no_ui`. Take `tests_count` from the writer's return where this session has one; otherwise say it is not available. The fork's closing section, `## What this file does NOT redefine`, names this replacement beside Override L's commit.
- [ ] Command `branch-start-user-review-fix-autonomous.md` step 7: state that with `phases.qa` on, Phase QA always updates the plan, and that only its QA run is skipped in a headless round. Correct any other line of the three targets that skips Phase QA whole for a headless round.

**Verification:**

- Walk the changed text for six rounds: headless with `phases.qa` on (QA.0 runs and commits, `RU` `[x]`, `R4` `[-]`, no server); from a terminal with it on (QA.0, then the QA run); `phases.qa` off (neither runs); `no_ui`; writer questions (parks, `RU` `[ ]`); and writer questions after files were written and committed, where the resumed session's QA.0 run changes no file (`RU` `[x]`, and the Done summary says updated, not nothing to add).
- `git grep -n "QA\.0" -- plugin` shows no citation that names a heading or step the core no longer has.
- The tree guards these files select pass.
