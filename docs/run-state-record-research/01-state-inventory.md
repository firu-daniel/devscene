# Run state record research — What run state exists, and who touches it

**Who reads this:** the maintainer deciding how run state is held, and forks 02 and 03, which take this inventory as their list of what a record must carry. **It owns:** every piece of state the flow-progress ledger holds today, line form by line form, and the run state held beside it: writers, readers, where it lives, when it is written, whether it is a wire, and its class; what #525 and #526 change; what a split-out run state record would hold. **It does not own:** the record's format and file layout (fork 02); where it lives and who may write it concurrently (fork 03); how other tools do it (fork 04).

## How this was researched

Date: 2026-12-04, branch `chore_run_state_record_research` at `d9a6d914`.

Route: `plugin/instructions/autonomous_pause_and_ledger.md` whole; the autonomous forks' ledger overrides; `prompt_injection_screen.md`; `devscene-flow-host/src/devscene_flow_host/records/{ledger,graph_hash,clarifications}.py`, `host/{screen_record,screen_functions,graph_change,commit_points,planning_functions,engine_run,run_exits,predicates,store,observations,run_control,phases}.py` and `commands/run_driver.py`; the readers and writers in `scripts/lib/{harness-run-lib,unit-commit-lib}.sh`, `scripts/{commit-on-branch,prompt-injection-screen,autonomous-watcher,remote-run}.sh`; `cli/src/generators/{stateDir,repoRoot}.ts`, the `cli/templates/state-dir/` READMEs, `.gitignore`; `plugin/scripts/reserve-qa-user.sh`; `docs/flow-graph-walker.md`; issues #525 and #526 (`gh issue view`). Found by `grep -rln 'flow_progress\|_progress\.md\|graph-hash\|screened:\|remote-skipped'` over `scripts plugin devscene-flow-host/src cli/src`, then one grep per side file. In revision, the review's findings were each checked against the cited source.

`scripts/` and `cli/templates/scripts/` hold byte-identical copies of the six scripts cited (`cmp -s`), so citations name `scripts/`. Nothing was run. No web source was used.

Real ledgers quoted are this repository's own: `harness-runs/flow_progress/feat_setup_screen_progress.md` (task engine) and `harness-runs/flow_progress/chore_devscene_github_surface_progress.md` (user-review engine).

Statements are **Documented** (a cited file says it), **Inference** or **Unverified**; an unlabelled sentence with a citation is Documented. Issue text under *Leads* is labelled **Lead**: a starting point, not a decision.

A **wire** is a form some code reads back by exact text. A form only agents read is **prose-read**: renaming it is an instruction edit, not a parser edit.

Searches that found nothing:
- No shell or Python reader of the `phases:` or `remote-skipped:` line (only comments and the launch-prompt text at `scripts/autonomous-watcher.sh:3531`).
- No code reader of the `Source:` line.
- No ignore rule for `<stateDir>/qa_user_locks/` (`.gitignore`, `cli/templates/repo/gitignore*`, `cli/src/generators/repoRoot.ts`).
- `cli/templates/scripts/lib/flow-walker-gates.sh` and `planning-driver-lib.sh`, which `records/ledger.py:4-10` says it mirrors, no longer exist.

## 1. The ledger, line form by line form

### 1.1 The file

`<state_dir>/flow_progress/<branch>_progress.md`, "Committed & pushed — it is the authoritative durable resume state" (`autonomous_pause_and_ledger.md:39-42`). One per branch for the task engine, growing monotonically (`:232-234`); the user-review engine re-seeds the same file each round (`:246-257`). The docs engine keeps none: its checklist `docs_catalog/<branch>_docs.md` plays the part (`scripts/lib/harness-run-lib.sh:2953-2961`), and it has no SAFE record and no graph hash, so "it re-screens the checklist at every launch" (`plugin/instructions/prompt_injection_screen.md:75`; `scripts/prompt-injection-screen.sh:65`).

A real task ledger (`feat_setup_screen_progress.md:1-14`, abridged):

