### Task 4 — Read the milestone in the flow host with its output unchanged

**Goal:** The flow host reads GraphScene's label under its new names, decides the same resume, and prints the same lines.

**Depends on:** Task 1 (`RouteEdge.milestone: str | None`), Task 2 (`MilestonePassage`, a frozen dataclass with the one field `name: str`, exported from `graphscene`) and Task 3 (the planning graph carries `P1` and `P2` under `milestone`).

**What stays DevScene's.** In this package a milestone's value is a ledger entry id, so the host still speaks of its ledger. These do not change: the printed line `ledger: <id>`, the printed-reads record's tag `["ledger", <entry>]` with its version 1 and its refusal text, the function name `_ledger_loop`, and everything about the flow-progress ledger itself.

**What an older saved walk does.** GraphScene refuses a walk saved in an earlier version with a `ValueError`. `decide_planning_entry` already treats that as a lost walk and lets the ledger choose the entry. Add no migration and no fallback.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py`
- `devscene-flow-host/src/devscene_flow_host/host/printed_reads.py`
- `devscene-flow-host/src/devscene_flow_host/commands/render.py`
- `devscene-flow-host/README.md`

**Work:**

- [ ] `planning_entry.py`: `_ledger_loop` compares `edge.milestone == entry`, `_usable` tests `MilestonePassage(_P1) not in action.passed`, and the import and the docstring's "`P1` open inside `P2`'s loop with no `LedgerPassage("P1")`" use the new name.
- [ ] `printed_reads.py`: import `MilestonePassage`, encode `["ledger", passage.name]`, and decode that tag to `MilestonePassage(fields[0])`. The bytes written stay the same, so a record an earlier run wrote still reads back.
- [ ] `render.py`: `_passed` matches `MilestonePassage` and appends `f"ledger: {passage.name}"`.
- [ ] `README.md`: the paragraph on when a saved step is unusable names `MilestonePassage("P1")`. In `## Differences from flow-walker.sh` → **The graph.**, both mentions of format 6 as the format the command reads become format 7; the sentence about Bash and format 3 stays.

**Verification:**

- `git grep -nE 'LedgerPassage|edge\.ledger|passage\.entry' -- devscene-flow-host/src devscene-flow-host/README.md` prints nothing.
- `git diff` changes no string literal of `render.py` other than the expression inside `f"ledger: {…}"`, and no string literal of `printed_reads.py`.
- The type check passes.
