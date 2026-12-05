# Run phases on graphs research — Driver shape

**Who reads this:** the maintainer settling #504 → `## Decide first` → **Driver shape**, and the planning sessions of the per-phase issues cut from #504. **It owns:** how the flow host sequences phase graphs from the ledger; how a phase hands over to the next; what survives a lost walk state and how it is rebuilt; how `devscene-planning-driver` becomes the planning phase; the driver's name; how the hand-offs to the watcher carry over. **It does not own:** the function node (fork 02), where commits go and how a failed commit or push recovers (fork 03), the run-mode format and observations (fork 04), run-time-sized loops and sets (fork 05).

## How this was researched

- **Date and route.** 2026-12-01, on branch `chore_run_phases_graph_research` at `11cb8c03`, in `../devscene-chore_run_phases_graph_research` (beside the main checkout). Issues #504 and #425 (with its open comment) were read with `gh issue view`. Everything else was read from this branch. Only `grep`, `sed` and `gh issue view` were run. The revision also read forks 03 and 05 and their reviews.
- **Sources.** `devscene-flow-host/src/devscene_flow_host/` (the `commands/planning_driver.py` command and the `host/` and `records/` modules it composes), `devscene-flow-host/tests/core_agreement.py`, `graphscene/src/graphscene/{model,engine}/`, `scripts/autonomous-watcher.sh`, `scripts/remote-run.sh`, `scripts/lib/harness-run-lib.sh`, `cli/templates/github/workflows/devscene-run.yml`, `plugin/instructions/autonomous_pause_and_ledger.md`, the autonomous forks and cores, `docs/flow-graph-walker.md`, `docs/watcher.md`.
- **No web search.** Fork 06 covers other engines, and this question turns on this repository's records.
- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented** (a cited file states it), **Inference** (this fork's conclusion), **Unverified**. Unlabelled prose under a citation is Documented.

## 1. What exists today

### 1.1 The launch and the driver's answer

With `execution.scriptDrivenPlanning` on, one launch subshell runs a setup session, then `devscene-planning-driver` (`devscene-flow-host/pyproject.toml:13`), then on its hand-off the engine session (`scripts/autonomous-watcher.sh:188-197`). The pilot is ready only for the `task` engine and only while the ledger is absent or its first phase is pending (`autonomous-watcher.sh:3853-3891`). The watcher "CONTAINS NO PLANNING, IMPLEMENTATION OR FIX ORCHESTRATION LOGIC" (`:23-24`). The driver's answer (`commands/planning_driver.py:8-16`, `:176-184`):

| Status | Stdout | Watcher action |
|---|---|---|
| `0` | `consumed:` then ` <i>` per pair | archive those pairs, drop them from the record's sets, launch the engine session (`autonomous-watcher.sh:3966-3999`) |
| `3` | `stopped: <kind>`, then `consumed: …` when a writer was given pairs | return 0 and classify from disk; `undelivered` is matched by the whole output, `[ "$pd_out" = "stopped: undelivered" ]` (`:3977-3983`) |
| `2` / other | nothing | the run fails (`:3987-3990`) |

`run_planning` checks the kill switch, STOP and the ledger, resets the dispatch counter, asks `decide_planning_entry`, then runs `start_run` / `continue_run` (`host/planning_run.py:172-192`, `:249-277`). `act_on_exit` turns the exit into a stop kind (`host/run_exits.py:263-283`).

### 1.2 The walk state, and what a lost walk loses

`WalkState` holds `flow`, `node`, `awaiting`, `pending`, `counters`, `round_numbers`, `open_round`, `prompts`, `reports` and `skipped`, "a position, never a history" (`graphscene/src/graphscene/model/walk_state.py:9`, `:55-65`). The host keeps it at `<stateDir>/.flow_walker_state/<quote(branch)>.json` (`host/store.py:26-29`; `.gitignore:51`), with its own records beside it: `round_refusals/`, `revision_findings/`, `printed_reads/` (`docs/flow-graph-walker.md` → `### Item 3a`). The walker refuses a saved walk of another flow (`engine/walker.py:112-113`).

A saved step is continued only when `_usable` accepts it. "A step is unusable when the ledger contradicts its first node", when its required index is absent, or when its findings file is missing; otherwise the entry is rebuilt from the ledger, the answered pairs and the drafts (`host/planning_entry.py:17-22`, `:108-134`, `:205-255`). The round position is rebuilt from round files (`host/resume.py:59-106`).

| Field | After a lost walk |
|---|---|
| `node`, `pending`, `awaiting` | rebuilt from ledger plus detail index (`autonomous_pause_and_ledger.md:349-372`, step 4), if the entry rule reads every artifact the phase commits (§3.4) |
| `round_numbers`, `open_round` | rebuilt from round files; the Run gates round from `### G.0` (`autonomous_pause_and_ledger.md:373-382`) |
| `prompts` | **partly**: the variant is re-chosen from answered pairs and findings files (`planning_entry.py:119-129`), but the modules record it as lost (`resume.py:16`; `re_entry.py:22-23`) |
| `reports` | rebuilt from ledger and files (`run_exits.py:309-320`) |
| `counters` | **lost**: a fresh loop budget (`resume.py:16`) |
| refusal counts | **lost**: at most two extra re-dispatches (`docs/flow-graph-walker.md` → `### A refused round file is an infrastructure failure`) |

**Inference.** The walk is a cache over committed records. A lost walk loses its loop counters, its refusal counts and, in part, its prompt variants.

### 1.3 Resets and job boundaries

- **The watchdog reset is the watcher's.** It runs `hr_run_reset_var` (`autonomous-watcher.sh:5204`). That is `read-tree --reset -u` to the tip (`harness-run-lib.sh:4609`). It moves no ref, it removes no untracked file, and it leaves `.flow_walker_state/` in place. Nothing tells the next drive that a reset happened (fork 05 review, MF1–MF2, checked here).
- **The watcher commits after every session.** `record_run_analytics` runs "after every session and before classify_run_exit" and commits under `run_analytics/<branch>/` (`autonomous-watcher.sh:4170-4173`, `:4230-4236`; called at `:3796`). It also commits the task prompt and the docs checklist before a launch (`:5674`, `:5719`). So `HEAD` moves between drives without any driver commit.
- **The remote bundle** carries every file named exactly `<enc>.json`, at any depth, under `flow_walker_state/` (`harness-run-lib.sh:6230-6233`, `:6247-6249`, `:6759`). When a bundled planning draft differs from the committed round, it withholds the walker state (`:6852-6864`). It does not carry modified tracked files (fork 03 → §1.5, `docs/remote-execution.md:215`). Chains are bounded by `DEVSCENE_MAX_CHAIN` (`remote-run.sh:1003-1004`).
- **Which clean stops commit today.** `plan-round-partial` is committed only for `Halt("pause")`, `Halt("undelivered")` and a `Stop` holding gates, in `act_on_exit` after the run loop has returned (`run_exits.py:13-14`, `:20-21`, `:393-395`, `:479-481`). The kill switch, STOP and `Halt("cap")` only narrate (`:11-12`).

### 1.4 What the ledger guarantees

The ledger is committed and pushed, "the authoritative durable resume state" (`autonomous_pause_and_ledger.md:39-42`). Its first `[ ]` entry is the resume point (`:351-356`). It never goes back: a cap halt must not advance "(which would make the ledger non-monotonic)" (`plan_orchestration_instructions_autonomous.md:194`). Its templates are fixed: task `P0`–`D`, user-review `R0`–`R5` plus `RG`, re-seeded per round (`autonomous_pause_and_ledger.md:58-112`). The docs engine's record is its checklist (`docs/watcher.md:17`). One legacy rule: a ledger with no `G.` / `RG.` line whose first `[ ]` is `D.` / `R5.` runs Phase G before Phase D (`autonomous_pause_and_ledger.md:373-379`).

## 2. Sequenced phase graphs or one graph with subgraphs

| Question | Sequenced phase graphs (decided) | One run graph with subgraphs |
|---|---|---|
| Phase order | a fixed list per engine, the template's order | edges that are always a straight line (§1.4) |
| Skipping a resolved phase | the sequencer skips `[x]` / `[-]` | a skip predicate per subgraph node, which the host still answers from the ledger |
| Resume after a lost walk | one entry rule per phase | the same rules, mapped to a nested position |
| Core agreement | one `CORE_FOR_FLOW` row per graph (`core_agreement.py:45-47`) | the same rows, plus the parent |
| GraphScene change for the sequencing | none | a top-level graph of phase subgraphs |

Fork 05 proposes subgraph instances in GraphScene anyway: round members, a single-instance `subgraph` node, and nested walk state in walk JSON v3 (`05-runtime-sized-sets.md:133`, `:153-157`, `:191`). So the walk-state stack is no longer a cost that only the subgraph shape pays. **Inference.** The list shape stands on §1.4, not on GraphScene cost. The ledger is an ordered, monotonic list. Nothing routes between phases, and a skip is a ledger fact. Each phase needs its own entry rule either way, because only the phase knows its detail index.

### 2.1 Subgraphs as a GraphScene capability

_Maintainer input:_ subgraphs also allow parallel members, which DevScene's phases do not need, but GraphScene must stay generic. **Inference** throughout.

- **Coexistence.** The sequencer is flow-host code over `start_run` / `continue_run`. It adds nothing to `WalkState` or the schema. Fork 05's subgraph instances (including in parallel sets) can land independently. A phase graph may contain subgraph nodes. The walk file stays one per (branch, top-level flow), and the walker's flow check compares the top-level flow.
- **What the sequencing does not do** is nest phases. A phase reached through the sequencer and the same steps reached as a subgraph are separate walks. For DevScene that costs nothing, because no phase is entered from inside another.
- **Declaration: in the same document (fork 05's form), not by flow id.** This fork wrote earlier that a subgraph could name its graph by flow id, so that `qa` could be both a table row and a subgraph. It no longer needs that. DevScene's reuse of `qa` and `run_gates` across engines is a table row listed twice (§3.2), not a subgraph reference. Same-document declaration keeps one vocabulary and one static check per file, and needs no cross-file checks. A by-flow-id form can be added later if an adopter needs cross-file reuse. **For the synthesis to settle.**

## 3. The proposed shape

### 3.1 One driver, one loop

`devscene-run-driver --engine task|user_review|docs` holds one **phase table** per engine and runs this loop:

1. Check the kill switch and STOP (`planning_run.py:172-180`).
2. Run the engine's **setup** rows on every launch. They cover the preflight, the screen (which "runs at every launch, resumes included", #504), the run-mode parse and the ledger creation or per-round re-seed. Each step checks before it acts.
3. Read the committed ledger. Take the first entry that is neither `[x]` nor `[-]`, applying §1.4's legacy G rule. None left: the run is finished.
4. Find the entry's row. Decide where to enter (§3.4). Walk the row's graph to its `RunExit`. The dispatch counter resets per row, with the row's own cap.
5. On an `End`, go to step 3. Otherwise act on the exit (§3.6) and end the drive.

**Nothing passes between phases in memory**, so a phase boundary and a resume take one code path (**Inference**).

### 3.2 The phase tables

The ids are Documented (`autonomous_pause_and_ledger.md:58-112`); the grouping is **Inference**, for each per-phase issue to refine. A row may list several graphs, run in order; each graph's entry rule reports "done" when its artifact is committed.

| Engine | Ledger ids | Graph(s) |
|---|---|---|
| task | (setup, every launch; flips `P0`) | `task_setup` |
| task | `P1` `P2` `P3` | `task_plan_writing` (today's) |
| task | `A` | `unit_loop_tasks` |
| task | `A1.5g` `A1.5f` / `A2g` `A2f` | `branch_review_parity` / `branch_review_architecture` |
| task | `Bg` `Bm` `C` / `C2g` `C2m` `C2f` | `code_review` / `skeptic_review` |
| task | `E` / `G` | `qa` / `run_gates` |
| task | `D` | `task_tail` (one graph; the entry rule reads its own committed artifacts, so the template is unchanged) |
| user_review | (setup; flips `R0`, re-seeds per round) | `user_review_setup` |
| user_review | `R1` `R2` / `R3` | `user_review_fix_plan` / `unit_loop_findings` |
| user_review | `R4` | `ui_augment` (QA.0 round suffix, `ui-tests-plan-writer` augment, Override L commit), then `qa` |
| user_review | `RG` / `R5` | `run_gates` / `user_review_tail` |
| docs | (setup) / checklist entries | `docs_setup` / `docs_catalog` |

`R4` is not the task engine's `E`. #504 → R4 adds QA.0's round suffix and the augment before the Phase E loop, hence the extra graph ahead of the shared one. The table lives in `devscene-flow-host` beside `CORE_FOR_FLOW`. Every id sits in exactly one row. `core_agreement.py` checks that against `### 1.3 Templates`. Check 5 reads only the task-engine block today (`core_agreement.py:134-138`), so the table check must also read the user-review block. The docs engine has no template.

### 3.3 The phase contract

Each row supplies what `planning_run.py` and `run_exits.py` hold for planning today:

- `flow`, the graph and its core;
- `resolved(ledger)`, which generalises `PlanningDone` (`planning_entry.py:113-114`);
- `entry(…) → Continue | Start(entry, resume)`, which generalises `decide_planning_entry` and keeps its `_usable` check;
- `owns_pair(pair)`, which generalises the origin filter (`planning_entry.py:75-76`, `:141-153`);
- the executor and hooks;
- the dispatch cap from its core: planning 40, implementation 800, fix plan 24, user-review fixes 450 (`task_plan_writing_instructions_core.md:65`; `plan_orchestration_instructions_core.md:109`; `user_review_fix_plan_writing_instructions_autonomous.md:202`; `user_review_fixes_instructions_core.md:89`);
- exit actions: park titles, partial-commit artifact, phase name.

The 800 cap is written "across the entire session (Phases A+A1.5+A2+B+C+C2+E+G+D)". A per-row reset changes its meaning; this is listed as a cost.

### 3.4 Where a drive enters: the usable-step rule, extended

Fork 05 needs "restore means restart" for open sets. Its review points out that the host never sees the watcher's reset, and that the `_usable` check already rejects a saved step the ledger contradicts. Fork 03 continues a saved walk at a commit node over the dirty tree, without restoring it (`03-commit-push-tick.md:152`). The rule below extends `_usable` so that all three hold where the evidence allows.

**Pin.** After every commit a driver lands, the host copies the saved walk and its host records for that flow to `<flow>/pin/…`, under the same `<enc>.json` names, and writes `<flow>/pin/commit/<enc>.json` holding the commit id. The copy happens in an after-hook on commit nodes, which runs after `Walker.next` has saved the state (`engine/run_loop.py:44-46`), and also in the shared exit actions after a partial commit (§1.3), because that commit is made after the loop returns. The `<enc>.json` names travel in the bundle with no edit (`harness-run-lib.sh:6230-6233`). Every clean stop commits, then pins. That includes the kill switch, STOP and `cap`, which only narrate today.

**Pin usable** when:

- the pin's commit is an ancestor of `HEAD`;
- `git diff --quiet <pin> HEAD -- <evidence paths>` holds, where the evidence paths are the ledger and every path the phase's entry rule reads (detail index, findings and round folders);
- `_usable` accepts its step;
- it holds no open set with a member past its first node. A pin taken after member A's commit can record member B at `commit` with B's work uncommitted (fork 05 review MF2), so such a pin goes to `Walker.start` (fork 05's rule).

This tolerates the watcher's own commits (run analytics, prompt, checklist) and a person's edits that tick nothing. It refuses a remote job's lost push (`HEAD` behind the pin) and a driver commit whose pin write was lost. That second refusal relies on a contract requirement: **every driver commit touches one of its phase's evidence paths**. Work-plus-tick commits do; partial commits carry the round or draft files.

**Live walk usable** (it may be ahead of the pin) only when all four hold:

- the pin is usable;
- the watcher has not reset the tree since: **the watcher's reset path deletes the branch's live walk files and keeps `pin/`**, so a reset is visible without the host seeing it;
- the live walk's pending node is a commit node whose work node was recorded after the pin;
- the tracked tree is dirty.

A new remote job has a clean tracked tree, because modified tracked files are not carried, so the last test fails there and the drive rewinds to the pin.

**Order of entry:** the live walk if usable (fork 03's case 2: commit without restoring). Else the pin, if usable, after restoring the tree. Else `Start` from the entry rule, after restoring the tree. "Restoring" includes removing untracked, non-ignored paths outside `<stateDir>/`, except in planning, whose untracked drafts `round_resume` reads. That is fork 03's mechanics (`03-commit-push-tick.md:155`). `read-tree --reset -u` alone leaves a killed implementer's new files for the next commit to sweep in.

**Rebuild completeness.** A rebuild lands correctly only if the entry rule reads the phase's partial-commit artifacts, as `round_resume` reads round files. A partial commit is work without a tick; an entry rule that ignores it re-runs the unit's first node over committed work. This is a requirement on every row (**Inference**).

What this costs (**Inference**): work after the last pin is redone unless the live-walk test passes; a set with in-flight members restarts through `Walker.start`; and there is one path-limited `git diff` per drive and phase. In exchange, a resume keeps counters, prompt variants and refusal counts whenever the evidence is unchanged.

**Store layout.** The store becomes `<stateDir>/.flow_walker_state/<flow>/<enc>.json`, with the host records and `pin/` under `<flow>/`. One file per branch would make each phase overwrite the last (`walker.py:112-113`). The record stores (`RevisionFindingsStore`, `RefusalStore`, `PrintedReadsStore`) are keyed by branch only, so two review phases would share them. `host/store.py`, the record stores and `commands/flow_walker.py` change together. An old-layout walk is not found and gets rebuilt, as at the #419 cutover (`docs/flow-graph-walker.md` → `### Item 3a` → **Changed 2026-11-25**). The bundle's draft-withhold rule (`harness-run-lib.sh:6852-6864`) is subsumed by the pin's evidence diff and can go once the pin ships.

### 3.5 The planning driver becomes the `task_plan_writing` row

| Today | Becomes |
|---|---|
| `commands/planning_driver.py`, `devscene-planning-driver`, `[plan-drive]` | `commands/run_driver.py`, `devscene-run-driver`, `[run-drive]`, `--engine`; `HR_FLOW_HOST_DRIVER` follows (`harness-run-lib.sh:7020`) |
| kill switch, STOP, ledger check, counter reset (`planning_run.py:172-187`) | the loop's steps 1–4; a missing ledger after setup is a fault |
| `decide_planning_entry`, `PlanningDone` | the row's `entry` (with §3.4's pin) and `resolved` |
| `PlanningExecutor`, `PlanningHooks`, `_RoundRecorder`, `_DrivenHooks` | the row's executor and hooks, plus the shared pin hook |
| `_handoff` on `End` (`run_exits.py:287-307`) | a phase-boundary log line; the Done-summary lines move to `task_tail` (#494) |
| halts and parks in `act_on_exit` | shared, parameterised by the row's exit actions, with the pin write after any partial commit |
| watcher `planning_driver_ready` / `planning_driver_run` | `run_driver_ready` / `run_driver_run`, for any engine; the ledger-phase test goes |

The name is `devscene-run-driver`, because it drives every phase and "run" is the watcher's word. It lands with the first non-planning row, together with the watcher header's `THE DRIVER'S ARGV` and `docs/flow-graph-walker.md` → `## 5. The two drivers`.

**Migration.** The driver walks the longest prefix of rows whose graphs exist. At the first open entry without a graph, it exits `0` with `next: <entry>`, and the watcher launches the engine session, which resumes from the ledger (`autonomous_pause_and_ledger.md:349-372`). Each #504 item extends the prefix in run order. When the last item lands, the driver prints `next: done`, and no engine session remains (**Inference**).

### 3.6 Hand-offs to the watcher

| Hand-off | Proposed |
|---|---|
| Status `0` | `consumed: …`, then `next: <entry>` or `next: done`. `done`: no engine session; `classify_run_exit` reads the finished ledger |
| Status `3` | the `stopped: <kind>` kind is read from the **first line only**, never by whole-output equality; add `budget` |
| `consumed:` | on a driver launch, archived on `0` **and** `3`, and dropped from the record's sets. The union archive (`autonomous-watcher.sh:4393-4410`) applies only after an engine session |
| `stopped: budget` | the watcher sets `pause_reason budget` before classifying; job mode otherwise records `overload` (`:4369-4376`) |
| Push refused mid-drive | `check_push_refusals` kills the driver "and its descendants" and the run is `failed` whatever the exit (`docs/watcher.md:17`). The commit is local and pinned; origin lags. A later drive in the same checkout finds the pin usable and opens with fork 03's `publish` node. Fork 03 proposes parking instead of failing, which is #504's lead |
| Park / pause files, `classify_run_exit` order | unchanged; titles become per row |

**Why the archive changes (Inference).** The union archive rests on "a re-entering engine consumes EVERY top-level answered pair" (`autonomous-watcher.sh:4268-4271`). A driver consumes only the pairs a row claims, once it reaches the consuming node. A stop, cap or kill switch before that would otherwise archive an answer unread. On a pause today nothing is archived (`:4393-4397`), so pairs the driver already delivered would be delivered again. That is why `3` archives too.

**The boundary time check.** `RunSignals.pause_requested()` takes no argument and is asked once per set (`model/run_control.py:62-67`; `engine/safety.py:36-41`). The generic change is `pause_requested(pending: Sequence[Dispatch])`. It is asked per set for fixed rounds, and per launch with one dispatch for fork 05's `each` rounds (`05-runtime-sized-sets.md:164`), so one signature serves both. The host weighs the time left against the pending nodes and halts `pause`; only the driver's stdout says `budget`. The watcher's 240-minute `PAUSE` stays the backstop (`devscene-run.yml:346-361`). `DEVSCENE_MAX_CHAIN` is unchanged: each job is one drive.

## Proposed decision

**Driver shape. _Settled:_**

- **A sequenced set of phase graphs**, because the ledger is an ordered, monotonic list (`autonomous_pause_and_ledger.md:351-356`; `plan_orchestration_instructions_autonomous.md:194`). The shape rests on that, not on GraphScene cost: fork 05 adds subgraph instances anyway (§2).
- **Subgraphs coexist (Inference, §2.1).** The host sequences top-level phase graphs. GraphScene may separately offer subgraph nodes, parallel members included, inside any graph. This fork prefers same-document declaration (fork 05's form), because DevScene's reuse is a table row, not a cross-file reference.
- **`devscene-run-driver --engine <engine>`**, with one phase table per engine in `devscene-flow-host` (§3.2). Each ledger id sits in one row, checked against both template blocks. A row may chain graphs (`R4` = `ui_augment` then `qa`). Phase D is one row. §1.4's legacy G rule is kept.
- **The loop re-reads the committed ledger before every phase** and carries nothing between phases in memory (§3.1).
- **Entry extends `_usable` (§3.4).** The order is live walk, then pin, then rebuild. The pin's test is ancestry plus an unchanged diff over the phase's evidence paths. The live walk's test adds "no watcher reset" (the reset deletes live walk files), a pending commit node and a dirty tracked tree. A pin holding an in-flight set member goes to `Walker.start`. Every clean stop commits, then pins. Every driver commit touches an evidence path. Every entry rule reads its phase's partial-commit artifacts.
- **The planning driver becomes the `task_plan_writing` row** (§3.5). Migration runs by prefix with `next: <entry>`.
- **Hand-offs (§3.6):** `consumed:` is archived on `0` and `3`; the stop kind comes from the first line; `stopped: budget` maps to `pause_reason budget`; a push refusal kills the drive and is resumed with `publish`.

**By party.** **devscene-flow-host:** the run driver, the tables and `Phase`, per-flow stores, pins, and `core_agreement.py`'s table check. **graphscene:** `pause_requested(pending)` only. **devscene:** in the watcher, driver readiness for any engine, `next:`, the consumed archive, first-line stop kinds, `budget`, and live-walk deletion on reset; `HR_FLOW_HOST_DRIVER`; the store path in `commands/flow_walker.py`; the bundle's withhold rule retired after the pin; the two docs.

## Dependencies on other items

- **Fork 03.** This fork assumes that work and tick share one commit, that commits are function nodes with an after-point at which the walk is saved, that the restore removes untracked paths outside `<stateDir>/` (except in planning), and that a `publish` node opens each phase. **Disagreement, stated plainly:** fork 03 continues a saved walk at a commit node whenever the walk is "usable". This fork narrows "usable" to the four live-walk conditions, because a watchdog reset or a new job leaves the walk at `commit` over a tree without the work.
- **Fork 05.** Restore means restart for open sets, applied through the pin test. Fork 05 must record a partly finished set inside the walk state, so that it is pinned with it. `pause_requested(pending)` serves its per-launch check. The subgraph declaration form is open (§2.1).
- **Fork 02.** Setup and tail steps are idempotent function nodes that check before acting.
- **Fork 04.** The setup row's run-mode step is fork 04's parser. Observations still flush at the end of every drive (`commands/planning_driver.py:259-268`).

## Open questions

- **Dispatch caps.** Should A–D share one counter, or should each row get its own cap?
- **Fresh loop budgets after a rebuild.** Only the review fix loops are exposed. QA and gate rounds derive from files.
- **Redone work.** How much is redone when the live-walk test fails? Only a real run shows it.
- **A pause during a gate round** (#425's comment): that belongs to the Run gates row.
- **Pins for adopters.** Should GraphScene offer a `StateStore.snapshot` for hosts without a ledger (#425 → *A store an adopter can use without writing one*)?
- **The configuration key name and the default flip:** #504's last section.

## Fork verdict

The decided shape holds. The ledger is an ordered, monotonic list, so sequenced phase graphs carry everything a parent graph would. That choice does not block subgraphs, including parallel ones, in GraphScene. The planning driver already has the parts a row needs, so generalising it is mostly a split along lines its own docstrings draw. The hard part is resuming. The live walk can run ahead of the tree, the watcher resets the tree without telling the host, and the watcher's own commits move `HEAD`. The rule here extends the existing `_usable` check: a pin tested by ancestry and an evidence-path diff, and a live walk trusted only under four conditions. Confidence is high on the shape, the migration and the hand-off fixes. It is medium on the resume rule's cost and on the cap semantics, which need the maintainer and a real run.

## Review response

- MF1: applied. The pin is tested by ancestry plus `git diff --quiet` over the phase's evidence paths, not by commit-id equality. The watcher's analytics, prompt and checklist commits are named (§1.3, §3.4). "One comparison" is gone.
- MF2: applied. A pin holding an in-flight set member goes to `Walker.start`, and a live walk is trusted only under four conditions (§3.4). Both are under Dependencies → fork 05.
- SF1: applied. §2 now rests on §1.4; fork 05's subgraph instances are cited; the same-document versus by-flow-id interlock is stated, with this fork's position (same document).
- SF2: applied. §1.3 says which stops commit. The pin is also written in the shared exit actions, and every clean stop commits, then pins.
- SF3: applied. `prompts` is marked partly lost, and refusal counts are listed (§1.2).
- SF4: applied. "Exact" is dropped; every entry rule must read its phase's partial-commit artifacts (§3.4).
- SF5: applied. `consumed:` is archived on `0` and `3`, and the stop kind is read from the first line (§3.6).
- SF6: applied. A push-refusal row is in §3.6, with fork 03's park direction noted.
- SF7: applied. The legacy G rule is kept in the loop's step 3 (§1.4, §3.1).
- SF8: applied. `R4` is `ui_augment` then `qa`; rows may chain graphs (§3.2).
- SF9: applied in part. The narrative, duplicate tables, the old "What changes, by party" and the restated decision are cut, from 5,896 to about 4,350 words by `wc -w`, this response, paths and table cells included. The remainder is the resume rule that MF1 and MF2 required.
- NtH1: applied (`pyproject.toml:13`).
- NtH2: applied. Pins sit under `<flow>/pin/…` with `<enc>.json` names, and the commit id is in `pin/commit/<enc>.json`.
- NtH3: applied. Restoring includes removing untracked files, per fork 03, with planning's drafts excepted.
- NtH4: applied. `pause_requested(pending)` serves both the per-set and the per-launch call (§3.6).
- NtH5: applied. The table check must read the user-review block as well; docs has no template (§3.2).