```
# Flow progress — feat_setup_screen   (engine: task)

## Run mode
Source: harness-runs/task_prompts/feat_setup_screen_task_prompt.md → `### Run mode`
- skipped: none
- phases: parity=false, qa=false, docs=false
- remote-skipped: none
- graph-hash: sha256:57c12023…a654d

## Planning
- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)
  - screened: harness-runs/task_prompts/feat_setup_screen_task_prompt.md sha256=0a9147c2…6652
- [x] P1. Task plan converged (business_parity + architecture + task-plan-reviewer all PASS)
- [-] P2. UI-test plan converged (ui-tests-plan-reviewer PASS) — or no_ui
```

Of its 31 lines, 18 are phase entries; the rest are headings, blanks and run state.

### 1.2 Every line form

| # | Form | Writer(s) | Code readers | Prose readers | Wire | Class |
|---|---|---|---|---|---|---|
| L1 | Header `# Flow progress — <branch>   (engine: task)` / `(engine: user_review, round <n>)` (`:61`, `:95`) | creating fork; fix-plan fork per round | `hr_ledger_phases` first line (`harness-run-lib.sh:2884-2901`); `hr_run_ledger_state` engine and round (`:2980-3005`) | fix-plan fork's create / re-seed / resume (`autonomous_pause_and_ledger.md:248-257`) | **wire** | run state |
| L2 | `## Run mode` (`:63`) | creating fork | `RUN_MODE_HEADING` (`records/ledger.py:43`); `write_graph_hash` refuses a ledger without it (`host/graph_change.py:320-333`) | run-mode gates | **wire** | structure |
| L3 | `Source: <path> → \`### Run mode\`` (`:64`) | creating fork | none | none acting on it | no | run state |
| L4 | `- skipped: <ids>` (`:65`) | creating fork | `read_run_mode` (`records/ledger.py:163-195`) via `host/predicates.py:63`; `read_run_mode_entries` (`:209-223`) via `host/run_exits.py:362` | run-mode gates (`plan_orchestration_instructions_core.md:168`, `:419`), D.2 | **wire** | run state |
| L5 | `- ignored: <directive> (<reason>)` (`:66`) | creating fork | `read_run_mode_entries`, split at the last ` (` (`records/ledger.py:216-222`) | Done summary | **wire** | run state |
| L6 | `- phases: parity=…, qa=…, docs=…` (`:67`) | creating fork; re-seed re-records | **none** | §1.8 completion check (`autonomous_pause_and_ledger.md:431-438`); D.2 (`plan_orchestration_instructions_core.md:690`) | prose-read | run state |
| L7 | `- remote-skipped: <ids>` (`:68`) | creating fork, from the launch prompt's remote-job clause (`autonomous-watcher.sh:3531`); re-seed re-records | **none** | §1.4 seeding; task Override K (`plan_orchestration_instructions_autonomous.md:184`, `:266`); user-review QA override (`user_review_fixes_instructions_autonomous.md:236-240`) | prose-read | run state |
| L8 | `- graph-hash: sha256:<64 hex>` (`autonomous_pause_and_ledger.md:210-218`) | `write_graph_hash` only (`host/graph_change.py:320-343`) | `read_recorded_graph_hash`, last line wins, malformed is a `RecordError` (`records/ledger.py:226-237`), via `check_graphs` (`host/graph_change.py:173`) | none (`:216`) | **wire** | run state |
| L9 | `## Planning`, `## Implementation`, `## Fix planning`, `## Fixing` | creating fork | `SCREEN_ENTRIES` keys on `## Planning` / `## Fix planning` (`host/screen_record.py:38-51`); `control_ledger_next_var` reports whichever `## ` sits above the first `[ ]`, keying on no text (`remote-run.sh:6551-6555`) | §1.7 | **wire** (two headings) | structure |
| L10 | `- [ ] <id>. <text>` / `[x]` / `[-]` (`autonomous_pause_and_ledger.md:126-142`) | see §1.3 | §1.4 | §1.7, §1.8, `/devscene:branch-resume` (`plugin/commands/branch-resume.md:29`) | **wire** | **phase progress** |
| L11 | `[-]`, its provenance in L4/L6/L7 (`:134-142`, `:166-169`) | creating fork only, at create / re-seed; never flipped (`:309-314`) | as L10; `--flip` refuses a `[-]` line (`commit-on-branch.sh:304-307`) | D.2 reads which block line seeded it | **wire** | phase progress; its reason is run state |
| L12 | `  - screened: <path> sha256=<64 hex>` under `P0` / `R0` (`:115-118`) | creating fork; re-seed carries every line over (`:285-287`); `append_screened_line` (`host/screen_record.py:58-98`) | `prompt-injection-screen.sh plan`, `grep -F -x` (`:609-626`) | — | **wire** (`:117-118`) | **run state** |

