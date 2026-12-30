# Run state record research — One file or two, and in what format

**Who reads this:** the maintainer deciding how structured run state is held, and the planning sessions of `chore_remove_run_mode` (#525), `feat_setup_ledger` (#526) and the user-review engine's setup row. Those sessions must know where the top block, the `screened:` lines and the graph hash end up. **It owns:** the comparison of one Markdown ledger, one structured file, two files and a narrower split; the recommended shape, its paths, format, schema, owner and writer; what the commit wrapper needs; and the landing order against #525, #526 and the rest of #504. **It does not own:** the full inventory of run state (fork 01); where records live after merge and who may write them at once (fork 03); prior art (fork 04); keeping artifacts off the default branch (fork 05).

## How this was researched

Date: 2026-12-04, branch `chore_run_state_record_research` at `d9a6d914`.

**Route:**
- `plugin/instructions/autonomous_pause_and_ledger.md` § 1;
- the prompt-injection screen's instruction and script;
- the commit wrapper and its library;
- every shell reader of `flow_progress/` (`grep -rln "flow_progress\|_progress\.md"` over `scripts`, `cli`, `plugin` and the flow host);
- the flow host's `records/{ledger,graph_hash,config}.py` and `host/{screen_record,screen_functions,graph_change,commit_points,engine_run,phases}.py`;
- `cli/src/doctor/checks.ts` for `jq`;
- `schemas/README.md` and `plugin/schemas/`;
- `cli/src/generators/stateDir.ts` and `docs/flow-graph-walker.md`;
- issues #504, #525 and #526;
- the 181 ledgers committed under `harness-runs/flow_progress/`.

In revision, I checked each of the review's findings against its source. I also read the revised forks 01 and 03, and the brief's added framing that ledgers already on a branch get no backward compatibility (`_brief.md:21`).

`.claude/context/conventions.md` and `.claude/context/devscene-flow-host.md` are tracked but absent from this working tree, so I read them with `git show HEAD:<path>`. `scripts/` and `cli/templates/scripts/` hold byte-identical copies of the wrapper, its library and the screen script (`diff -q` printed nothing), so citations name `scripts/`. Nothing was run, and no web source was used.

Statements are **Documented** (a cited file says it), **Inference** (this fork's conclusion) or **Unverified**. An unlabelled sentence with a citation is Documented.

**Searches that found nothing:**
- No shell reader of the `- graph-hash:` line (`records/graph_hash.py:3-4`).
- No code reader of `phases:` or `remote-skipped:`.
- No `merge=` driver for state files. The shipped `gitattributes` leaves merge strategies to the project (`cli/templates/repo/gitattributes:4-6`).

## 1. What the ledger carries, by lifetime and writer

Two properties of each line form decide this question: **how long it lives** (one round, or the whole branch), and **who writes it** (an agent with the `Edit` tool, or code).

| Line form | Lifetime | Writers today | Readers today |
|---|---|---|---|
| Header `# Flow progress — <branch>   (engine: …[, round <n>])` | one round (`autonomous_pause_and_ledger.md:248-255`) | agent forks | `hr_ledger_phases` (`scripts/lib/harness-run-lib.sh:2880-2900`); the re-seed comparison (agents) |
| Phase marks `- [ ]/[x]/[-] <id>. …` | one round | agents (`:297-301`); the wrapper's `--flip` (`commit-on-branch.sh:980-1002`); `flip_ledger_entry` (`host/commit_points.py:204`) | `hr_ledger_phases`; `control_ledger_next_var` (`remote-run.sh:6541-6560`); `ucl_ledger_entry` (`unit-commit-lib.sh:187`); `records/ledger.py:198-248`; agents (§1.7, §1.8) |
| `phases:`, `remote-skipped:` | one round, re-recorded on re-seed (`:259-265`) | agent forks | agents only: §1.8 (`:431-438`) and the Done summary (`:138-142`) |
| `skipped:`, `ignored:`, `Source:` | removed by #525 | — | — |
| `- graph-hash: sha256:<hex>` | **one ledger generation**: a re-seed drops it, and "a ledger without it has not been driven yet" (`:210-216`) | the run driver only (`host/graph_change.py:320-343`) | `read_recorded_graph_hash` (`records/ledger.py:226-237`) |
| `  - screened: <path> sha256=<hex>` under `P0`/`R0` | **the branch**: carried across every re-seed (`:285-287`) | `append_screened_line` (`host/screen_record.py:58-99`); agent forks at creation, re-seed or flip (`prompt_injection_screen.md:74`) | `prompt-injection-screen.sh plan`, as `grep -F -x` over the whole file (`scripts/prompt-injection-screen.sh:609-626`) |

Inference:
- **The marks, their provenance, the round and the graph hash share a lifetime.** `phases:` and `remote-skipped:` are written in the same write that seeds the `[-]` marks (`:233-243`). A mid-branch change edits the config, the line and the markers "in one act — all three, or none" (`:276-279`). The graph hash exists so that "a run's graphs and its ledger stay in step" (`host/graph_change.py:1-2`), which makes it a fact about this ledger generation.
- **Only `screened:` outlives the checklist.** That is why an agent must copy it into every re-seed (`user_review_fix_plan_writing_instructions_autonomous.md:124`, `:129`). It is the only branch-scoped fact in a file built to be reset per round.

The same file has four line-surgery writers in two languages: `screen_record._replace` (`:102`), `graph_change.write_graph_hash` (`:320`), `commit_points.flip_ledger_entry` (`:204`) and `ucl_ledger_tick` (`unit-commit-lib.sh:211`). Agents also edit it by hand for every flip-alone (`autonomous_pause_and_ledger.md:328-329`).

## 2. What every option must meet

### 2.1 Who still writes and reads the ledger

**Writers today:**
- The setup session creates the task ledger (`task_plan_writing_instructions_autonomous.md:160`).
- The orchestrator flips `A`–`D` by editing the file and calling `ledger-flip` (`plan_orchestration_instructions_autonomous.md:170-173`).
- The fix-plan and fixes forks own `R0`–`R5` (`autonomous_pause_and_ledger.md:297-301`).
- Code flips `P1`–`P3`.

**What #504 changes:**
- After #526, code creates the task ledger, its top block, the seeded `[-]` marks and `P0` (#526 → opening list).
- Each later #504 item moves one phase's tick into a function node's `--flip` (`:325-327`).
- Agent writers remain until the user-review rows land and **No orchestrator session left** ends the engine sessions.

So agents will hand-edit marks for months. Inference.

**Readers:**
- Agents read the ledger on every re-entry (§1.7) and at §1.8.
- `/devscene:branch-resume` names the marker set (`plugin/commands/branch-resume.md:29`).
- Three shell readers, none using `jq`: `hr_ledger_phases`, `control_ledger_next_var` and `ucl_ledger_entry`.
  - `hr_ledger_phases` is called by the watcher (`autonomous-watcher.sh:3898`, `:6664`), by the progress-comment poster (`remote-run.sh:5401`) and by `hr_run_ledger_state` (`harness-run-lib.sh:2963-2974`).
- Check 15 parses the §1.3 templates (`devscene-flow-host/tests/core_agreement.py:129-132`, `:232`).

### 2.2 `jq` is a hard dependency

`doctor` fails when `jq` is absent or older than 1.5 (`cli/src/doctor/checks.ts:1677-1688`; `docs/cli.md:740`). The screen's `plan` already needs `jq` to read `stateDir` (`prompt-injection-screen.sh:215-217`, `:281`). The run registry is JSON, which the shell library writes and reads with `jq` (`harness-run-lib.sh:143-144`, `:3545`). The jq 1.5 floor limits which constructs may be used (`:522-527`).

### 2.3 The one-commit rule and the wrapper

`ucl_artifact` is "the single declaration of every artifact kind's subject and path set" (`unit-commit-lib.sh:562-564`). `ledger`, `ledger-flip` and `graph-hash` each stage only the ledger (`:609-620`). `--flip` is refused on those three kinds and accepted on every other kind (`commit-on-branch.sh:656-659`). It stages the ledger as an index-only path beside the artifact (`:332-334`).

So a second file needs no new mechanism. Inference.
- A new kind lets `--artifact <kind> --flip <id>` commit the file and a tick together.
- A path absent from both the tree and the tip is skipped with a warning (`:203-212`), so a kind may list an optional file.

### 2.4 The user-review re-seed

The re-seed overwrites the ledger from the template and copies "every `screened:` line of the ledger being replaced" (`autonomous_pause_and_ledger.md:285-287`). The copy is an agent's prose-instructed act. A missed or mangled line means that file is screened again. That costs a dispatch, not safety. Inference.

### 2.5 Schema and validation

`schemas/` holds the configuration's schema. Flow graphs keep theirs in `graphscene/` (`schemas/README.md:3-5`). `plugin/schemas/*.return.json` describe machine-produced documents, and the screen script mirrors one of them by hand in its own `jq` check rather than loading the file (`prompt-injection-screen.sh:172-177`).

The flow host may not import `jsonschema` (`devscene-flow-host/pyproject.toml:6-8`; `devscene-flow-host.md:28-30`). Its readers validate by hand into frozen dataclasses (`devscene-flow-host.md:41-42`). GraphScene's walk state is versioned, and an older version is "refused, never migrated" (`docs/flow-graph-walker.md:170`).

### 2.6 The human view and merge behaviour

No surface beyond the PR diff shows the non-tick state:
- `branch-status` "never opens the ledger at all" (`autonomous_pause_and_ledger.md:418`).
- The progress comment uses only the engine, round and four phase states from `hr_ledger_phases` (`remote-run.sh:381-392`).

Each state file is named by its branch, so `dev` never edits it, and a rebase or refresh cannot conflict on it. Inference. Conflicts need two writers on one branch, which is fork 03's question.

### 2.7 What agents write

The 181 sample ledgers carry `phases:` in three spellings. Every code reader keys on line prefixes, so the drift is harmless. They hold 96 `screened:` lines, at most 6 in one ledger (`grep` over `harness-runs/flow_progress/*.md`).

## 3. The options

| | A: one Markdown ledger | B: one JSON file (± rendered view) | C: ledger = marks only; record = all other state | D: ledger = everything round-scoped; record = `screened` only |
|---|---|---|---|---|
| Agent writers before #504 ends | unchanged | hand-edit JSON, or a new writer for every flip | two files at every creation and re-seed | unchanged for the ledger; none for the record (§4.3) |
| Shell readers | unchanged | all three rewritten to `jq`, plus `ucl_ledger_tick` | `hr_ledger_phases` needs the round from the record | `plan` reads the record; the others unchanged |
| One-commit rule | unchanged | `--flip` re-implemented in `jq` | creation and re-seed commit both files | unchanged; one new kind |
| Re-seed | an agent copies `screened:` lines | a program copies | one round's facts split across two files | copies nothing |
| §1.4's "all three or none" edit | one file | one file | two files | one file |
| Graph hash | stays | a key | a key that must be tied to the round | stays in the ledger |
| Writers per file | four, in two languages | one module | Python, bash and agents | ledger: three; record: one (the screen script) |
| PR diff | readable | marks as JSON | readable | readable, plus a short JSON diff |
| Size of change now | none | largest | medium | small |

**A. Keep one Markdown ledger.**

For A:
- It costs nothing now. Its line forms are stable, and its readers tolerate drift (§2.7).
- #525 does not force anything to move. Its lead keeps `phases:`, `remote-skipped:` and `- graph-hash:` in the block (#525 → Leads).
- A heading rename would touch `write_graph_hash` and `_run_mode_lines` (`graph_change.py:328-332`; `records/ledger.py:135-149`), but that is a cost to every option.

Against A, three grounds:
- the agent copy of `screened:` lines at every re-seed (§2.4);
- screening state stays split: the `SAFE` record sits in the ledger, written by Python and by agents, while the `UNSAFE` record sits in park files written by the screen script (`prompt-injection-screen.sh:179-182`);
- four writers on one file (§1).

A is defensible, and it is the fallback if D's gain looks too small for a new file. Inference.

**B. One structured file.**

For B: one parser, one schema and one writer module. A JSON-plus-rendered-`.md` precedent already ships in `run_analytics/` (`01-state-inventory.md` → §3 item 4).

Against B: it pays off only when no agent writes ticks, and until #504's **No orchestrator session left**, every flip-alone is an agent's `Edit` (§2.1). B also rewrites every shell reader, `--flip` and check 15. A committed rendered view is a second copy that can drift. An uncommitted one leaves the PR diff showing marks as JSON.

Revisit B once the last agent writer is gone. Inference.

**C. The maintainer's lead: marks only in the ledger.**

C over-splits:
- `phases:` and `remote-skipped:` are the recorded reasons for `[-]` marks, and they are edited together with those marks (§1).
- The round is what the re-seed compares (`:248-255`) and what `hr_ledger_phases` reads (`harness-run-lib.sh:2891-2898`).
- The graph hash belongs to one ledger generation. Moved unchanged into a branch-scoped record, it breaks the next round. After an `init --upgrade`, round 2's first drive finds round 1's digest and parks on a false graph change (`graph_change.py:14`). That is the failure #526 → Decided warns of.

So C must tie the hash to the round, and every re-seed must write both files. Inference.

**D. Split only what is branch-scoped.**

The ledger keeps everything round-scoped: the header, the seeding block, the graph hash and the marks. A record holds the `SAFE` screening pairs, which outlive every round. D is C narrowed to the one fact that does not fit a per-round checklist.

## 4. The recommended shape: D

### 4.1 Files and names

| File | Path | Format | Lifetime | Writers |
|---|---|---|---|---|
| Flow-progress ledger | `<stateDir>/flow_progress/<branch>_progress.md` | Markdown, §1.3 template | per round | as today, minus `screened:` lines |
| Run state record | `<stateDir>/run_state/<branch>.json` | JSON, one document | per branch | `prompt-injection-screen.sh verdict` |

The new directory follows the per-purpose directories that already hold one file per branch: `dispatch_additions/`, `clarification_digests/` and `improvement_observations/` (`unit-commit-lib.sh:629-640`). It joins `STATE_DIR_ENTRIES` (`cli/src/generators/stateDir.ts:88-112`) with a README, and its writer runs `mkdir -p`.

Two naming choices, both Inference:
- **Its own directory.** A file inside `flow_progress/` would make that directory's README false: "One append-only `<branch>_progress.md` per branch" (`cli/templates/state-dir/flow_progress/README.md:3`).
- **Named `run_state`, not `screened`.** A later branch-scoped fact can then join it under a new key.

### 4.2 The document

```json
{
  "version": 1,
  "screened": [
    { "path": "devscene/task_prompts/feat_x_task_prompt.md", "sha256": "<64 lowercase hex>" }
  ]
}
```

- **The pairs.** `screened` is a set kept in insertion order, and a pair already present is not appended. Either spelling of an archived answer still matches (`prompt-injection-screen.sh:610-616`).
- **Writes.** Each write replaces the whole document through a temporary file and `mv`, using `jq`'s default 2-space output. A missing file is an empty record.
- **Faults.** An unknown `version`, or a document that fails the shape check, is the script's exit-2 fault, as an unreadable ledger is today (`:625`). It is refused, never migrated, as walk state is (§2.5).
- **Keys.** Keys are lowerCamelCase. This extends the config's rule to a new record; `.claude/context/conventions.md:85` binds only the config's readers. Inference. A later Python reader would name the attributes in snake_case (`devscene-flow-host.md:42`).

**Schema.** There are two routes. One is a JSON Schema file plus a negative fixture, checked by `schemas/validate.mjs`, which mirrors `plugin/schemas` (machine output). The other is the script's own `jq` shape check, which is the runtime validator either way.

With one writer and one reader in the same script, a schema file would be a second statement of the shape that only a test ties to the script. The verdict schema and its hand mirror are in exactly that position today (§2.5). So this fork recommends the script's check plus a fixture test in `cli/test/`, with a schema file added only when a second reader (Python, Studio) appears. The maintainer may prefer the file now. Inference.

### 4.3 Owner and writer

**The screen script owns the record**, as it already owns the `UNSAFE` record. Its header declares the path, the keys and `version`, following "a new persisted artifact joins the module that owns it" (`.claude/context/conventions.md:89`).

**One writer: `verdict`, on exit 0, for engines `task` and `user_review`.**
- `verdict` already writes the `UNSAFE` record through `pis_park_write` (`prompt-injection-screen.sh:179-182`). On `SAFE` it would append the pair, checking before it acts.
- The driver already calls `verdict` (`prompt_injection_screen.md:30`; `host/screen_functions.py:192-213`), so `record_screened` and `append_screened_line` go.
- In the sessions, step 5, "hand over the record" (`prompt_injection_screen.md:72-75`), becomes one commit call, and the agent writers go with it.
- No agent and no Python code writes the record. That removes the two-language writer problem §1 holds against the ledger. Inference.

**`docs` writes nothing** until the maintainer decides otherwise. That keeps "the docs engine records nothing" (`prompt_injection_screen.md:75`). Fork 01 also recommends no docs record, because the checklist's own boxes change its bytes on every flip (`01-state-inventory.md` → §5).

**No Python reader now.** The flow host reaches the record only through the script. A reader in `records/` comes with its first consumer and reads "as the harness's bash reader of it does" (`devscene-flow-host.md:41`).

**Contract changes the maintainer should accept** (Inference):
- **(a) Per-file recording.** A `SAFE` file screened before an `UNSAFE` one in the same launch is recorded before the park. Today "a launch whose screen parks writes nothing to the ledger" (`autonomous_pause_and_ledger.md:292`). The pair is valid. It sits uncommitted until the next record commit, or a tree restore loses it and the file is re-screened.
- **(b) One #526 decision is amended.** "The screen's nodes stay as merged, and `record_screened` finds its ledger" (#526 → Decided) no longer holds, because `record_screened` goes and `task_setup.graph.json` loses a node. "The ledger node writes the `- graph-hash:` line" stands unchanged.
- **(c) "Screen first" becomes possible.** #526 set it aside because it "would need a record `plan` can read before the ledger exists". The record removes that reason. This fork does not reopen "Ledger first".

### 4.4 Commits

| Change | Where |
|---|---|
| New kind `run-state`: subject `chore: Record run state for <branch>`, path `<s>/run_state/<branch>.json`; takes `--flip` | `ucl_artifact` (`unit-commit-lib.sh:565-664`) |
| `ledger` kind stages the ledger **and** the record, so the user-review re-seed's commit carries the pairs its session's screen just recorded | `:609-612` |
| `commit_screened`: `--artifact run-state` instead of `ledger-flip --entry P0` | `host/screen_functions.py:232-243` |
| `graph-hash`, `ledger-flip`, `--flip` | unchanged |

Two choices are left to other items:
- Whether `P0`'s `[x]` rides on the screen's last record commit (`--artifact run-state --flip P0`) or flips alone is #526's lead "`P0`'s mark".
- Whether record commits push is fork 01's point (`01-state-inventory.md` → §3 item 5). An unpushed record costs a remote job a re-screen.

### 4.5 What the ledger becomes

- The header, the seeding block and the marks are unchanged.
- `- graph-hash:` stays where #525 leaves it.
- `P0` and `R0` lose their indented record lines.
- §1.4's carry clause (`autonomous_pause_and_ledger.md:285-287`) and its "later launch appends" bullet (`:288-291`) go.
- A re-seed becomes a plain overwrite, and `flow_progress/README.md`'s "append-only … never rewritten" stays true.

Two remote readers are unaffected:
- `forge_recognised` (`remote-run.sh:4876-4882`) keys on whether the ledger exists, which does not change.
- `control_round_newer_than_ledger` (`:6566-6580`) compares against the ledger's last change. Screen commits no longer touch the ledger, but a re-seed still does, so it holds. Inference.

## 5. Landing order

1. **#525 as planned.** It drops `skipped:`, `ignored:` and `Source:`, and keeps `phases:`, `remote-skipped:` and `- graph-hash:` under a heading of its choosing.
2. **`chore_run_state_record`, a small branch before #526.** It carries the record, the `verdict` writer and `plan` reader, the wrapper kind, the screen nodes, the plugin prose, the state-dir entry and the `scripts/` copies.
3. **#526.** It writes the ledger, hash included, and finds the screen already recording into the record. Its "`record_screened` finds its ledger" decision is amended (§4.3 (b)).

**No migration.** Ledgers already on a branch get no backward compatibility (`_brief.md:21`), so a branch in flight when step 2 lands is restarted. Whether the gate keeps "No line recorded: record and commit" (`graph_change.py:12`) is #526's own question. Under D, a re-seeded ledger still needs that step until the user-review engine's ledger node writes the hash.

Folding step 2 into #526 instead saves a branch, but it puts the user-review fork's prose into #526, which its **Not this branch's work** excludes. Inference.

The rest of #504 is untouched: ticks stay on `--flip`, and the user-review **Preflight and screen** row needs no copy step.

## Proposed decision

- **Two files, split by lifetime, not by tick versus non-tick.**
  - The ledger `<stateDir>/flow_progress/<branch>_progress.md` stays Markdown. It keeps the header and round, `phases:`, `remote-skipped:`, `- graph-hash:` and the marks, which all live for one ledger generation (`autonomous_pause_and_ledger.md:210-216`, `:248-265`, `:276-279`).
  - The record `<stateDir>/run_state/<branch>.json` holds the `screened` `SAFE` pairs, the one fact that outlives a round (`:285-287`).
- **Format:** JSON with `version: 1`, written whole and refused on an unknown version. `jq` is already a hard prerequisite (`cli/src/doctor/checks.ts:1677-1688`). The script's `jq` check is the validator, backed by a fixture test. A schema file waits for a second reader.
- **Owner and writer:** `prompt-injection-screen.sh`. `verdict` writes on `SAFE` for `task` and `user_review`, and `plan` reads. No agent and no Python code writes the record. Docs records nothing until decided.
- **Amends #526:** `record_screened` goes, so "`record_screened` finds its ledger" no longer holds. The ledger node still writes the hash. Recording per file before a park is accepted (§4.3).
- **Commits:** a new `run-state` kind, and the `ledger` kind stages both files (`unit-commit-lib.sh:609-612`).
- **Order:** #525, then `chore_run_state_record`, then #526. No migration (`_brief.md:21`).
- **By party:**
  - **plugin:**
    - `autonomous_pause_and_ledger.md`: the §1.3 screening record and the §1.4 screen entry (`:115-118`, `:281-292`), including the fixed `chore: Flow progress P0 for <branch>` sentence (`:291`);
    - `prompt_injection_screen.md` step 5;
    - `user_review_fix_plan_writing_instructions_autonomous.md:124`, `:129`;
    - `task_plan_writing_instructions_autonomous.md:160`.
  - **CLI and templates:**
    - `ucl_artifact`;
    - `verdict` and `plan`;
    - `STATE_DIR_ENTRIES` and a `run_state/README.md`;
    - the fixed-subject lists (`.claude/context/conventions.md:218-229`; `examples/notes-app/.claude/context/conventions.md:131`);
    - tests `cli/test/{prompt-injection-plan,ledger-phases,unit-commit-lib,commit-on-branch-flip,commit-on-branch-unit}.test.mjs`;
    - the `scripts/` copies.
  - **devscene-flow-host:**
    - delete `host/screen_record.py`;
    - `host/screen_functions.py` (`record_screened`, `commit_screened`);
    - `task_setup.graph.json`;
    - tests `test_screen_record`, `test_screen_functions`, `test_screen_calls`, `test_setup_run` and `test_ledger`.
  - **graphscene:** nothing.

## Dependencies on other forks

- **Fork 01:**
  - It assumes `screened:` is the only branch-scoped, code-writable ledger line. Fork 01's §5 lists the graph hash as "per drive", which D keeps with the ledger.
  - It assumes the docs engine keeps no record (fork 01's §5).
- **Fork 03:**
  - It assumes one writer per branch at a time, records kept on the branch through merge, and no `merge=union` now (fork 03's Proposed decision).
  - Fork 03's stale-record test from history covers the record as well as the ledger.
- **Fork 05:** the record is one more per-branch path to strip, if stripping is chosen.

## Open questions

- `verdict` as the writer, or a flow-host command that the agent paths call? This fork prefers `verdict`: one script, one language, both records.
- Should the docs engine record its pairs?
- `run_state/`, or a file in `flow_progress/`?
- A schema file now, or with the first second reader?
- A separate branch before #526, or folded into #526?
- Is D's gain over A (no agent copy, one screening owner, one fewer ledger writer) worth a new file?
- Owed real-run check: a user-review round ≥2 that re-screens nothing it already passed, with no carry step.

## Fork verdict

Most of the ledger's non-tick lines share the checklist's lifetime: the round, the seeding provenance and the graph hash all belong to one ledger generation. Moving the hash to a branch-scoped record would make later rounds park on false graph changes. Only the `SAFE` screening pairs outlive a round. They are the one line form an agent must copy at every re-seed, and they split screening state across Python, agents and the screen script.

The recommended shape is therefore narrower than the maintainer's lead. The Markdown ledger keeps everything round-scoped. `<stateDir>/run_state/<branch>.json`, versioned JSON written only by `prompt-injection-screen.sh verdict`, holds the pairs. It lands between #525 and #526 with no migration, and amends one #526 decision. One structured file is worth revisiting only once no agent writes ticks. Keeping one file (A) remains fair if a new file seems too much for one fact.

Confidence is high on today's writers, readers and wrapper mechanics. It is medium on the `verdict`-as-writer route, which no run has exercised.

## Review response

- **MF1:** applied. The graph hash stays in the ledger as round-scoped, and the record holds only `screened`. §1, §3 C (with the false-park walk-through), §4 and the verdict are rewritten.
- **MF2:** applied. "Empties" and "forces" are removed. A heading rename is counted as a cost to every option (§3 A), and A is re-weighed on the agent copy, the split screening state and the four writers.
- **SF1:** applied. §4.3 (b), §5 and Proposed decision state that "`record_screened` finds its ledger" is amended. #526's hash decision now stands unchanged.
- **SF2:** applied.
  - (a) `verdict` writes nothing for `docs` (§4.3).
  - (b) Per-file recording before a park is stated as a contract change (§4.3 (a)).
  - (c) Moot: Python no longer writes the record, and the script is the one writer. The flow-host-command alternative stays an open question.
- **SF3:** applied in part. The tests, the fixed subjects, the P0 subject sentence and the remote readers are added to By party and §4.5. `docs/flow-graph-walker.md:235`, `graph_change.py:131` and the graph-hash-only tests are not listed, because the hash no longer moves.
- **SF4:** applied. The citation is now `prompt-injection-screen.sh:179-182`.
- **SF5:** applied. Both fallbacks, the migration paragraph, the fallback open question and the paused-branch owed check are removed. One sentence says in-flight branches are restarted. The gate's step 2 is left to #526 on its own terms (§5).
- **SF6:** applied. §2.8 is cut to two sentences, §6 is removed, By party is cut to paths and the verdict is shortened. The fork is about 3,900 words.
- **SF7:** applied. The schema sentence is labelled Inference. A schema file plus a fixture is weighed against the script's check, with `plugin/schemas` and the screen's hand mirror as the precedent (§4.2).
- **NtH1:** applied. Labelled Inference, citing `devscene-flow-host.md:42`.
- **NtH2:** applied. The branch-status claim now cites only `autonomous_pause_and_ledger.md:418`.
- **NtH3:** applied. The citation is now `:2880`.
