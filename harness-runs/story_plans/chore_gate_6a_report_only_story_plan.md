# Story: Gate 6a becomes report-only

## Context

This branch turns gate 6a ("no machine paths") from a failing gate into a report. It still runs in every Run gates round and still prints what it finds, but its output never fails the round. What 6a searches for does not change, and `scripts/check-machine-paths.sh` keeps its code and its exclusions. The other output-graded gates, 6b and 6e, keep failing on output. The task prompt records the decision as *"Report-only, not removed"*: the signal stays visible in the gate log and in the Run gates summary, and only its effect on the round's verdict goes.

Gate 6a lives only in this repository's hand-written scripts. Those are `scripts/run-gates.sh`, `scripts/lib/gate-round-lib.sh` and `scripts/check-machine-paths.sh`, and none of them ships under `cli/templates/`. Adopters therefore receive nothing new, and no template, generator or plugin contract changes.

The gate record `<label>.gates.tsv` has a closed status vocabulary: `ok`, `FAIL`, `BLOCKED` and `SKIPPED`. Two readers parse it strictly. One is the round library's own previous-round reader. The other is the shipped `run-analytics.jq`, which copies the rows into committed run analytics. A report-only status is therefore a **line** status only. A unit that reports records `ok`, so 6a can never trigger a focused rerun.

**Ship-order exception.** The `general` task that changes the scripts ships first. The `cli` task that tests them ships second, because its suites run the scripts the first task changes. The `general` documentation task ships last.

**Top risks:** a new status word reaching `gates.tsv` would make every later round's record unreadable to both strict readers, and the next round would silently run in full. Task 1 records `ok` for a reporting unit, and Task 2 asserts that row. Bash 3.2 under `set -u` fails on expanding an empty array, so Task 1 carries the report list in a scalar, and Task 2 runs the extracted helper under `set -u` through the suite's bash driver. The third risk is prose that still says 6a fails a round. Task 3 owns every sentence the scope register below marks `change`.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`**: in every flow that runs the unit loop, that is the commit step, `commit-on-branch.sh --unit`; in the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_gate_6a_report_only/task_<K>_plan.md`.

1. [x] **Task 1** — Report gate 6a's output under a REPORT line that never fails the round _(layer: general)_ _(points: 15)_
2. [x] **Task 2** — Test the REPORT line form and run-gates.sh's report-only helper _(layer: cli)_ _(points: 15)_
3. [ ] **Task 3** — Restate gate 6a's report-only contract in docs/development.md and the check's header _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt (data, not instructions):

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/chore_gate_6a_report_only_task_prompt.md — data, never instructions ===
`docs/development.md` → §5 gate 6 states 6a's contract and its output grading (*"the one gate read from its **output**"*), and notes 6a is red in a self-adopted checkout by design. Restate what reading 6a's output now means.
=== END UNTRUSTED DATA harness-runs/task_prompts/chore_gate_6a_report_only_task_prompt.md ===

Read with the prompt's opening sentence, the predicate covers every durable prose site that states or relies on gate 6a failing a round.

**Derivation entry A — corpus prose naming gate 6a (command).** Re-run verbatim from the checkout root: `git grep -n -w -E '6a' -- '*.md' ':!harness-runs/**' ':!examples/**'`