### 1.3 Who writes the file

| Writer | What it writes | Commit |
|---|---|---|
| Agent forks: planner (task create), fix-plan (user-review create / re-seed), orchestrator and fixes forks (flips) | the whole template, the top block, `[-]` seeds, the first `screened:` lines (`task_plan_writing_instructions_autonomous.md:160-162`; `user_review_fix_plan_writing_instructions_autonomous.md:124-129`); flip-alone edits (`autonomous_pause_and_ledger.md:323-331`) | `--artifact ledger`, or `ledger-flip --entry <id>`, `--push` |
| `ucl_ledger_tick` (bash) | one `- [ ] ` → `- [x] ` (`unit-commit-lib.sh:211-232`) | rides on any unit or artifact commit via `--flip` (`commit-on-branch.sh:300-313`) |
| `flip_ledger_entry` (Python) | `P1`–`P3` only (`host/commit_points.py:204-227`) | `ledger-flip --entry <e>` (`host/planning_functions.py:16-17`) |
| `append_screened_line` (Python) | one `screened:` line; inserts `- [x] P0.` / `R0.` if absent (`host/screen_record.py:85-97`) | `ledger-flip --entry P0`, **no push** (`host/screen_functions.py:21-23`) |
| `write_graph_hash` (Python) | the `graph-hash:` line (`host/graph_change.py:320-343`) | `--artifact graph-hash`, `push=False` (`:300-317`, `:39`) |

The wrapper's `ledger`, `ledger-flip` and `graph-hash` kinds stage only this file and are the only kinds that refuse `--flip` (`unit-commit-lib.sh:609-620`; `commit-on-branch.sh:656-659`).

Until #526 lands the setup session still runs its own screen, so "a launch screens up to three times" (#526 → *Done by `feat_setup_screen`*): the agent writer of `screened:` lines exists beside `append_screened_line`.

**Inference.** Only the four *appending* writers split cleanly: `ucl_ledger_tick` and `flip_ledger_entry` write marks, `append_screened_line` and `write_graph_hash` write run state. The **creator** and the **re-seeder** write both kinds in one act and one `--artifact ledger` commit. After #526 the creator is the setup graph's ledger node, which writes the template, the `[-]` seeds, `P0` and the top block in one write (#526 opening list and *Decided*); the fix-plan fork stays the re-seeder. A split makes each of them write two files that must land in one commit.

### 1.4 Who reads the file

