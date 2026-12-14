### Task 3 — Hold instruction and command files to the agent-definition bar in the layer implementer

**Goal:** Give instruction and command files the bar agent definitions already have, and stop the implementer from copying a task's background facts into them.

**Background for the implementer, not text for the file:**

- Today the **Agent definitions take the stricter bar:** paragraph lets an instruction document carry an extra explanatory sentence. Command files are not named in it at all.
- A second passage is also looser. `### Name the consumer, then place the evidence` governs instruction files through its parent section, and tells the author to keep derivations and audit trails in full.
- Conventions documents are outside this story, so their existing allowance stays as it is.

### Targets

- `plugin/agents/layer-implementer.md`

**Work:**

- [ ] `## Minimal prose — every line carries a rule`: replace the paragraph opening **Agent definitions take the stricter bar:** with:
  - `**Agent, command and instruction files take the stricter bar:** an agent, command or instruction file carries only what its reader must do, the facts it needs to do that, and every edge case. State each rule as a direct instruction, never the argument for it. Background in the detail file is not text to copy into the file; where the detail file asks for text this bar refuses, leave it out and record that under `**Deviations from plan:**`. A conventions document may carry the one sentence a reader needs to apply the rule correctly at the point of use.`
- [ ] `### Name the consumer, then place the evidence`: append to the section's first paragraph, the one opening *"Name, in one line near the top"*: `An agent, command or instruction file carries neither that line nor supporting material.`

**Verification:**

- `git grep -n 'Agent definitions take the stricter bar' -- plugin` prints nothing.
- `git grep -n 'the facts it needs to do that, and every edge case' -- plugin/agents/layer-implementer.md` prints one line, which also carries `agent, command or instruction file`.
- Reading `layer-implementer.md` from `## Minimal prose — every line carries a rule` through `## Writing an artifact — consumer, evidence, and scope`, no sentence lets an instruction or command file carry text an agent definition may not.
- The heading `## Minimal prose — every line carries a rule` is unchanged, and so is the sentence saying there is no word count, line budget or ratio.
