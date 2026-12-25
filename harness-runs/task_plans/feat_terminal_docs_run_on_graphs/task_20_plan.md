### Task 20 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` tells a maintainer who reads each plugin file and what a change to it reaches. Bring it in line with the two new modules and the shorter docs flow, and point the sandbox's document of record at the commit rules' new home.

**Depends on:** Task 16 (`plugin/instructions/terminal_walk.md`, and `plugin/instructions/commit_calls.md`, which now holds `## Commit mechanics (single source of truth)`), Task 17 (the docs flow now holds the session's part and the prompt blocks) and Task 18 (the screen's instructions no longer cover the docs engine's session).

### Targets

- `docs/instruction-files.md`
- `docs/sandbox-record.md`

**Work:**

- [ ] `## 1. Who cites each shared module`: add an entry for `terminal_walk.md`, open to new citers, since the task and user-review flows will join it, and one for `commit_calls.md`. Derive each list by grep and never from memory.
- [ ] The same section: correct the lists the change touched. `docs_orchestration_instructions_autonomous.md` leaves the closed list of documents that activate `dispatch_discipline_instructions.md`, so the prose that counts six becomes five; the reason is that this flow's prompts are the flow host's and nothing may be added to them. The lists of `agent_return_contract.md`, `main_repo_resolution.md` and `untrusted_input.md` keep it, because the file still points at each. The command leaves the list of `prompt_injection_screen.md` when it no longer names that file.
- [ ] `## 10. Other notes` → `### The docs-catalog loop`: drop the note on the dispatch ceiling, which no route has any more. Say that both routes build their prompts from this file's blocks. Take the notes on the loop's routes, the registers, the commit and the summary steps back to the flow host's modules that own them, and point the checklist format's note at its new home and its readers.
- [ ] `## 8. The prompt-injection screen`: the opening sentence and the bullet on a halt in the docs engine now concern the flow host on that engine.
- [ ] `docs/sandbox-record.md`, residual 19, the bullet **The trailer rests on the commit point.**: the sentence that starts "Its one remaining flow caller is" cites `plugin/instructions/commit_calls.md` → `## Commit mechanics (single source of truth)` and names the docs phase's per-document commit (`plugin/instructions/docs_phase_instructions.md`) as the plain form's one remaining flow caller. A docs catalog run is no longer one: on both routes the flow host commits its documents through `--artifact docs-catalog-document`, whose subject the wrapper builds. Change nothing else in the file.

**Deviations from plan:**

- `docs/analyze.md`, not a target, quotes the sentence of `docs/instruction-files.md` that counts the activating documents. Its quote and the "seventh activator" beside it now say five and sixth, so the quote still matches.
- The list of `prompt_injection_screen.md` stated no kind of file it leaves out and missed some citers. It now names what it leaves out, and gains the missing ones: the second copy of the docs setup graph, both copies of the screen script, the flow host's `README.md` and `core_agreement.py`, and the corpus test.

**Verification:**

- For each list this task touches, the files it names equal what `git grep -l '<module>' -- plugin docs cli devscene-flow-host` finds, less the kinds of file the list itself says it leaves out.
- `git grep -n 'MAX_TOTAL_DISPATCHES\|dispatch ceiling' -- docs/instruction-files.md` shows no statement about the docs flow.
- `git grep -n 'docs_orchestration_instructions_autonomous' -- docs/sandbox-record.md` has no hit, and the heading the new citation names exists in `plugin/instructions/commit_calls.md`.