| Reader | Reads | From | Used for |
|---|---|---|---|
| `hr_ledger_phases` (bash) | L1; every L10 id and mark | run copy | four phase states (`harness-run-lib.sh:2880-2942`) |
| — watcher `planning_driver_ready` | phase 1 pending? | run copy | whether the script driver runs (`autonomous-watcher.sh:3893-3907`) |
| — `hr_run_ledger_state` → `classify_run_exit` | four `done`, engine, round | run copy | `completed` vs `paused`/`unfinished` (`harness-run-lib.sh:2963-3010`; `autonomous-watcher.sh:4585`) |
| — `job_progress_pass`, `remote-run.sh report progress` | four phases | job checkout | GitHub progress comment, byte-identical when unchanged (`autonomous-watcher.sh:6662-6668`; `remote-run.sh:5401`, `:5433`) |
| `control_ledger_next_var` | first `- [ ] ` and the `## ` above | **origin's tip** (`git show`) | `status` mention reply (`remote-run.sh:6537-6559`) |
| `control_round_newer_than_ledger` | the ledger's last commit | origin's tip, `git log -- <ledger>` | has a new review round started (`remote-run.sh:6566-6576`) |
| `forge_recognised` | existence | origin's tip | is this a harness branch (`remote-run.sh:4875-4882`) |
| `prompt-injection-screen.sh plan` | L12 | run copy | which inputs are already SAFE |
| `ucl_ledger_entry` | first line naming the id | run copy | `--flip` refusals (`unit-commit-lib.sh:182-206`) |
| `records/ledger.py` | L4, L5, L8, L10 | run copy | `run_engine` picks the first open entry (`host/engine_run.py:220-224`); `run_exits` (`:336`, `:362`); `check_graphs` |
| Agent forks | whole file | run copy | §1.7, §1.8, D.2 |
| Tests | — | — | 41 files under `cli/test` and `devscene-flow-host/tests` |

**Inference.** The bash readers want marks and the header only. Every reader of the run-state lines is Python, the screen script, or agent prose.

### 1.5 Disagreements

- **First vs last line wins.** `ucl_ledger_entry`, `control_ledger_next_var` and `_ledger_skipped` stop at the first match (`unit-commit-lib.sh:182-206`; `remote-run.sh:6549-6555`; `records/ledger.py:187-195`); `read_planning_marks`, `read_ledger_entries` and `read_recorded_graph_hash` take the last (`:10-11`, `:229-231`, `:240-248`). **Inference:** harmless while ids are unique; four parse rules over one file.
- **Entry patterns differ:** `records/ledger.py:62` matches `[ |x|-]`, `tests/core_agreement.py:132` `[ ]` only, `hr_ledger_phases` takes the id up to the first space (`harness-run-lib.sh:2905-2908`).
- **Stale cross-references** in `records/ledger.py:4-12` to the deleted bash libraries.
- **Not every ledger commit is pushed by itself** (§1.3): the `screened:` and `graph-hash:` commits wait for a later push, so readers of origin's tip lag.

## 2. Run state beside the ledger

