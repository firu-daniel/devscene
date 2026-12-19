### Task 3 — Give the docs phase one dispatch block per agent call

**Goal:** State the prompts for writing, reviewing and revising a document and for updating the index once each, as fenced blocks that the engine session and the run driver both use.

**Constraint.** The engine session's docs phase keeps today's behaviour: the same inputs, order, routes and commits. This task changes only where the prompt's text is written down.

**Who relies on this text.** The graph of Task 2 names the four headings, and Task 9 cuts the blocks and fills the tokens, so write headings and tokens exactly as given.

### Targets

- `plugin/instructions/docs_phase_instructions.md`
- `plugin/agents/docs-writer.md`
- `plugin/agents/docs-reviewer.md`

**Work:**

- [ ] At the end of `## Loop`, before `## Commit mechanics`, add four headings. Each holds one sentence saying how to fill the block's tokens, and exactly one fenced block. `<names_command>` and `<diff_command>` are the two commands of the target's diff (`## What to survey`), every value in them resolved.

  `### The document dispatch`:

  ```
  mode: update
  Target: action: <action>, doc_slug: <slug>, output_path: <output_path>
  Reason: <reason>
  Entry hints: <hints>
  doc_type and doc_title: for action new, choose them from the change; for action update, keep the document's own.
  Branch diff: run both commands, the names first.
  <names_command>
  <diff_command>
  Current content, for action update: the file at output_path.
  ```

  `### The revision dispatch`: the same lines, then `findings_file: <findings_file>`.

  `### The review dispatch`:

  ```
  mode: update
  doc_path: <output_path>
  Target: action: <action>, slug: <slug>
  diff_ref: run both commands, the names first.
  <names_command>
  <diff_command>
  findings_path: <findings_path>
  iteration: <iteration>
  ```

  `### The INDEX dispatch`:

  ```
  mode: update
  Target: action: update, doc_slug: index, output_path: <output_path>
  Fold these documents, written in this run, into the map:
  <written_documents>
  Fold in too any new entry of <state_dir>/docs_catalog/needs_review.md and <state_dir>/docs_catalog/parity_gaps.md, where they exist.
  Branch diff: run both commands, the names first.
  <names_command>
  <diff_command>
  Current content: the file at output_path.
  ```
- [ ] In `## Loop` steps 2 and 3, name the block each dispatch uses in place of the list of its inputs. Keep every other clause, the next-free index rule for `<i>` and the fix-loop cap included.
- [ ] `docs-writer.md` → `## Invocation contract` → **Write / update** and **Fix round.**: show the target's fields as the block gives them, `reason` and `entry_hints` included, and say the diff arrives as two commands to run. In `### Write / update (`mode: update`)` add that the agent runs both before it researches. Change no return field and no schema.
- [ ] `docs-reviewer.md` → **Update (`mode: update`)**: say that `diff_ref` is the two commands to run, the names first.

**Verification:**

- Each new heading sits under `## Loop` and holds exactly one fenced block.
- The text of `## Loop` still carries every route it had: each outcome, each `needs_review.md` append, each commit call.
- No added sentence names the run driver: the agent reading these files acts the same whoever dispatches it.
