### Task 20 — Update the maintainer notes on the instruction files

**Goal:** Someone who edits the plugin's instruction files learns from `docs/instruction-files.md` that a typed round's gates are the flow host's, and where a change to them has to be made.

**Depends on:** Tasks 1 to 6 for the modules and Tasks 15 to 17 for the instruction files. The facts:

- The user-review fixes fork runs its core's QA.1+ and Phase D. That core's Phase A, QA.0 and Phase G serve the semi-autonomous fork as steps. In every autonomous round the flow host makes the fixes, the update and the gates.
- Row `G.4` of the unit loop is run by a session in the semi-autonomous flow alone, for task runs and rounds.
- The flow host flips `R1` to `RU` and `RG`; the fixes fork flips `R4` and the entries from `R5d` on.
- `host/review_gates_run.py` drives a round's gates on both routes. `host/gate_units.py` and `host/terminal_gates.py` keep the user's files out of them in a typed one.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] `## 2. The mode contract`: what each autonomous fork covers and what a typed round's session part holds. In `### Sanctioned cross-fork anchors` change nothing, unless a citation named there went.
- [ ] `## 3. The unit loop`: who runs row `G.4`, and the modules a change to a round's gates also reaches.
- [ ] `## 4. The ledger and the pause protocol`: who keeps the ledger in which part of a round, and which entries the flow host drives.
- [ ] `## 7. The user-review families` → `### The fixes loop`: the note on Phase G, for both routes, with the graph, the prompts' blocks and the modules a change reaches.
- [ ] `## 9. The improvement observations`: the flow host's entries of a typed round now run to its passed gates, handed over by the same one call; and which facts of the gates the session derives itself, from `## Override I`.

**Verification:**

- `git grep -nE "\bRU\b|\bRG\b|Phase G|updated UI-test plan|UI-test plan update" -- docs/instruction-files.md`: every hit agrees with the facts above.
- `## 1. Who cites each shared module`: re-derive the entry of every module whose citations Tasks 15 to 17 changed, and correct it.