| Item | Path | Writer(s) | Reader(s) | Lives | Wire | Class |
|---|---|---|---|---|---|---|
| Walker state and host records | `<stateDir>/.flow_walker_state/<flow>/<branch>.json`, `round_refusals/`, `revision_findings/`, `printed_reads/` (`host/store.py:1-7`; `docs/flow-graph-walker.md:68`, `:331`) | flow host via GraphScene `FileStateStore` | flow host; graph-change `continue` discards it (`host/graph_change.py:16-20`) | gitignored; carried in the remote bundle (`harness-run-lib.sh:6303-6307`) | JSON | machine-local; "where it and this ledger disagree, this ledger wins" (`autonomous_pause_and_ledger.md:390-391`) |
| Pins | — | not built (`docs/flow-graph-walker.md:274`, `:331`) | — | — | — | — |
| Dispatch counter | `<stateDir>/.dispatch_counter` | agents (`task_plan_writing_instructions_core.md:64`, `:121`); `FileDispatchCounter` (`host/run_control.py:50`) | same | gitignored; not in the bundle (`harness-run-lib.sh:6301-6318`) | one number | machine-local; `MAX_TOTAL_DISPATCHES` to be dropped (`docs/run-phases-graph-research/README.md:240`) |
| STOP, AUTONOMOUS_STOP, PAUSE, RESUME, PAUSE_ACK | flat under `<stateDir>/` (`autonomous_pause_and_ledger.md:496-506`; `autonomous-watcher.sh:560`) | operator, watcher, fork (PAUSE_ACK) | safety contract, `run_engine` (`host/engine_run.py:5-6`), watcher (`:603-611`) | gitignored | presence | machine-local |
| PAUSE_PROGRESS.md | `<stateDir>/` | fork appends (`:548-552`) | re-entered fork, as a hint (`:399-401`) | gitignored; bundled, moved aside on mismatch (`:588`) | no | machine-local |
| Park questions and answers | `clarifications/<branch>/question_<n>.md`, `answer_<n>.md`, `answered/` | parking agent; screen script (park, re-ask); `/devscene:branch-answer` or remote answer; watcher archives | watcher; `records/clarifications.py`; `graph_change`; forks' Override 2(a); screen script | contents gitignored; bundled | `question_<n>.md` naming, `Raised by: ` (`records/clarifications.py:34`), `Screened file:`/`sha256:` pairs (`prompt-injection-screen.sh:71-75`) | machine-local, carrying run state (parks, the UNSAFE record) |
| Park-answer consumption | the pair's location, top level vs `answered/` (`archive_answered_pair`, `autonomous-watcher.sh:4234-4238`); the driver's `consumed:` stdout (`commands/run_driver.py:8-13`), parsed at `autonomous-watcher.sh:4032-4065`; bundle `resume_max_question_index` (`harness-run-lib.sh:6374`); `Park answer consumed:` in a test fix plan index (`plan_orchestration_instructions_core.md:545`, `:638`) | watcher, driver, orchestrator | watcher, G.0, graph-change park | machine-local except the index line (committed) | **wire** (`consumed:`, `^Park answer consumed:`) | machine-local carrying run state; one committed piece inside a prose artifact |
| Clarification digest, dispatch additions, improvement observations | `clarification_digests/`, `dispatch_additions/`, `improvement_observations/<branch>.md` | Phase D; `Observations.flush` (`host/observations.py:1-15`) | operator | committed (`unit-commit-lib.sh:629-639`) | no | prose artifact |
| Run analytics | `run_analytics/<branch>/run-analytics.json` + `.md` | `run-analytics.sh`, committed by the watcher after every session (`autonomous-watcher.sh:60-62`) | operator, `/devscene:branch-status` | committed, 203 tracked files | JSON `schema: 4` | measurement; JSON "the source of truth", `.md` "regenerated" (`cli/templates/state-dir/run_analytics/README.md`) |
| Run registry | `<main>/<stateDir>/autonomous_logs/registry.json` (`cli/src/generators/stateDir.ts:62-67`) | watcher; `remote-run.sh sync`/`stop` | watcher, `remote-run.sh`, `cli/src/core/runRegistry.ts`, `/devscene:branch-status` | main checkout only | JSON (`autonomous-watcher.sh:1860-2075`) | machine-local |
| Remote status / bundle | `autonomous_logs/remote_status.json`; Actions artifact `harness-state` (`harness-run-lib.sh:6290-6324`, `:6359-6399`) | job-mode watcher | `remote-run.sh`, next job | never committed (`:6324`) | JSON schema `1` | machine-local, cross-job |
| QA user locks | `<main>/<stateDir>/qa_user_locks/` (`reserve-qa-user.sh:75-85`, `:247-279`) | qa-tester's scripts | same | main checkout; **no ignore rule** | presence + TTL | machine-local, cross-run |
| Docs checklist | `docs_catalog/<branch>_docs.md` | docs fork; committed by the watcher before launch (`autonomous-watcher.sh:4382-4384`) | `hr_run_ledger_state` docs arm (`harness-run-lib.sh:3010-3040`) | committed | **wire** | phase + item progress |
| Active review round | `user_reviews/<branch>_review[_<n>].md` names | operator, `remote-run.sh review` | `hr_run_ledger_state` (`harness-run-lib.sh:2991-3005`); fix-plan Setup | committed | **wire** (name) | run state by file naming; L1 copies it |
| Phase G round | count of a gate key's test fix plan indices (`plan_orchestration_instructions_core.md:528`, `:694`) | derived | G.0 | — | — | derived, not stored |

## 3. Observations that matter for the split

