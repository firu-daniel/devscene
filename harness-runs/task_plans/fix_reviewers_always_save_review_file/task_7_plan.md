### Task 7 — Make `architecture-reviewer` fail the branch review on any finding and always save its file

**Goal:** In implemented-solution mode the architecture reviewer saves its index on every review, returns `FAIL` for any finding whatever its grade, and returns `PASS` only for an index with no finding. Reviewing a test fix plan (sub-case (c)) it saves its file on every review too.

**Depends on:** Task 5 — `plugin/instructions/review_files.md`: `## The saving rule`, `## The verdict`, `## A file with no finding`.

**What a caller relies on.** Tasks 14, 15, 20 and 25 read: `PASS` and `FAIL` both carry `findings_file`; in implemented-solution mode it is the index at `index_path`; `must_fix_count` on `FAIL` may be `0` there; the index's readiness list has an entry on `FAIL` and none on `PASS`.

### Targets

- `plugin/agents/architecture-reviewer.md`
- `plugin/schemas/architecture-reviewer.return.json`

**Work:**

- [ ] `## Invocation contract`: the folder paragraph says every mode saves a file on every review, by `review_files.md` → `## The saving rule`. Remove *"you create it only when you have findings to write, and the clean-review branch … must not touch disk"*. The round-file sentence for sub-cases (a) and (b) keeps its pointer to `plan_review_rounds.md`.
- [ ] `## Output contract`: state per mode which verdict rule applies, by pointer — plan-review mode to `plan_review_rounds.md` → `## The verdict`, implemented-solution mode to `review_files.md` → `## The verdict`. Say in the mode's own section that an implemented-branch review whose only findings are Should Fix or Nice to Have is a `FAIL` with a `must_fix_count` of `0`.
- [ ] Replace `### Clean review (both modes)` and `### Sub-case (c) advisory PASS` with one `### Sub-case (c) PASS` — write `<findings_folder>/review_{iteration}.md` with the heading `# Architecture review — iteration {iteration}`, no `verdict:` / `review_mode:` lines, carrying any Should Fix and Nice to Have items, or `review_files.md` → `## A file with no finding` when there is none — and one `### Implemented-solution mode PASS (insertion point 2)`: write the index at `index_path` in the split-index shape of `## A file with no finding`, its `## Context` as the `FAIL` index's. `### Implemented-solution mode FAIL (insertion point 2)` applies to any finding.
- [ ] `### Return fields`: `findings_file` on every `PASS` and `FAIL` — the flat file in plan-review mode, the index in implemented-solution mode. `must_fix_count` on `FAIL`: at least 1 in plan-review mode, at least 0 in implemented-solution mode.
- [ ] `architecture-reviewer.return.json`: `PASS` requires `findings_file`; `must_fix_count` has `minimum` 0, its description giving the per-mode bound; both variants' descriptions state the per-mode verdict rule. Keep the outcomes `PASS`, `FAIL`, `blocker` exactly: the planning graph's node must declare the same set.

**Verification:**

- `git grep -nE "Do not write any file when PASS|must not touch disk|only when you have findings to write" -- plugin/agents/architecture-reviewer.md` returns no hit.
- The `### Must Fix triggers` table and the **No write-then-delete verification.** check are byte-unchanged: grading does not change.
- Every `→ ### …` citation of the two removed headings under `plugin/` is gone or repointed (`git grep -nE "Clean review \(both modes\)|Sub-case \(c\) advisory PASS" -- plugin/agents/architecture-reviewer.md plugin/instructions`).
