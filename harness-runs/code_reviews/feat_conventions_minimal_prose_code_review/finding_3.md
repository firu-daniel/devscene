### 3. The shared skeleton's footer still tells a hand-writer to replace everything above it, including the new rule block

**File:** `cli/templates/claude/context/conventions.md` — "or replace everything above with this project's own cross-layer rules"

This branch adds the `**One harness rule, kept whatever else this document says**` block to the shared skeleton. The block is how the task prompt's hand-edit binding reaches a new adopter: *"This binds every edit to any of this repository's conventions documents — … one a person or an agent makes by hand."* The skeleton's closing line was left as it was, and it still says:

> _Run `{{analyzeInvocation}}` to fill this in from this repository's own code, or replace everything above with this project's own cross-layer rules; …_

The rule block sits above that line. An adopter who fills the document by hand and follows the footer literally removes the block, and after that no hand edit is bound by it. The block's heading says to keep it "whatever else this document says", so a careful reader can settle the conflict. Still, the one instruction a hand-writer reaches last contradicts it. The repository already uses the fix this finding asks for: `cli/templates/claude/review-sweep.md`'s footer says *"or replace everything above by hand, keeping the `## Sweep rows` heading and its header row"*.

The writer's path is unaffected, because `conventions-writer` keeps the block through `prior_rule_block`. Only the hand-fill route is affected. This is graded Should Fix: the block's own heading already gives the precedence, so the Must Fix failure sentence cannot be completed with certainty.

**Fix:** in `cli/templates/claude/context/conventions.md`, in the italic footer line, replace:

```
or replace everything above with this project's own cross-layer rules;
```

with:

```
or replace everything above, except the **One harness rule** block, with this project's own cross-layer rules;
```

Keep the verb "replace everything above". `docs/analyze.md` records that decision (*"keeps the "replace everything above" verb"*), and `cli/src/generators/claudeContext.ts`'s two-part untouched-skeleton test depends on it. Do not repeat the block's full heading as a line of its own. `cli/test/minimal-prose-corpus.test.mjs` locates `**One harness rule, kept whatever else this document says**` by whole-line match. The shortened inline name above cannot collide with that match, and it does not repeat any of the literals the test counts.
