# Code Review: chore_writer_agents_minimal_prose

## Context

**Branch:** `chore_writer_agents_minimal_prose`
**Date:** 2026-12-17
**Reviewed:** the whole branch diff against `origin/dev`: 20 files under `plugin/agents/`, 110 insertions and 144 deletions. Tasks 2–9 cut lines from twelve of the thirteen in-scope writer, implementer, conventions and QA agent files (`test-fix-plan-writer.md` is kept unchanged, as the plan records). Task 1 rewrote five shared blocks, which also touched eight reviewer files. 19 run-artifact files excluded from the reviewed diff.

**Headline conclusions.** Every removal and rewording was read against the bar in `.claude/context/plugin.md` → `## Writing agent prose`, and every removed line was checked for a behaviour, fact or edge case that has no surviving statement.

- **No behaviour was dropped.** One example: the `not_written` edge case cut from `statistics-plan-writer.md` → `## Output contract` is still stated in its `### Return fields` `outcome` entry and in its `## Read first` blocker sentence.
- **Shared blocks are consistent.** Each shared block now reads the same in every file that carries a copy. A repo-wide `git grep` for the five old wordings found no stale copy in `plugin`, `cli`, `docs`, `scripts`, `.claude`, `README.md` or `ARCHITECTURE.md`. The only hits were `docs/analyze.md` and `docs/development.md`, whose wordings are their own design prose, and the dated record `docs/work-report-research/qa-tester-mobile-mcp.md`.
- **Quoted literals are intact.** These are all still present byte-identical: the sentences `ARCHITECTURE.md` quotes (`Stopping loudly is the point.` in both mobile variants), the strings `.claude/context/plugin.md` quotes (`that omission is deliberate: it makes the read-only guarantee tool-level rather than a prose request`, `Field names byte-stable`, the `Sample fixture pointers — never rewrite one to make it resolve` heading), every frontmatter block, dispatch key, return field and outcome value, and the `## Minimal prose — every line carries a rule` section.
- **No test pins a removed phrase.** A `git grep` of `cli/test` for every cut or reworded phrase found nothing, so the diff owing no test change is consistent with the task prompt's `## Decided`.
- **Reworded pointers resolve.** `user-review-fix-plan-writer.md`'s new `<scripts_dir>` row points at `remote-run.sh`'s `control` and `deliver` header paragraphs, and both exist (`` `control` IS THE COMMENT AND REVIEW ADAPTER ``, `` `deliver` HANDS A COMPLETED RUN TO REVIEW ``).
- **Tests.** No test was run here; that is the Run gates phase's job.
- **Pass 0 sweep.** `review-sweep.sh` exited `0` with 0 hits and 0 findings; no sweep row covers `plugin/`. Half (b) had nothing to check: the diff adds no exported symbol.
- **Parity.** `phases.parity` is `false`, so the parity checks did not run.
- **Inputs with nothing to act on.** The planning rounds' `## Incidental findings (not gating)` sections gave no lead. The per-task files record no `**Assumption:** ` line. The per-unit findings root does not exist, so Pass 2 had no candidates.

**Layers with no finding.** `general` and every Python layer: the diff touches none of their paths. `plugin` holds the one finding, and every other check of `.claude/context/plugin.md` came back clean: frontmatter closed key set, `## Resolved values` tables, `${CLAUDE_PLUGIN_ROOT}` citations, byte-stable wire literals, no line coordinates, and the single-owner rule.

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. `[ ]` markers anywhere else, such as sub-step bullets inside a per-finding file, are informational only, and the commit step never touches them. Each entry resolves 1:1 to `harness-runs/code_reviews/chore_writer_agents_minimal_prose_code_review/finding_<K>.md`.

1. [ ] **Finding 1** — Restore the sentence terminator after the bold relaxation sentence in `conventions-writer.md` _(layer: plugin)_

---

## Nice to Have

### 1. A cut in `conventions-writer.md`'s corpus-fix relaxation leaves two sentences run together with no terminator
→ [finding_1.md](chore_writer_agents_minimal_prose_code_review/finding_1.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

Empty: `phases.parity` is `false`, so there is no reference implementation to diverge from.