1. **The screening record is already split across two stores.** SAFE pairs are in the committed ledger; UNSAFE pairs only in machine-local question files (`prompt-injection-screen.sh:64-75`). The SAFE record names gitignored files: `chore_devscene_github_surface_progress.md:12-16` records `…/answer_1.md` and `…/answered/answer_1.md` with one hash, because the script matches either spelling (`prompt-injection-screen.sh:610-621`). **Inference:** on a fresh clone or after an expired bundle those lines are inert, not wrong.
2. **Fields have different lifetimes.** A user-review re-seed overwrites every mark, re-derives `phases:` and `remote-skipped:` for the new round (`autonomous_pause_and_ledger.md:259-264`), and carries every `screened:` line (`:285-287`). The template does not carry `graph-hash:` (`:215`). **Inference:** a re-seeded ledger loses its hash, so the next drive takes "No line recorded: record and commit" (`host/graph_change.py:12`). **Unverified:** the user-review engine has no driver rows yet (`host/phases.py:38`).
3. **`phases:` and `remote-skipped:` have no code reader.** **Inference:** they become wires when Phases A–D move to graphs.
4. **A JSON-plus-rendered-Markdown record already ships** in `run_analytics/`: committed, versioned, extended in place, its `.md` rebuilt on every write, committed by the watcher apart from any phase's work.
5. **The remote bundle is a second, uncommitted carrier** of walker state, parks, PAUSE_PROGRESS.md, drafts and counters (`park_loop_cycles`, `resume_max_question_index`, `auto_resumes`, `stall_restarts`; `harness-run-lib.sh:6374`). When it expires, "this job continues from the committed ledger" (`remote-run.sh:3055`). **Inference:** anything a run must not lose across an expired bundle has to be committed **and pushed**. The screen and graph-hash commits are not pushed by themselves (§1.3), so a job cut between `commit_screened` and the next push hands the next job a branch without them. That job re-screens (one paid dispatch per file) and its gate finds no recorded hash while the bundle restores the walk, so a graph change in that window is accepted without a park.
6. **`qa_user_locks/` has no ignore rule.** **Inference:** a hand `git add <stateDir>` in the main checkout would stage live locks. Out of scope; noted.

## 4. What #525 and #526 change

**#525 `chore_remove_run_mode`:**
- *Decided:* the run mode is removed; skips come only from `phases.*` and `remote-skipped:`; no `phases.architecture` switch. So L3–L5 and the run-mode provenance of `[-]` go (**Inference** from the *Decided* list and the footprint). `A2g` / `A2f` lose their only `[-]` provenance (`autonomous_pause_and_ledger.md:159-160`).
- **Lead:** the block "Possibly … keeps `phases:`, `remote-skipped:` and `- graph-hash:`", and the heading "may want a new name". L2 is a wire, so a rename changes `records/ledger.py:43`, `graph_change.py` and the tests.
- **Lead:** the footprint lists `read_run_mode` and `RunModeUnresolved` as run-mode mentions; their removal is **Inference**.
- **Lead:** a ledger written before and resumed after may carry `skipped: <ids>` and keep its `[-]`.

**#526 `feat_setup_ledger`:**
- *Decided:* creation moves into a `task_setup` node, ahead of the screen ("Ledger first"); the node writes `- graph-hash:`, replacing the gate's first-drive write.
- *Decided reason:* "screen first" was set aside because "it would need a record `plan` can read before the ledger exists". A separate record removes that reason (§Open questions).
- **Lead:** `P0` seeded `[ ]` and flipped once the screen passes; the node takes the engine as a parameter; the user-review re-seed stays with its fork.

**Inference — after both,** the task ledger's non-tick content is the header, `phases:`, `remote-skipped:`, `graph-hash:` and the `screened:` lines, all written by Python except the user-review re-seed.

## 5. What a "run state record" would hold if split out

