# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
- **`task_7_plan.md` → first Verification bullet, and the index's derivation entry A.** `\b` matches nothing in `git grep -E` on this macOS host, so the `\b6a\b` arm is dead. Run verbatim on `docs/development.md`, the Verification command prints no line for three paragraphs that name 6a without "gate 6a": the one opening "The `$HOME` half is a different matter", the gate 6e paragraph ("prints in a self-adopted checkout by design") and the closing "what 6e holds the tree to and 6a reports against". The Work bullets already name the first two, so no work is lost. Use `git grep -nw "6a"` beside the other patterns. For entry A, `git grep -lw "6a"` over the same paths reaches no Markdown file without a row, so the register is complete.
- **`task_4_plan.md` → The rewrite, rule 1.** The text before a match is never tested, so a root written in the permission-rule form `//<root>/scripts/x` loses the root and its following slash and becomes `/scripts/x`, an absolute path rather than a repo-relative one. No tracked file holds that form today. A general leading boundary would hide real hits such as `-I<home>/include` or an escaped `\n<home>/x`, so state the result wanted for a match preceded by a slash, and add that form to Task 5's byte-for-byte case.
- **`task_4_plan.md` → The rewrite, rule 3.** A bare checkout root that ends a sentence, `<root>.`, is a hit by the stated boundary rule, and rule 3 turns it into `..`, which names the parent directory. State the result wanted, and add the form to Task 5's byte-for-byte case.
- **`task_4_plan.md` → Targets.** The header of `scripts/check-eval-artifacts.sh` (*"WHY 6a DOES NOT COVER IT"*) says 6a greps and "prints in a self-adopted checkout by design". This branch makes that false, and no task corrects it, while Task 4 corrects the same claim in `scripts/run-gates.sh`. Add the file as a comments-only target.

## Nice to Have
- **`task_2_plan.md` → Verification.** "Character-for-character" cannot hold for a regular expression literal, which must write `/` as `\/`. Say that the patterns are the same apart from that escape.
