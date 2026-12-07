### Task 3 — State the review rows' driver path in the orchestration core and `AUTONOMOUS_FLOW.md`

**Goal:** The orchestration core says, for Phase A1.5 and for Phase A2, what it already says for Phase A: on the opt-in script-driven path no session runs the phase, the run driver does. And each phase's generate heading carries exactly **one** fenced block — the dispatch block — so the driver can cut its reviewer prompt from it (Task 8; held by Task 13's check 10).

**Story-wide constraints this task acts on.** The core is literal-free (`plugin/instructions/mode_contract.md` rule 4) and a cited heading is a wire: no heading in `plugin/instructions/plan_orchestration_instructions_core.md` changes text. The driver-path note points at what the driver does and restates no rule another section owns; Phase A's own note (`## Phase A — Task plan implementation`, last paragraph) is the model and stays unchanged.

**Where this task stops.** The graphs it names are Task 1's, the driver's code Tasks 4–15's. It does not touch `plan_orchestration_instructions_autonomous.md` — the engine session's own flips are unchanged — nor any conventions document.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` → `### A1.5.1 Generate the parity review`, `### A2.1 Generate the architecture review`, and the end of `## Phase A1.5 — Business-parity review of the implemented branch` and of `## Phase A2 — Architecture review of the implemented branch`
- `plugin/docs/AUTONOMOUS_FLOW.md` → the planning-loop routing row (*"That path covers planning and Phase A"*)

**Work:**

- [ ] `### A1.5.1` and `### A2.1`: replace each fenced heartbeat block with the heartbeat inline on the `Heartbeat:` line — `` Heartbeat: `[A1.5 · parity-review · iter 0] → business-parity-reviewer  (#<total_dispatches>)`. `` and `` Heartbeat: `[A2 · arch-review · iter 0] → architecture-reviewer  (#<total_dispatches>)`. `` — byte-identical text inside the backticks, so each heading's only fenced block is its dispatch block. Change nothing inside either dispatch block.
- [ ] At the end of `## Phase A1.5` (after `### A1.5.3 Fix loop`'s closing sentence, before the `---`), add one paragraph: on the opt-in script-driven planning path no session runs this phase — the run driver, `devscene-run-driver`, walks `<scripts_dir>/flows/task_parity_review.graph.json` after Phase A: one headless `business-parity-reviewer` session given A1.5.1's dispatch block; on `PASS` it ticks `A1.5g` then `A1.5f` alone, with no artifact; on `FAIL` it commits the index with `--unit review_plan_file --plan <parity_review_path> --flip A1.5g`, runs the unit loop's row `A1.5.3` with no per-unit review, one `review_item` commit per finding, then ticks `A1.5f`; with `phases.parity` off the ledger seeded both `[-]` and the driver runs nothing. A `blocker` parks the run, and its answer reaches the reviewer's re-dispatch on a `context_notes:` line. Off that path, this phase runs as written above.
- [ ] The same paragraph at the end of `## Phase A2`, for `task_architecture_review.graph.json`, `architecture-reviewer`, A2.1's block, `<arch_review_path>`, `--flip A2g`, row `A2.3`, `A2g` / `A2f`, with no `phases.parity` sentence, and ending that the engine session therefore enters at Phase B with `A2f` already resolved.
- [ ] `AUTONOMOUS_FLOW.md`: *"That path covers planning and Phase A"* widens to planning, Phase A and the implemented-branch reviews — after `task_implementation.graph.json` the same driver walks `flows/task_parity_review.graph.json` and `flows/task_architecture_review.graph.json`, one headless reviewer session each, then their fix loops — and the hand-off is at the next open ledger entry; cite `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Phase A1.5 — Business-parity review of the implemented branch` and `## Phase A2 — Architecture review of the implemented branch` beside the existing `## Phase A` citation.

**Deviations from plan:**
- **Assumption:** the driver-path paragraphs spell the index commit as `<commit_call> --unit review_plan_file --plan <…> --flip <id>` rather than the bare flags, matching A1.5.2 / A2.2's own commit blocks; reversible by dropping the prefix.

**Verification:**

- Between `### A1.5.1 Generate the parity review` and `### A1.5.2 Commit the parity-review file` exactly one line opens with three backticks as a fence opener (one block), and the same for `### A2.1` → `### A2.2`.
- `git grep -n -e "parity-review · iter 0" -e "arch-review · iter 0" -- plugin` shows each heartbeat once, inline.
- No `##` or `###` heading of the core changed text (`git diff -U0` on the file shows no changed heading line).