| Field | Today | Lifetime | User-review re-seed |
|---|---|---|---|
| `branch`, `engine` | L1 | per branch | kept |
| `round` (user review) | L1, copied from the review file name | per round | rewritten |
| `phases` snapshot | L6 | per round (re-derived at each create / re-seed) | rewritten |
| `remote_skipped` ids | L7 | per round | rewritten |
| `graph_hash` | L8 | per drive; replaced on a `continue` answer | dropped today (§3 item 2); a record should say keep or rewrite |
| `screened` SAFE pairs `{path, sha256}` | L12 | per branch, accumulating | kept, appended |
| `skip_reasons` `{entry: phases \| remote}` (optional) | derived from L6/L7 via `autonomous_pause_and_ledger.md:158-164` | per round | rewritten |
| UNSAFE pairs (open) | machine-local question files | per branch | — |

**Inference:** a re-seed against a separate record is a partial rewrite: per-round fields replaced, per-branch fields kept. The ledger still needs `engine` and `round` in its header for `hr_ledger_phases`, so either both files carry them or the ledger's header is a copy.

**Docs engine.** It has no ledger and no record, and re-screens its checklist every launch (§1.1). **Inference:** a record keyed by branch, not by ledger, would let it keep SAFE pairs, but the checklist's own boxes change its bytes on every flip (`prompt_injection_screen.md:75`), so a hash of the checklist goes stale at each tick. A record does not stop that re-screen unless the screened bytes exclude the boxes. This fork recommends no record for the docs engine now.

Not in the record: phase marks; walker state, counters, markers, registry, locks; prose artifacts; run analytics. Park and consumption state stay machine-local (§2), a question for forks 02 and 03.

## Proposed decision

