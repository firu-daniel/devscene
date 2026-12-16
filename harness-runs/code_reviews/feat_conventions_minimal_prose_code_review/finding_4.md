### 4. The sentence moved under `## Working modes` in `layer-implementer` still says "this bar" and "the file", which no longer refer to anything

**File:** `plugin/agents/layer-implementer.md` (`## Working modes`) — "Background in the detail file is not text to copy into the file; where the detail file asks for text this bar refuses"

Task 2 moved this sentence word for word out of the stricter-bar paragraph of `## Minimal prose — every line carries a rule`, so that the four copies of the entry could be byte-identical. Where it used to sit, "the file" meant the agent, command or instruction file named in the same paragraph, and "this bar" meant *"Agent, command and instruction files take the stricter bar"*. Under `## Working modes` it now follows only *"Adapt to the mode your prompt shows."* Neither phrase points at anything in that section. The entry now also has two bars, the stricter agent-file bar and the conventions-document non-rule-prose bar. So "this bar" is ambiguous even to a reader who looks back at the entry. An implementer meeting a detail file that asks for rationale in a code comment or an agent file has to guess which rule the sentence applies.

This is graded Should Fix: the implementer is still told to leave the text out and record a deviation, so no wrong observable result can be shown.

**Fix:** in `plugin/agents/layer-implementer.md`, under `## Working modes`, replace:

```
Background in the detail file is not text to copy into the file; where the detail file asks for text this bar refuses, leave it out and record that under `**Deviations from plan:**`.
```

with:

```
Background in the detail file is not text to copy into a file you write; where the detail file asks for text `## Minimal prose — every line carries a rule` refuses, leave it out and record that under `**Deviations from plan:**`.
```

Leave the entry section itself unchanged. It must stay byte-identical to the copies in `conventions-writer.md`, `conventions-reviewer.md` and `analyze.md`.
