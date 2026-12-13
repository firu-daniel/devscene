### Task 8 — Make `business-parity-reviewer` fail the branch review on any finding and always save its file

**Goal:** In implemented-solution mode the parity reviewer saves its index on every review, returns `FAIL` for any finding whatever its grade, and returns `PASS` only for an index with no finding. A dispatch made while the phase is off returns `blocker`, not a `PASS` that reviewed nothing.

**Depends on:** Task 5 — `plugin/instructions/review_files.md`: `## The saving rule`, `## The verdict`, `## A file with no finding`.

**Why the disabled phase is a `blocker`.** A `PASS` now always carries a saved file, and outcomes must be distinct across a schema's variants and equal to the planning graph's (`PASS`, `FAIL`, `blocker`). The definition already calls such a dispatch a caller bug: the planning graph skips this gate, and the ledger seeds `A1.5g` / `A1.5f` `[-]`, while `phases.parity` is off.

**What a caller relies on.** Tasks 14 and 20 read: `PASS` and `FAIL` both carry `findings_file`; in implemented-solution mode it is the index at `index_path`; `must_fix_count` on `FAIL` may be `0` there; the index's readiness list has an entry on `FAIL` and none on `PASS`.

### Targets

- `plugin/agents/business-parity-reviewer.md`
- `plugin/schemas/business-parity-reviewer.return.json`

**Work:**

- [ ] The **Skip this phase unless `phases.parity` is `true`** paragraph: keep *"read no plan, read no diff, write **no** findings file"* and return an `outcome` of `blocker` whose `blocker` names the disabled phase.
- [ ] `## Invocation contract`: the folder paragraph says every mode saves a file on every review, by `review_files.md` → `## The saving rule`; remove the *"only when you have findings to write"* / *"must not touch disk"* sentence.
- [ ] `## Output contract`: keep the plan-review pointer to `plan_review_rounds.md` → `## The verdict`; point implemented-solution mode at `review_files.md` → `## The verdict` and say that a review whose only findings are Should Fix or Nice to Have is a `FAIL` with a `must_fix_count` of `0`. Replace `### Clean review (both modes)` with `### Implemented-solution mode PASS (insertion point 2)`: write the index at `index_path` in the split-index shape of `## A file with no finding`, its `## Context` as the `FAIL` index's. `### Implemented-solution mode FAIL (insertion point 2)` applies to any finding.
- [ ] `### Return fields`: `findings_file` on every `PASS` and `FAIL` — the round file in plan-review mode, the index in implemented-solution mode. `must_fix_count` on `FAIL`: at least 1 in plan-review mode, at least 0 in implemented-solution mode. Remove `reason`. `blocker` covers the disabled phase and an unreadable cited path.
- [ ] `business-parity-reviewer.return.json`: `PASS` requires `findings_file` and loses `reason`; `must_fix_count` has `minimum` 0, its description giving the per-mode bound; descriptions state the per-mode verdict rule and the widened `blocker`. The three outcomes stay exactly as they are.

**Verification:**

- `git grep -nE "Do not write any file when PASS|must not touch disk|only when you have findings to write|disabled-phase no-op" -- plugin/agents/business-parity-reviewer.md` returns no hit.
- `git grep -n "business-parity-reviewer.reason" -- plugin docs` returns no hit.
- The `### Must Fix triggers` table is byte-unchanged: grading does not change.
