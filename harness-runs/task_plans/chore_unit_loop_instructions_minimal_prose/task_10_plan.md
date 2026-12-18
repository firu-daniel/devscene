### Task 10 — State the dispatch boundary and the `context_notes:` form as rules

**Goal:** The first half of the dispatch policy argues for its rules at length. Keep what an orchestrator may add, what it may not, and how it writes it.

**Depends on:** Task 2, which recorded the reasons and the three measured cases in `docs/instruction-files.md` → `## 6. The dispatch policy and the clarification digest`, and Task 4, which already edited this file's token rows, its opening's activation sentences and its **Placeholder resolution.** note.

**Where this task stops.** It edits from the file's opening to the end of `## The receiving side — the roster that carries the backstop`. Task 11 owns `## The record — where an addition is written` and everything after it.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on. No heading changes: cores and conventions cite them.

### Targets

- `plugin/instructions/dispatch_discipline_instructions.md`

**Work:**

- [x] **Opening.** Replace the paragraph under the rule line with: `This file governs what you add to a sub-agent's prompt beyond the block its governing instruction defines.` Cut the paragraph **Mode-free and family-neutral.**
- [x] **`## Knowledge, not conclusions — the boundary`.** Keep the question (does the addition change what the agent knows, or what it concludes?), the definition of knowledge with its three examples, and the four barred kinds with their one-line definitions. Reduce the checkout-root paragraph to: `Never pass the checkout root, or a rule about repo-relative paths: the agent derives both.` Cut the two closing paragraphs on independence and asymmetry, and every `as this file now owns` clause.
- [x] **`### What a dispatch prompt is`.** Keep: no stylistic or consistency directive; the prompt is exactly the block its governing instruction defines, with where that block is for a unit-loop dispatch, for a core's phase and for a phase a fork adds; a bare pointer, `apply <file> → <section>`, to a rule the agent already reads is allowed; restating, paraphrasing, quoting a threshold from it or stressing it is not. Keep the last sentence as an instruction: a convention that must hold across units goes in the detail file, through a dispatched implementer. Cut the account of the ratchet.
- [x] **`## The three measured cases — each decidable under this rule`.** Replace the three accounts with three rulings: pass the fact that a branch edits the instructions you obey, never a list of flaw classes or a claim that more exist; for grading, point at `${CLAUDE_PLUGIN_ROOT}/instructions/finding_grades.md` bare, never its thresholds in your words and never an added "only"; pass which gate ran, at which commit, with which result, never an instruction not to re-check.
- [x] **`## The sanctioned form — the context_notes: line` and `## The receiving side — …`.** First: keep one optional trailing line below the block's own fields, one fact per line, each ending with its source (a path, a commit, a finding id), nothing else on it, left out when there is no fact, allowed on any dispatch, and that a conclusion written there is still barred. Second: reduce to one instruction with the list of ten agents: `A return from one of these agents may carry a ## Unsolicited dispatch guidance section: write it into the record, as ## The entry format states.` Cut the reasons and the two exclusions.

**Kept, and who needs it:**

| Kept text | Agent that goes wrong without it |
|---|---|
| The four barred kinds | An orchestrator near its dispatch cap that tells a reviewer what to skip. |
| Where each kind of block is defined | An orchestrator on a phase its fork adds, which would compose the prompt itself. |
| The bare-pointer allowance | An orchestrator that either quotes a threshold or withholds the pointer. |
| The three rulings | An orchestrator holding a true fact that is mixed with an instruction. |
| The ten agent names | An orchestrator that does not look for the section in a return and loses the report. |

**Verification:**

- `git diff HEAD -- plugin/instructions/dispatch_discipline_instructions.md` changes no heading and nothing from `## The record — where an addition is written` on.
- The file still names `finding_grades.md`, which lists it as a citer.
- Each removed reason is in `docs/instruction-files.md`, section 6.

**Deviations from plan:**

- `.claude/context/plugin.md` → `## The sections an asset carries` still says the roster section "also states its exclusions". This task cuts them, and they now live in `docs/instruction-files.md` → `### The grading agents' report`. The document is outside this layer and the story leaves it to a person after the merge, so it was not edited.
