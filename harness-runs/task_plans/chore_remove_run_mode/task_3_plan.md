### Task 3 — Restate the flow-progress ledger contract without the run mode

**Goal:** Restate `plugin/instructions/autonomous_pause_and_ledger.md` so that a ledger's `## Run mode` block records only what the launcher controls, and so that a `[-]` entry has exactly two provenances: a `phases.*` flag and the execution environment. A ledger written before this branch must keep resuming with its `[-]` entries intact.

**Where this task stops.** This task owns the ledger's shape and its rules. It edits no file that cites them. The forks that write the block are Tasks 5 and 7, and they restate nothing of it. The cores and forks that read `[-]` provenance for a Done summary are Tasks 6 and 8. The flow host's readers are Task 15. `plugin/instructions/run_mode_instructions.md` itself is deleted by Task 9.

**The block this task fixes, which every later task cites.** Both fenced templates in `### 1.3 Templates` read:

```
## Run mode
- phases: parity=<true|false>, qa=<true|false>, docs=<true|false>   (from devscene.config.json, read at this write; an unset flag is false)
- remote-skipped: <phase ids this run's execution environment cannot run — today only `qa` — comma-separated, or `none`>   (from the launch prompt's remote-job clause, read at this write; `none` for a local run)
```

The heading text stays exactly `## Run mode`. `devscene-flow-host`'s graph-change gate and ledger readers key on it, so it is a wire, and renaming it would fault every ledger already on disk. The `Source:`, `- skipped:` and `- ignored:` lines are gone from both templates.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] **`### 1.3 Templates`.**
  - Replace the `## Run mode` block in both fenced templates (task engine and user-review engine) with the block above, byte for byte.
  - Under the templates, add one short paragraph:
    - the heading is kept as a wire, and the paragraph names the readers that key on it (`devscene-flow-host/src/devscene_flow_host/host/graph_change.py`, `devscene-flow-host/src/devscene_flow_host/records/ledger.py`);
    - a ledger already on disk may carry block lines this template does not write (`Source:`, `- skipped:`, `- ignored:`), and no reader acts on them;
    - the `[-]` entries such a ledger carries stay resolved, under §1.5's rule that seeding is the only act that resolves a `[-]`.
- [ ] **The `[-]` marker and its admissible set.**
  - Restate the `[-]` bullet with **two** provenances. Each is knowable at creation and recorded on its own line: a `phases.*` flag that is `false` (the `phases:` line), and the execution-environment exclusion (the `remote-skipped:` line).
  - Restate the admissible set as the entries those two reach: `A1.5g`, `A1.5f`, `P2` and `E` in the task-engine template, and `R4` in the user-review one.
  - Restate the switch list:
    - `phases.parity` → `A1.5g`, `A1.5f`;
    - `phases.qa` → `P2`, `E`, `R4`;
    - `remote-skipped: qa` → `E`, `R4`, never `P2`;
    - `phases.docs` → nothing.
  - `A2g` / `A2f` move to the never-seeded side. No flag gates the architecture review, and it always runs. Say so once.
  - Restate the **Passed by exclusion** bullet and the `P2` paragraph for the `phases.parity` / `phases.qa` provenance only. The business-parity plan gate that `phases.parity` switches off counts as passed, so `P1` and `R1` still flip.
  - Restate **Keep the four provenances apart** as three: `no_ui` (the flow's own finding, not a `[-]`), a `phases.*` flag, and the remote-job exclusion.
- [ ] **The block paragraph and the `remote-skipped:` line.**
  - Restate **The `## Run mode` block** paragraph for the two data lines it now carries, both written affirmatively even when there is nothing to exclude (every `phases.*` recorded, false included; `remote-skipped: none`).
  - The `remote-skipped:` line carries **phase ids, spelled as `devscene.config.json` → `phases` keys** (today only `qa`), never ledger entry ids. Remove its "run-mode directive ids" wording and the pointer to `run_mode_instructions.md`.
  - Keep the `- graph-hash:` sentences as they are, except "the run-mode readers key on `skipped:`, `ignored:`, `phases:` and `remote-skipped:`", which becomes "the readers key on `phases:` and `remote-skipped:`".
  - Delete the closing "For what a directive id is … see `run_mode_instructions.md`" sentence.
- [ ] **`### 1.4 Creation`.**
  - On both engines' create and re-seed paths, the fork writes the block from the flags it read from `devscene.config.json` and the launch prompt's remote-job clause. It seeds a `[-]`-eligible entry `[-]` when the `phases.*` flag gating it is `false`, or when the recorded `remote-skipped:` line names `qa` and the entry is `E` or `R4`.
  - Remove every "run mode the fork read at its Setup" and "`skipped:` id names it" clause.
  - Restate the **Tie-break** paragraph for `phases.*` only: a mid-branch flag edit means editing the live file, the recorded `phases:` line and the markers it seeded in one act. Delete its run-mode half, including the pointer to `run_mode_instructions.md` → `## The durable record`.
  - Restate the user-review re-seed's sentence on the remote line as it stands, without the run mode.
- [ ] **`### 1.5`, `### 1.7` and the sweep.**
  - Remove "run-mode skip" / "by a run mode" from §1.5's never-flip-`[-]` paragraph and §1.7 step 2. Each lists the remaining provenances, a `phases.*` flag or the execution environment, and §1.7 keeps "a `[-]` entry is not a `[ ]` entry" unchanged.
  - Leave §1.6, §1.8 and §2–§3 untouched, apart from any sentence the sweep below finds.

**Verification:**

- `git grep -n -i -E 'run[ -]mode|run_mode_instructions|skipped:|ignored:|directive' -- plugin/instructions/autonomous_pause_and_ledger.md`: every hit is the kept `## Run mode` heading, the new paragraph naming the lines an older ledger may carry, or the `remote-skipped:` line. No hit describes a run mode as an input.
- `git grep -n -F '## Run mode' -- plugin/instructions/autonomous_pause_and_ledger.md` still shows the heading inside both fenced templates.
- `git grep -n -F -e '### 1.1 File' -e '### 1.3 Templates' -e '### 1.4 Creation' -e '### 1.6 How to flip' -e '### 1.7 Resume-from-ledger' -e '### 1.8 Completion check' -- plugin/instructions/autonomous_pause_and_ledger.md` lists every heading the corpus cites, unrenamed.
- The `hr_ledger_phases` note in §1.3 is unchanged, and no entry id was added, renamed or removed from either template.
