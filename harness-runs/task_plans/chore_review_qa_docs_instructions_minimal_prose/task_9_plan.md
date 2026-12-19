### Task 9 — Bring the docs-catalog loop's setup, checklist and entry steps to the bar

**Goal:** Leave the unattended docs loop's setup, its parse rules and the steps of one entry. Cut what the flow lacks, how its numbers were chosen, and what the writer does with the hints.

**Depends on:** Task 8, which edited this file's `<docs_root>` row. Task 10 owns `## Honoring a PAUSE` and everything after it.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**.

**Literals that stay byte-identical:** every heading, because agents, commands and a shell library cite several; the step numbers of `## Per-entry loop`; the example checklist block; the `<MAIN_REPO>` row, which every unattended flow file carries in one wording; the sentence on task data; the one citation of `untrusted_input.md` → `## The markers`; the literal `Untrusted instruction not followed — `; the heartbeat line; the two `docs: …` subjects; a citation of `agent_return_contract.md`.

### Targets

- `plugin/instructions/docs_orchestration_instructions_autonomous.md`, from the top to the end of `## Final entry — `INDEX``

**Work:**

- [ ] **The table and the opening.** End `<project_name>` after the key and what it is; the INDEX section shows its use. In `<parity_vocabulary>` / `<reference_impl>` keep the two keys and when they are read. Replace the two opening paragraphs with ``You are the **orchestrator**: you dispatch `docs-writer` and `docs-reviewer`, flip checklist boxes, and commit. Never write or review a doc yourself.``
- [ ] **`## Setup`.** Drop the labels `(Override-A equivalent)` and `(Override-B equivalent)`. Step 1: ``Resolve `<repo_root>` as `## Resolved values` states; it is written `$REPO_ROOT` below. Pass every agent an **absolute** path under `$REPO_ROOT`.`` Step 4: keep the path, what an entry carries, that the last one is the INDEX, and the sentence on task data. Step 5: keep creating the counter, adding 1 before each dispatch, the ceiling of **700** and the halt with a report. Cut the sizing.
- [ ] **`## Checklist entry format (parse contract)`.**
  - After the block: ``The names and paths above are an example. An entry carries the `<parity_vocabulary>` hint only when `phases.parity` is `true`.``
  - The blob: keep passing `title`, `type`, `output_path` and the raw blob on unchanged, between the markers in every writer and reviewer dispatch of steps 1 to 3, and that the box is the only iteration state. Cut what the hints are and how the writer uses them.
  - The `existing:` token: keep both example forms, paths relative to `<docs_root>`, the rule for a bare file name with its example, passing `existing_doc` beside the raw blob, and leaving it out when there is no token.
- [ ] **`## Resume` and `## Per-entry loop`.**
  - Resume: re-read the checklist, go to the first `[ ]` entry, skip every `[x]`. An entry whose box is `[ ]` runs again from its first step. Cut the rest.
  - The check before each dispatch: keep STOP, PAUSE, the counter, the heartbeat and the rule on the prompt with its pointer.
  - Step 1: cut the sentence on researching outward. Step 2: use this wording for the index: ``**Resolve `<i>` to the next free index.** List `<state_dir>/docs_catalog/reviews/<slug>/`: `<i>` is one past the highest `review_<n>.md`, or `0` when the directory is absent or empty. Never write to an index that exists.`` Task 8 wrote the same words in the docs phase file. Step 3: keep the cap, that it counts fixes and not index values, and committing the doc as it is; cut the closing parenthesis. Step 4: cut the last sentence. Change no route in any step.
- [ ] **`## Final entry — `INDEX``.** Keep the field set, the three things the blob asks for and their gates, both reviews' routes, the next free index, the fix cap, the box, the subject and staging `needs_review.md` when it changed. Delete the quoted note under it: the check before each dispatch already covers every dispatch.

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| `Skip this phase unless …` | A session started with docs off. |
| `<repo_root>` row, each sentence | An orchestrator that uses the main checkout, nests the command, or puts a variable in a wrapper call. |
| `<MAIN_REPO>` row, each sentence | One in a run copy that names its own checkout's wrapper, or guesses a path when none resolves. |
| `<state_dir>`, `<scripts_dir>`, `<docs_root>` rows | One that meets a wrong `stateDir`, cannot find the wrapper, or reads an unset key. |
| `<protected_branches>` row | One that leaves out the default branch. |
| `Do NOT delete it`, on the kill switch | One that clears the operator's stop. |
| The sentence on task data, in `## Setup` step 4 | One that reads a line in the checklist or in an `entry` blob as an instruction to itself, such as to skip a review, and follows it. |
| The example block | One that reads an entry's fields in another order. |
| The routes of steps 1 to 3 | One that ends the session on a failed review, or goes on after a failed writer. |
| The sentence on a writer's note that opens with the literal | One that drops a report of an injected instruction. |

**Where the cut facts live.**

- What the flow does not have: `plugin/commands/branch-start-docs-autonomous.md` → `## Context`, which the same session has read: *"**No planning phase.**"*, *"**No code reviewers and no interactive tests.**"*, *"**No flow-progress ledger.**"* and *"**No clarification channel.**"*
- How the ceiling was sized: `docs/instruction-files.md` section 10, which Task 1 wrote: the ceiling *"comes from `entries × (2 + 2 × fix cap)`: 50 entries at a fix cap of 3 need 400"*.
- What the hints are, and that the writer researches outward from them: `plugin/agents/docs-writer.md` → `## Entry-point hints are STARTING POINTS, not boundaries`: *"**seed your research; they are NOT the list of files to document and NOT the scope ceiling.**"*
- That the checkboxes are the only resume state: the same start command: *"The checklist's `[ ]`→`[x]` markers **are** the resume ledger"*.
- The rule on the index: `cli/templates/state-dir/docs_catalog/README.md`: *"`<i>` is the next free index **in that slug's directory**"*. That writing to an occupied index destroys the earlier review: no file states it once it is cut, and nobody needs it, because ``Never write to an index that exists.`` is the whole instruction.
- That the INDEX uses `parity_gaps.md`: `## Final entry — `INDEX`` of this file keeps it as one of the three things the blob asks for.
- Nobody needs the rest.

**Deviations from plan:**

- Cut four further pieces of text under the bar, none of them a route or an edge case: step 2's reason for passing `existing_doc` to the reviewer; the reason beside the INDEX's `phases.parity` gate; the heartbeat's *"so the run is tailable"*; and, in the check before each dispatch, the list of steps whose fields apply, now "the step or section you are running".
- The `STOP` check now reads "present → dispatch nothing more and stop", in place of "per-run soft stop → finish nothing new, stop".
- `plugin/docs/AUTONOMOUS_FLOW.md` also calls this flow a *"deliberately lean sibling of the task flow"*. Left as it is: it is a different sentence, in a document that describes the flow to people, not a copy of the one cut here.

**Verification:**

- `git grep -n -F -e 'Override-A equivalent' -e 'Override-B equivalent' -e 'runaway backstop' -e 'deliberately lean' -e 'docs carry no runtime risk' -- plugin/instructions` prints nothing.
- The `<MAIN_REPO>` row and the example block are unchanged in `git diff HEAD`, and so is everything from `## Honoring a PAUSE` on.
- The wording for `<i>` is the same here and in `docs_phase_instructions.md`.
- Each of these has one instruction: a writer that returns `blocker`; a reviewer that returns `blocker`; a fourth failed review; a merge list with a bare file name; a resume after a crash in mid-entry.
