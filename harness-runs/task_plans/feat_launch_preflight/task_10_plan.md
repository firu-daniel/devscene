### Task 10 — Record the setup row in the developer docs and validate its graph at gate 3g

**Goal:** Record this branch's decisions where `docs/` holds decisions of record, describe the driver's new place in the watcher's launch sequence, and make gate `3g` validate the setup graph against the format-6 schema beside the planning graph.

**Depends on:**
- **Task 1.** It ships `cli/templates/scripts/flows/task_setup.graph.json`.
- **Task 4.** The walk is at `<stateDir>/.flow_walker_state/<flow>/<percent-encoded branch>.json`. An old-layout walk is rebuilt, and the record stores stay per branch.
- **Task 8.** It sets the drive order: kill switch and STOP; the branch check, a fault; the setup rows; `require_ledger`; the gate over the setup and table graphs; the rows.
- **Task 7.** It writes the missing-prompt park, checked before it is written and raised by `task_setup check_task_prompt`.

  The decisions below are the story index's `## Context` bullets. Record them as stated there, not re-derived.

**How this task's implementer reads the conventions.** This is the catch-all layer's task, so read every configured layer's conventions document. In particular, `.claude/context/conventions.md` → `## Documents of record` governs how a decision and a changed decision are recorded.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/development.md` — **Gate 3**, leg `3g`
- `schemas/README.md` — the format-6 paragraph
- `package.json` — the `validate:graphscene-schema` script

**Work:**

- [ ] `docs/flow-graph-walker.md`:
  - **`## 5. The two drivers` → **The loop.****. Give the new drive order.
  - **The walk-store decision.** Add a dated `**Changed <the date this task lands> (feat_launch_preflight).**` record, in the form the file's earlier **Changed** records take, stating:
    - the per-flow path, and that an old-layout walk is rebuilt rather than refused;
    - that the record stores stay per branch, because only the planning flow's rounds write them;
    - that pins and the watcher's reset that keeps `pin/` are not built, because the setup graph commits nothing. They exist to resume a commit node across a reset, and land with the first row whose graph commits.
  - **The setup row.** Record its decisions in a short **Decision.** paragraph:
    - one `task_setup` graph, extended by the screen and ledger items;
    - `SETUP_TABLES`;
    - the branch check as a fault;
    - the gate's digest covering the setup graph, and why it runs after the setup row;
    - the setup session left running on this branch.
- [ ] `docs/watcher.md`:
  - **The shipped-file table.** Add a `flows/task_setup.graph.json` row beside `flows/task_plan_writing.graph.json`: the task engine's setup graph, read only by the run driver, which loads and hashes it.
  - **`**The sequence: three sessions in one launch subshell.**`.** Add that the driver first runs the branch check and the task engine's setup row, the preflight the setup session also runs, before it reads the ledger. The driver's own missing-prompt park can only arise if the prompt disappears after the setup session.
- [ ] `package.json` → `validate:graphscene-schema`: add `-d cli/templates/scripts/flows/task_setup.graph.json` beside the planning graph's `-d`, in the same form.

  `docs/development.md` → **Gate 3**, leg `3g`: say it validates the planning graph and the setup graph `cli/templates/scripts/flows/task_setup.graph.json`.

  `schemas/README.md`: the format-6 sentence names both graphs that `init` copies into the adopter's scripts directory.
- [ ] Re-run the story index's three derivation entries and confirm that every site they print is a register row and that each `change` row this task owns is made. The rows are 16, 18, 19, 23, 25 and 32. Rows 5–6 are Task 1's, row 27 is Task 2's, and rows 8–14 are Task 9's.

**Verification:**

- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_setup.graph.json` exits `0`. This is the validator form the edited script line uses, applied to the one graph it adds. The script itself is gate leg `3g` and runs in the Run gates round.
- Each of the story index's derivation entries 1–3, re-run verbatim, prints only files that appear in the register.
- The dated **Changed** record names no expected count and cites the symbols it describes (`host/store.py` → `walk_state_path`, `host/phases.py` → `SETUP_TABLES`, `host/engine_run.py` → `run_engine`).

**Deviations from plan:**
- The setup row's decisions are recorded as their own `## 5` subsection, `### The setup row runs first`, carrying **Decision.**, **Reason.** and **Cost.** as every `## 5` subsection does, rather than a lone **Decision.** paragraph; **The loop.** and the dated **Changed** record point at it.
- `docs/watcher.md` → **The sequence: three sessions in one launch subshell.**: besides the planned sentence, the stop's second `consumed:` line is now described as the pairs delivered to a writer *or that answered a setup park*, because `run_setup` reports a setup park's answered pairs as consumed (`host/setup_run.py` → `run_setup`); the old wording would be false. Same register row (25).
- Line-number citations of `docs/flow-graph-walker.md` exist only in the dated research records under `docs/run-phases-graph-research/` (probe: `grep -rno "flow-graph-walker.md:[0-9]*"`); the anchors at 244 and 366–367 already did not resolve at `HEAD` (the `context_notes:` bullet they quote sits at 388), and the cited records are point-in-time and out of this story's scope, so they are left as they are. Every insertion here sits below the still-earlier anchors at 162 and 211.
- Gate leg `3g` itself (`npm run validate:graphscene-schema`) is deferred to the Run gates phase, as the plan states; its one added graph was validated with the same validator form.