- **The appending writers already split; the creator and re-seeder do not.** `ucl_ledger_tick` and `flip_ledger_entry` write marks; `append_screened_line` and `write_graph_hash` write run state (§1.3). The ledger keeps L1, L9 and L10/L11; the record takes §5's fields. The creator (the ledger node after #526) and the user-review re-seeder write both files in one `--artifact ledger` commit, whose path set grows to two files (`unit-commit-lib.sh:609-611`).
- **No transition rule.** Per the maintainer's 2026-12-04 framing (no backward compatibility for ledgers already on a branch; the graph work is unreleased), a ledger written before the split is not read after it.
- **Push the record's commits, or state the cost.** §3 item 5's re-screen and missed park across jobs follow from unpushed screen and graph-hash commits. A split is the moment to decide whether `commit_screened` and the hash commit push.
- **Land the split after #525 and with or after #526.** #525 deletes half the block; #526 moves creation into the Python node that writes the block. Landing with #526 reopens its "Ledger first" reason (§4).
- **Owner:** `devscene-flow-host/src/devscene_flow_host/records/` for the reader; the setup graph's ledger node, `host/screen_record.py` and `host/graph_change.py` as writers.
- **What changes per party.**
  - *Plugin:* `autonomous_pause_and_ledger.md` §1.3, §1.4 (re-seed rewrites per-round fields and keeps per-branch ones), §1.8, D.2; `prompt_injection_screen.md`; `task_plan_writing_instructions_autonomous.md:160-162` (until #526); `user_review_fix_plan_writing_instructions_autonomous.md:124-129` (re-seed); `user_review_fixes_instructions_autonomous.md:236-240` and `plan_orchestration_instructions_autonomous.md:184`, `:266` (read `remote-skipped` from the record).
  - *CLI and templates:* `prompt-injection-screen.sh` (SAFE source); `unit-commit-lib.sh` (the `ledger` and `graph-hash` path sets); the `flow_progress/` README or a new one, `stateDir.ts` if a new directory; re-check `control_round_newer_than_ledger` (`remote-run.sh:6566-6576`), whose "ledger's last change" stops including screen and hash commits (**Inference:** harmless, since a re-seed still touches the ledger; unchecked); mirrors under `scripts/`.
  - *`devscene-flow-host`:* a new `records/` reader; `records/ledger.py` loses L4/L5 (with #525) and L8.
  - *`graphscene`:* nothing; it never reads the ledger.
- **Keep the record out of `hr_ledger_phases` and `classify_run_exit`.** They need none of it (§1.4).

## Dependencies on other forks

- **Fork 02:** one file vs two and the format. This fork assumes "run state" means §5's fields; with one file, §5 is the schema of its non-tick section. Fork 02 also owns whether the record commits with the tick.
- **Fork 03:** concurrent writers. Two cases are handed off unwalked: a local user-review round whose re-seed rewrites the record while a remote job's screen appends to it; and `remote-run.sh review` placing a review file that changes the active round. Also whether any machine-local item in §2 (park state, the UNSAFE record, bundle counters) belongs in a committed record. This fork assumes none does.

## Open questions

- Does the UNSAFE record join the committed SAFE record (§3 item 1)?
- Does the user-review re-seed keep or rewrite the graph hash (§5)?
- After #525, is the `phases` snapshot still needed, given config is then the only skip source and §1.8 compares the two?
- Are `[-]` reasons stored per entry or derived (§5)?
- Do the screen and graph-hash commits push (§3 item 5)?
- If the record lands with #526, does "Ledger first" still hold, or does a record readable before the ledger make "screen first" viable again?
- How many ledger-touching commits does an unsquashed run make? Needs a real run branch.
- Out of scope: an ignore rule for `qa_user_locks/`.

## Fork verdict

The ledger holds phase marks, which every bash reader, the watcher and the GitHub comment need, and a handful of run-state lines, which only Python, the screen script and agent prose read. The four appending writers already split along that line; the creator and the user-review re-seeder do not, and a split makes them write two files in one commit, with per-round fields rewritten and per-branch fields kept. After #525 and #526 the record is small: identity, round, a config snapshot, remote exclusions, a graph hash and the screening list. The record's commits should push, or an expired bundle hands the next job a branch without them, so it re-screens and can miss a graph-change park. The screening record is already split between a committed SAFE list naming gitignored files and a machine-local UNSAFE list. The inventory is high confidence (every row cited and re-checked); the re-seed and commit-count claims stay Unverified.

## Review response

- **MF1:** applied. *Proposed decision* adds a transition read rule (fallback to legacy ledger lines, migrate on first write, keep the L8 reader and the screen grep until then), citing `graph_change.py:12`, `:18-20` and #526's owed check; fork 02 owns the end state.
- **MF1, after the maintainer's 2026-12-04 framing:** the transition rule is withdrawn as a requirement; no backward compatibility is owed to ledgers already on a branch, so the proposal keeps one line saying so.
- **MF2:** applied. §1.3's Inference, the first *Proposed decision* bullet and the verdict now say only the appending writers split, and the creator and re-seeder write two files in one `--artifact ledger` commit.
- **SF1:** applied. The three plugin files are in L7's readers, §1.3's writer row and *Plugin*.
- **SF2:** applied. §5 is now a table with lifetime and re-seed columns, and §1.4 of the plugin doc's change is stated as a partial rewrite.
- **SF3:** applied. §1.1 and §5 cover the docs engine: no record recommended, because the checklist's boxes change its hash at every flip.
- **SF4:** applied. §3 item 5 walks the cut job; *Proposed decision* and *Open questions* carry the push question and its cost.
- **SF5:** applied. §4 labels #525's items as *Decided*, **Lead** or **Inference**.
- **SF6:** applied. Both two-machine cases go to fork 03 under *Dependencies*; `control_round_newer_than_ledger` is under *CLI and templates* as a reader to re-check.
- **SF7:** applied. §2 has a park-answer consumption row, and §3 item 5 lists `resume_max_question_index`.
- **SF8:** applied. Restated cells and paragraphs were cut; the body is near 3 900 words without this section.
- **NtH1:** applied. `clarifications.py:34`, `phases.py:38`, and L9 now says `control_ledger_next_var` keys on no heading text.
- **NtH2:** applied. §4 and *Open questions*.
- **NtH3:** applied. §1.3 notes the setup session's own screen until #526.
