# Review plan meta-review — iteration 0

## Must Fix
1. **The fix makes the scanner flag globs it must leave alone** — refers to review finding #1. File: `harness-runs/skeptic_reviews/fix_graphscene_docstring_outside_citations_skeptic_review/finding_1.md`.
   The defect the finding reports is real: a probe reproduced all four missed forms. Its fix is wrong. The trailing part of `_EMPHASIS_EDGE`, `(?<=\w)(?:\*+|\.\*{2,})$`, also strips one `*` after a word character, which is how a glob such as `cli/test/x.test*` ends. The rest of the token then has no `*`, so it is no longer skipped as a glob.
   A probe (`bash scripts/python-service.sh --package graphscene probe`) applied the finding's own code blocks to an in-memory copy of the scanner. The current code flags none of these; the fixed code flags all three:
   - `cli/test/x.test*` → `cli/test/x.test`
   - `docs/walker.m*` → `docs/walker.m`
   - `docs/x.md*` → `docs/x.md`

   This breaks the scanner's stated rule, "Deliberately not covered: … A path holding a placeholder or a glob", which Task 1 requires. It also makes two statements in the finding false: "leave globs alone", and the code comment it adds, "a glob's `*` does not match". The finding's glob list holds no glob with `*` straight after a word character in the extension, so its probe did not show this.
   **Class:** Wrong build
   **Failure:** If the implementer adds `_EMPHASIS_EDGE = re.compile(r"^\*{2,}(?=[\w.])|(?<=\w)(?:\*+|\.\*{2,})$")` as the finding says, then `scan` reports `cites cli/test/x.test, outside the package` for a comment holding the glob `cli/test/x.test*`, which the file's own rule exempts and the current code does not flag.
   **Fix:** In `finding_1.md`:
   - Replace the pattern with one that strips only runs of two or more `*`, and make its comment match:

     ```python
     # Markers left at one edge by a bold phrase; a single `*` is left, because it may be a glob.
     _EMPHASIS_EDGE = re.compile(r"^\*{2,}(?=[\w.])|(?<=\w)\.?\*{2,}$")
     ```

   - Remove `*see docs/walker.md*` from the forms the fix covers, because its last token, `docs/walker.md*`, cannot be told from a glob. Have the fix add this bullet to the test module's "Deliberately not covered" list instead: "A path at the edge of a phrase emphasised with a single `*`, which reads as a glob."
   - Have the fix add a glob of the form `cli/test/x.test*` to the planted source of `test_a_path_holding_a_placeholder_or_a_glob_is_not_flagged`.
   - Correct the closing probe paragraph to match.

   A second probe ran this pattern in memory. The three `**` forms were flagged, the finding's planted source text gave its two paths, the three globs above and every glob and placeholder the finding lists stayed unflagged, and the real package had no violation. `ruff`, `mypy` and the edited glob case were not run.

## Should Fix
1. **The index gives no result for the `general` layer** — refers to "Structure". File: `harness-runs/skeptic_reviews/fix_graphscene_docstring_outside_citations_skeptic_review.md`.
   The Context names "the two `treeGuards` entries in `devscene.config.json`" as reviewed, but the list of what held up never says they were checked. By reading, they meet the rule in `.claude/context/conventions.md` → `## The testing bar`: `test` is spelled as the single-file command's argument, and the two `covers` globs span the trees `scan` reads.
   **Fix:** add one clause to the Context saying the two entries were checked against that rule and hold.
