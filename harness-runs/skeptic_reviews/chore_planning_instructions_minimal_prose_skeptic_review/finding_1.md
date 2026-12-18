### 1. A workflow park no longer tells the person that an answer alone changes nothing

**File:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` (``### `<escalate>` — the clarification reroute``, **A workflow park point.**) — "In both modes the section says to answer only after the push."

**Grade:** Should Fix. The resumed run still behaves correctly; what is lost is text the question file was required to carry.

**Problem:** This paragraph lists what the orchestrator must write into the park's `## Q1` section. Before this branch it required two statements:

> In both modes the section says to answer only after the push, and states that answering decides nothing by itself: the resumed run brings its working copy up to the branch and re-runs the park point, which re-checks the change on the branch tip and parks again if it is not there.

The branch kept the first and cut the second. Task 16 describes the cut as "what the resumed run then does", but the sentence was also an instruction about the content of the question file. The task prompt's constraint is that "every instruction, fact and edge case a reader needs to act stays".

**Who needs it:** the person answering the park. `Q1` asks whether the change is committed and pushed, so "no, leave this change out" looks like a valid answer. It is not: `plugin/agents/layer-implementer.md` → **A workflow park point, in every mode.** compares the change with `HEAD` whatever the answer says, and returns the same blocker when it is missing. The run then parks again, and the question file no longer says why. No other instruction puts this in the file: a search of `plugin/`, `docs/`, `cli/` and `devscene-flow-host/` for "decides nothing by itself" and "parks again if it is not there" finds nothing.

**Proof:** read from the base and current text of the file and from the agent definition. No park was run.

**Fix:** replace

```markdown
In both modes the section says to answer only after the push. The manual / interactive entry point
```

with

```markdown
In both modes the section says to answer only after the push, and that an answer alone changes nothing: the resumed run checks the branch tip and parks again if the change is not there. The manual / interactive entry point
```

Change nothing else in the paragraph.
