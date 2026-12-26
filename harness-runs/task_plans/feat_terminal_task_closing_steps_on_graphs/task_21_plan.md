### Task 21 — Take the task run's closing steps out of the shared modules

**Goal:** The ledger's module and the two closing modules say what the session of a user-review round does, and no longer give a typed task run's session a closing step.

**Depends on:** Task 20. The facts: in a task run the flow host flips every entry but `E`, writes the digest and the observations, and makes the completion check, on both routes. The task fork uses the observations module for its rules, its trip-wires and its entry format alone, and writes its notes to a scratch file. The user-review fork activates both modules whole, as before.

**Where this task stops.** The digest's entry format and the driver's block keep their text, because the flow host writes from them. The completion check's predicate and its four dispositions stay, because the flow host's question restates them.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/instructions/clarification_digest_instructions.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md` §1.5: the orchestrator's row is `E` alone, and every other entry of a task run is the flow host's. §1.6, §1.7 and §1.8: which of their sentences speak of a session's flips or check in a task run, and what holds for the user-review engine, whose steps stay. The template of `### 1.3` keeps every line, because the ledger is created from it.
- [ ] `improvement_observations_instructions.md`: where the step runs, `## The script-driven path — what the run driver writes`, and the label rules lose the case of a session that writes under a task run's closing label. A fork whose Override names a notes file follows only the sections that Override names. The rules, the trip-wires and the entry format keep their text.
- [ ] `clarification_digest_instructions.md`: the task flow's `Dc` is the flow host's on both routes, so the session's half speaks of the round's `R5c` alone.

**Verification:**

- Every heading and label of the three files that another plugin file, a test, or a flow host module cites is unchanged: check each with a fresh grep, among them `### 1.8`, `### 1.3 Templates`, `## The entry format`, **The match's one case rule.** and **Wrapper exit status (surface the error).**
- Followed literally, a user-review round typed in a terminal does every closing step it did before.
- No line gives a typed task run's session a step after `E`.
- The tree guards these files select pass, each run through the single-file command.
