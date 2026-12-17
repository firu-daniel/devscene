# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_3_plan.md` — the cut of `Accuracy first.` is not tested against the plan's own clash-resolution rule.** The `## What to verify` bullet replaces `Accuracy first. Each check names its own exemptions` with `Each check names its own exemptions`. `task_7_plan.md` keeps `docs-writer.md`'s `Accuracy beats completeness beats prose.` because it settles which rule wins. In `conventions-reviewer.md`, `Accuracy first.` sits in front of a check list that grades accuracy alongside completeness (check (5), `demand_set` coverage) and prose (check (18)). So the sentence can be read as the same kind of precedence statement. The plan cuts it without saying why it is not one. I could not name a run where the reviewer grades differently without it, so this is not a Must Fix. **Fix:** in `task_3_plan.md`, either keep `Accuracy first.` or say in the bullet why it decides no clash between checks.

## Nice to Have

1. **`docs/development.md` — the gate-criterion clauses that mirror `conventions-reviewer.md` check (3) and check (14).** Scope-register row 22 records `which anticipates output rather than evidencing it` as `no-change` because it is not a copy. That holds: the docs sentence is worded differently ("graded against … the failure" against "supported only by … the finding"), and it stays true after the cut. The same is true of the `lexical` sentence Task 3 rewords in check (14). Each is an adapted mirror rather than a copy, so the decided copy rule does not reach either. The reason cell could say so, so a later reader does not re-raise it.

## Checked and holding (record only)

- Story index: `## Context` is 391 words by the step 7 (a) `awk` command, under the 500-word cap. It names tasks by number only in `Top risks:`. `## Phase 2 Readiness — Ordered Fix List` sits directly after Context, with nine well-formed single-layer `plugin` entries, each at or under 20 points. `## Scope register` is present and in position, and no `## Tasks` section exists.
- Index↔file: there are nine readiness entries and nine `task_<N>_plan.md` files, matched 1:1. Every per-task file has `### Task N — <title>`, **Goal**, `### Targets`, a `**Work:**` list of at most 5 bullets, and `**Verification:**`. Every task editing a file Task 1 also edits says `**Depends on:** Task 1`, and Task 6's link to Task 5 restates the parallel cut on both sides.
- Register: I re-ran both command entries verbatim, and every path they print is a row. I re-walked the procedure entry: every cut sentence in Tasks 2–9 occurs only in the thirteen listed files, apart from fragments inside different sentences (`docs/analyze.md`, `docs/development.md`, `plugin/instructions/unit_loop_core.md`, `plugin/scripts/reserve-qa-user.sh`). I re-ran the shared-block grep over the whole tree outside `harness-runs/`, `plugin/` and `docs/`, and it finds nothing. The lessons-ledger procedure reaches no rule.
- Every old string the tasks quote for replacement or cut resolves in the current file, and the shared-block copies resolve in every file Task 1 lists.
- Test pins: no planned cut removes a phrase pinned by `cli/test` (`minimal-prose-corpus`, `direct-instruction-corpus`, `conventions-provenance-line`, `workflow-park-point-corpus`, `probe-becomes-test-corpus`, `assumption-line-corpus`, `agent-return-schemas` outcome and canonical-sentence checks, `review-files-corpus`) or by the Python suites. No `**Verification:**` or `**Work:**` bullet asks for a forbidden test run, and none limits point 7's guard run.
- Literals quoted elsewhere stay: `.claude/context/plugin.md`'s `that omission is deliberate` sentence and `Field names byte-stable`, `ARCHITECTURE.md`'s declaration and `Stopping loudly is the point.` sentences, and the `README.txt` section headings `.claude/context/plugin.md` cites.