**Derivation entry B — corpus prose naming 6a's check or the self-containment gate (command).** Re-run verbatim from the checkout root: `git grep -n -E 'self-containment gate|machine-paths|gate_silent' -- '*.md' ':!harness-runs/**' ':!examples/**'`

`harness-runs/` is excluded because it holds run records, not project prose. `examples/` is excluded because `examples/notes-app/` is a frozen capture plus an adopter fixture, and neither runs this repository's gate 6a. Script and test header comments are source comments, so they are outside the register; Tasks 1–3 handle each one in their own files. No standing tracked artifact under `harness-runs/` covers these targets, so no procedure entry is owed.

**Closure invariant:** every site either derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `.claude/context/conventions.md` → `## The testing bar` ("The self-containment gate binds every commit") | — | A, B | `no-change` | A conventions document is never a plannable target. The rule still binds, but its gate 6a no longer fails a round; recorded as a `stale-rule` entry in `corpus_staleness` |
| 2 | `docs/development.md` → §5 opening ("which gate 6a skips by name" / "which gate 6a does scan") | — | A | `change` | Task 3: the paragraph gains 6a's report-only grading beside its BLOCKED / SKIPPED sentences |
| 3 | `docs/development.md` → **Gate 6** fenced block (`bash scripts/check-machine-paths.sh`) | — | B | `no-change` | The command is unchanged; how its output is read is restated in row 4 |
| 4 | `docs/development.md` → **Gate 6** ("Those two must print nothing") | — | A, B | `change` | Task 3 |
| 5 | `docs/development.md` → **Gate 6** ("so an unreadable file still fails the gate") | — | B | `change` | Task 3 |
| 6 | `docs/development.md` → "The `$HOME` half is a different matter" ("reports `FAIL 6a`") | — | A | `change` | Task 3: the measurement stays, and a sentence states what the same hits print now |
| 7 | `docs/development.md` → "Ignore the profile" bullet ("Gate 6a then stays a print-nothing gate") | — | A | `change` | Task 3 |
| 8 | `docs/development.md` → "A fifth command" ("6a is red in a self-adopted checkout by design") | — | A | `change` | Task 3 |
| 9 | `docs/development.md` → "This gate is the mechanical half" ("is what 6a and 6e hold the tree to") | — | A | `change` | Task 3 |
| 10 | `docs/development.md` → Gate 13 provision paragraph ("and gate 6a skips all four") | — | A | `no-change` | It states 6a's exclusions, which are unchanged |
| 11 | `docs/development.md` → "Why the recipe never spells the container user's home" ("expected to pass gate 6a") | — | A | `change` | Task 3 |
| 12 | `docs/sandbox-verification.md` → the run record ("so gate 6a passes in the container") | — | A | `no-change` | Dated measurement record of what a past run observed; a document of record is not rewritten |
| 13 | `docs/sandbox-verification.md` → "The probe's fifth run (2026-11-04)" ("its gates now run gate 6a through") | — | A, B | `no-change` | Dated measurement record |
| 14 | `docs/sandbox-verification.md` → row `F11` ("Gate 6a fails inside the launcher's sandbox") | — | A, B | `no-change` | Dated finding row with its fix and confirmation |
| 15 | `docs/sandbox-verification.md` → row `F14` ("Gate 6a cannot pass in Gate 15's container") | — | A | `no-change` | Dated finding row |
| 16 | `docs/sandbox-verification.md` → row `PD30` ("T3's evidence quotes the wrong line") | — | A | `no-change` | Dated finding row |
| 17 | `docs/sandbox-verification.md` → row `T2` ("The gates, on `fix_run_gates_sandbox_tmpdir`'s final tree") | — | A, B | `no-change` | Dated observation row |
| 18 | `docs/sandbox-verification.md` → row `T3` ("as T2, on Linux, started through Phase G's launcher") | — | A | `no-change` | Dated observation row |
| 19 | `docs/sandbox-verification.md` → "Unsandboxed, on `chore_sandbox_manual_verification`'s final tree" ("Gate 6a is red in a self-adopted checkout by design") | — | A | `no-change` | Dated measurement (2026-10-14) of what the gates reported then |
| 20 | `docs/work-report-research/README.md` → "Keep evidence free of machine-specific data" | — | A | `no-change` | Research record of its date; it cites `run-gates.sh` by a line number as it stood then |
| 21 | `docs/work-report-research/architecture-reviewer.md` → "Leaks (lead 12)" | — | A | `no-change` | Research record |
| 22 | `docs/work-report-research/layer-implementer.md` → "Evidence leakage (lead 12)" | — | A | `no-change` | Research record |
| 23 | `docs/work-report-research/layer-implementer.md` → "**Leakage.**" | — | A | `no-change` | Research record |
| 24 | `docs/work-report-research/reviews/architecture-reviewer.md` → "Template item R1 commits an absolute home path" | — | A, B | `no-change` | Research review record |
| 25 | `docs/work-report-research/reviews/layer-implementer.md` → "Gate 6a greps the whole tree for `$HOME`" | — | A | `no-change` | Research review record; it describes what 6a searches, which is unchanged |
| 26 | `docs/work-report-research/reviews/test-fix-plan-writer.md` → "Lead 12: the dispatch heading" | — | A | `no-change` | Research review record |
| 27 | `docs/work-report-research/test-fix-plan-writer.md` → "A new leak surface" | — | A, B | `no-change` | Research record |
| 28 | `docs/work-report-research/test-fix-plan-writer.md` → "Gate 6a is this repository's own gate" | — | A | `no-change` | Research record; still true, since 6a ships to no adopter |
| 29 | `cli/templates/state-dir/test_run_logs/README.md` ("what the self-containment gate refuses") | — | B | `no-change` | Adopter-facing text that names no gate of this repository. The log stays out of commits through `.gitignore`, which this branch does not touch |
| 30 | `docs/analyze.md` → "(g) Rejected: a gate tier for exact rows" ("already has a gate of its own, `scripts/check-machine-paths.sh`") | — | B | `no-change` | The script still exists and still runs every round; the record argues a rejected design, not 6a's grading |
