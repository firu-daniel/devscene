### 1. The copied entry's closing "stated here because it is harness doctrine" sentence is an argument, added to three agent and command files

**File:** `plugin/agents/conventions-writer.md`, `plugin/agents/conventions-reviewer.md`, `plugin/commands/analyze.md` and `plugin/agents/layer-implementer.md` (`## Minimal prose — every line carries a rule`, last paragraph) — "This rule is stated here because it is harness doctrine rather than a project convention"
**Class:** Broken contract
**Failure:** If `conventions-writer` loads `conventions-writer.md`, then it reads "This rule is stated here because it is harness doctrine rather than a project convention", which changes nothing it does.

This branch copies the `## Minimal prose — every line carries a rule` section byte for byte into `conventions-writer.md`, `conventions-reviewer.md` and `analyze.md` (Task 3, Task 4). Task 2's plan kept the section's last paragraph "unchanged", so each of those three files now gains this line:

> This rule is stated here because it is harness doctrine rather than a project convention; where the adopter's own rules document restates it (the file `layers[].conventions` names), nothing above depends on that restatement.

The first clause gives the reason the rule sits in the file. It is not an instruction, a fact the reader acts on, or an edge case. The same section's stricter-bar paragraph tells every reader: "State each rule as a direct instruction, never the argument for it." So the section breaks its own rule. The `**Prose volume**` paragraph shared by `layer-reviewer`, `branch-reviewer` and `skeptic-reviewer` grades text a change adds to an agent, command or instruction file "beyond what its reader must do, the facts it needs to do that, and every edge case" as a **Must Fix**. This line was added to two agent files and one command file.

The second clause covers a real edge case: an adopter's conventions document that restates the rule. This branch makes that the normal case, because the shipped skeleton `cli/templates/claude/context/conventions.md` now carries **One harness rule, kept whatever else this document says**. That edge case still needs an instruction. The argument in the first clause does not.

The repository's own prose audit already graded this sentence as rationale: `docs/work-report-research/layer-reviewer.md` calls the closing "stated here because…" "rationale", and `docs/work-report-research/skeptic-reviewer.md` lists "Stated here because harness doctrine…" as redundant.

None of the committed reviews raised this. `harness-runs/code_reviews/feat_conventions_minimal_prose_code_review.md` checked that the four copies are byte-identical, not what the copied text says.

**Fix:** `cli/test/minimal-prose-corpus.test.mjs` requires all four copies of the section to be byte-identical to `layer-implementer.md`'s. Make the same edit in all four files: `plugin/agents/layer-implementer.md`, `plugin/agents/conventions-writer.md`, `plugin/agents/conventions-reviewer.md` and `plugin/commands/analyze.md`. In each file, in `## Minimal prose — every line carries a rule`, replace the last paragraph:

```
This rule is stated here because it is harness doctrine rather than a project convention; where the adopter's own rules document restates it (the file `layers[].conventions` names), nothing above depends on that restatement.
```

with:

```
This section binds whether or not a conventions document (the file `layers[].conventions` names) restates it.
```

Change nothing else in the section.

_Confirmed by reading only: this review ran no test._
