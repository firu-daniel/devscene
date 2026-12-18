### Task 2 — Cut the blocks the orchestrating cores share

**Goal:** The four cores, and two or three files that copy a line from them, carry the same opening, table rows, record step and closing bullet. Cut what no orchestrator acts on, with the same wording in every copy.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it.

**How to edit.** Make the edits below and no other. Short names, all under `plugin/instructions/`: **OC** `plan_orchestration_instructions_core.md`, **PC** `task_plan_writing_instructions_core.md`, **FC** `user_review_fixes_instructions_core.md`, **WC** `user_review_fix_plan_writing_instructions_core.md`, **DA** `docs_orchestration_instructions_autonomous.md`, **WS** `user_review_fix_plan_writing_instructions.md`, **WA** `user_review_fix_plan_writing_instructions_autonomous.md`, **PA** `task_plan_writing_instructions_autonomous.md`. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**. No test pins these phrases; if you find one that does, return a `blocker` naming it.

### Targets

- OC, PC, FC, WC, DA, WS, WA
- PA, for the disclosure clause alone

**Work:**

- [ ] **Opening, OC and FC.** Replace the first two sentences after `You are the **orchestrator**.` (the tour of the phases, ending `without supervision between phases.` or `between items or phases.`) with: `Run the phases below in order, without supervision between them, by dispatching the specialist agents each phase names.` Keep the rest of the paragraph.
- [ ] **Tables and Setup, OC and FC.**
  - Cut the `<app_dir>` row. In the `<app_root>` binding row, make the meaning cell read `The flow's app root, as your fork's table resolves it.` and cut the `## Setup` step 3 entry from its `Used at` cell, because that step does not use it.
  - In the `<test_cmd>` row, cut from ``**Only `` to the end of the cell: the sentence on which phase's wrapper consumes `<test_cmd>` and the one on the same wrapper's type check. `## Phase G — Run gates` states both in each file.
  - Replace the **Phase-gated rows.** paragraph. In OC: ``**Phase-gated rows.** A path above under `<state_dir>/business_parity_*` exists only while `phases.parity` is `true`, and one under `<state_dir>/qa_*` or `<state_dir>/ui_test_*` only while `phases.qa` is `true`. With its phase off, an absent one is not a missing file.`` In FC, the same without the parity clause.
- [ ] **The record step.**
  - OC and FC, `## Phase boundaries`: end the first sentence at `run that file's record step.` and the last at `A phase that owes no block writes nothing.`
  - OC and FC, Phase D: make the `**Write the dispatch-additions record.**` paragraph read ``**Write the dispatch-additions record** for Phase D (`## Phase boundaries`) **before** the D.2 summary below, anything added in Phase D itself included.`` In FC, cut the rest of that paragraph, on rounds appending to one file: the dispatch policy owns where a block goes.
  - PC and WC, `## Convergence`: ``**Write the dispatch-additions record.** If this loop owes a block under `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The entry format`, run that file's record step **once here, before the hand-off**. Best-effort, never a gate: log a failure and hand off unchanged.`` In PC write `If either loop above owes`.
- [ ] **The disclosure line and the hand-off.**
  - In OC, PC, FC, WC, DA, WS and WA, replace ``gives it (including its `none` form, which is a normal outcome)`` with ``gives it, its `none` form included``. WA's parenthesis goes on to define `<N>`: keep that definition as its own clause. PA's parenthesis is the same without `which is a normal outcome`: give it WA's new wording, with its definition of `<N>` kept. In PC and WC, replace `This one value is **yours**, not a writer's:` (or `the writer's`) with nothing, keeping the sentence on `<N>`.
  - In PC and WC, cut the sentence that closes `## Convergence`, opening `Whether the flow stops at the hand-off`. The closing list of each already forbids deciding that.
- [ ] **The closing bullet, OC, PC, FC, WC and DA.** Cut the bullet opening `Do NOT add anything to a dispatch prompt beyond`. Each file already states the rule, with the same pointer, at the step that composes a prompt.

**Shared text in these files that stays, and who needs it.** Make no other change to it.

| Kept text | Who reaches the wrong answer without it |
|---|---|
| Lead-in: where bindings resolve | An orchestrator that meets `<escalate>`, finds no value in the core, and guesses one. |
| Lead-in: where path placeholders resolve | An orchestrator that enters one core from another family and writes a QA review into another round's folder. |
| Lead-in: where the table's tokens resolve | An orchestrator that looks for a configured value in the fork. |
| `<state_dir>` row: default, and no dot-named segment | An orchestrator whose configuration omits `stateDir`, or holds a value the tool layer protects. |
| `<scripts_dir>` row, its first sentence | An orchestrator that looks for a wrapper under the plugin. Task 10 cuts the sentence on the QA helper scripts from every file that carries it; leave it here. |
| `<test_cmd>` row: run as-is; the refused-call form; `<none>` | An orchestrator that rebuilds a command, stops on a refusal, or substitutes its own type checker. FC's reader enters OC's Phases E and G without reading OC's table. |
| `<qa_port_seed>` and `<default_branch>` rows | An orchestrator that guesses the first port at E.0, or counts commits against a remembered branch at D.2. |
| `<parity_vocabulary>` row | An orchestrator with parity off that reads an unset key. |
| `You were dispatched via a mode fork` | An orchestrator that opened the core alone. |
| `An unbound binding is a stop condition` | An orchestrator that invents a value for a missing binding. |
| `You do not edit code, you do not commit`, with the parenthesis naming what it does run | An orchestrator that fixes a typo itself, or waits for an agent to start the dev server. |
| **Context discipline.** bullets and the long-output sentence | An orchestrator that opens findings files or repeats a report, and runs out of context. |
| **Working directory**, **STOP**, counter and halt text | An orchestrator that uses `cd`, clears the operator's stop, or trusts a stale count. |
| **Compose the prompt** and its pointer | An orchestrator that adds its own verdict to a reviewer's prompt. |
| `Do NOT run a section that uses a binding your fork has not bound`, with its second sentence | An orchestrator that halts on a path placeholder, or runs on without a binding. |
| `Carry these facts`, `do not paste`, `do not open the files` | An orchestrator that opens the plan to describe it. |
| `error` route sentences | An orchestrator after a third failing return: `agent_return_contract.md` sends it to the route of that name. |

**Where the cut facts live.** What an `init` run writes for a phase that is off: `cli/templates/state-dir/README.md`. How cores and forks share text, and where the dispatch policy's record goes: `docs/instruction-files.md` sections 2 and 6. The tour of the phases: each phase's own heading. Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'then the Run gates phase, which runs the whole-tree type check' -e 'A gated directory that is absent' -e 'and that ordering rule itself' -e 'the one ordering this phase adds' -e 'which is a normal outcome' -e 'gives it (including its' -e 'has exactly one write point' -e 'Whether the flow stops at the hand-off' -e 'Do NOT add anything to a dispatch prompt beyond' -- plugin` prints nothing.
- Each of the five files that lost the closing bullet still cites `dispatch_discipline_instructions.md` where it composes a prompt.
- OC's `## Setup` paths, headings, halt lines and fenced blocks are unchanged in `git diff HEAD`.
