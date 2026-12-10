### Task 5 — Name the macOS arm in `AUTONOMOUS_FLOW.md`'s Run gates row

**Goal:** `plugin/docs/AUTONOMOUS_FLOW.md`'s Run gates phase row says the gate launcher *"on a bubblewrap host starts the round's gates under its own sandbox"*. After Task 2 it does the same on macOS, under a Seatbelt profile through `sandbox-exec`. Say so in that row.

**Depends on:** Task 2. With the base profile's sandbox on, the launcher starts the round's gates under its own sandbox on a bubblewrap host (Linux, WSL2) and on macOS, and answers `pending`. With the sandbox off it answers `in-session`. A host with neither refuses. The engine session's G.1 and the run driver issue it unchanged, through `<gate_launcher>` and `host/gate_round.py`.

**Story-wide constraints this task acts on.** No adopter's value is a literal in `plugin/`: keep `<scripts_dir>` and every placeholder byte for byte. Keep every cited anchor (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates`, `## Phase G — Run gates`) as it is. The row's hand-off clause *"handing the engine session off at `G` on `fail` or `in-session`"* stays: `in-session` still hands off, now only for a disabled sandbox. The core's G.1 and driver paragraph name no host and are not edited (story index, `## Scope register` rows 37 and 38).

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md` — the Run gates phase row of its routing table.

**Work:**

- [ ] Replace *"which on a bubblewrap host starts the round's gates under its own sandbox"* with wording that names both hosts. On a bubblewrap host the launcher uses `bwrap`; on macOS it uses a Seatbelt profile through `sandbox-exec`. In either case the gates run under the launcher's own sandbox. Add only the words that change needs (`.claude/context/plugin.md` → `## Writing agent prose`, *"An agent's growth is paid for by behaviour"*).

**Verification:**

- `git grep -n "bubblewrap host" -- plugin/docs/AUTONOMOUS_FLOW.md` shows the row naming macOS beside the bubblewrap host.
- `git diff` touches that one table row and nothing else in the file; every `${CLAUDE_PLUGIN_ROOT}` citation in the row is unchanged.
- The citer sweep `plugin/docs/README.md` names for `AUTONOMOUS_FLOW` finds no citer of a renamed heading: no heading changed.
