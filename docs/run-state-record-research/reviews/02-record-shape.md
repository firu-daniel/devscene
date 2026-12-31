# Review — 02-record-shape.md
verdict: FAIL
Checks run 2026-12-04: 41 repository citations checked against `d9a6d914`; 0 fetches (the fork cites no web source); 12 searches (`git grep` for code readers of `phases:` / `remote-skipped:` / `graph-hash:`, every `flow_progress` reader in `scripts/`, `cli/`, `plugin/hooks`, readers of the ledger commit subjects, test files planting `screened:` / `graph-hash`, the walk-state version line, `schemas/` and `plugin/schemas/`, the `verdict` verb's usage and record writes, the 181 sample ledgers' counts); 6 hard cases walked (fresh task-engine launch before and after #526, kill between work commit and push, user-review round 2 re-seed, remote job continued from the pushed branch, graph-change park and answer, two machines on one branch). The pre-change-ledger case is dropped under the brief's no-backward-compatibility framing (`_brief.md:21`).

## Must Fix

**MF1. The graph hash is round-scoped, and the per-engine branch-scoped `graphHashes` key breaks the user-review re-seed.**
- The fork's own §1 table gives the hash's lifetime as "dropped by a re-seed, because the template has no such line" (`autonomous_pause_and_ledger.md:210-216`). The gate exists so "a run's graphs and its ledger stay in step" (`host/graph_change.py:1-2`), and "A ledger without it has not been driven yet" (`autonomous_pause_and_ledger.md:216`). The hash belongs to the ledger generation it was recorded against, not to the branch.
- §4.2 keeps `graphHashes.user_review` across rounds and calls that an improvement over today's drop. Walk round 2: the re-seed writes a fresh ledger with no walk behind it, but the record still holds round 1's digest. If the graphs changed between rounds (an `init --upgrade` between rounds is the ordinary case), the first drive of round 2 takes step 4 of the gate, "Different, no answered change pair: one change park" (`graph_change.py:14`). That is a false park on every round after an upgrade. #526 → Decided warns about exactly this failure ("Otherwise every first drive parks on a false graph change").
- So D's own criterion ("branch-scoped state that only code writes", §3 D) holds for `screened` but not for the hash. Only "written only by code" argues for moving it.
- Change, choosing one:
  - Key the hash to the ledger it was taken against, e.g. `"graphHashes": {"user_review": {"round": 2, "digest": "sha256:…"}}`, and treat a round mismatch as "no line recorded". State who reads the round (the gate, from `hr_ledger_phases`' header form or `records/ledger.py`).
  - Or leave the hash in the ledger, under whatever heading #525 leaves, and move only `screened`.
  
  Rewrite §4.2's `graphHashes` bullet, the §3 row "Graph hash after #525", the Proposed-decision bullets and the verdict to match.

**MF2. "#525 empties the `## Run mode` heading" is wrong, and the case against A and the verdict rest on it.**
- §1 says the hash "sits under a `## Run mode` heading that #525 empties". §3 A's "Against" says "#525 forces the graph hash to move anyway". The verdict repeats "the graph hash sits under a heading #525 empties".
- #525 → Leads says the block "Possibly … keeps `phases:`, `remote-skipped:` and `- graph-hash:` and loses `skipped:`". The fork's own §4.5 says the block keeps `phases:` and `remote-skipped:`. Nothing empties it, and nothing forces the hash to move. Only a heading rename would touch `write_graph_hash` and `_run_mode_lines` (`graph_change.py:328-332`; `records/ledger.py:135-149`), and §4.5 leaves that rename to #525.
- Change: drop "empties" and "forces" everywhere. Restate A's cost as "a rename in #525 would edit two Python readers", and do not count it against A. Re-weigh A against D on the remaining grounds: the agent re-seed copy of `screened:` lines, the docs engine's lack of a record, and four writers on one file.

## Should Fix

**SF1. D amends #526's Decided list without saying so.**
- #526 → Decided says: "The ledger node writes the `- graph-hash:` line". It also says "The screen's nodes stay as merged, and `record_screened` finds its ledger".
- §4.3 retargets the hash to the record and deletes `record_screened`, which edits `task_setup.graph.json`.
- Change: say in §5 and in Proposed decision that these two #526 decisions are amended, and that the maintainer must accept that.

**SF2. Using `verdict` as the writer has costs the fork does not state.**
- (a) `verdict` takes `--engine task|user_review|docs` (`scripts/prompt-injection-screen.sh:27`). "writes `screened` on `SAFE`, on exit 0" would make the docs engine record its pairs by default. That silently decides Open question 2 and reverses `prompt_injection_screen.md:75`. Say that `verdict` writes nothing for `docs` until the maintainer decides otherwise.
- (b) Today "A launch whose screen parks writes nothing to the ledger" (`autonomous_pause_and_ledger.md:292`). With `verdict` writing per file, a `SAFE` file screened before an `UNSAFE` one is recorded before the park. That is probably harmless (the pair is valid), but it is a contract change and should be stated as one.
- (c) One JSON document rewritten whole by bash/`jq` (`screened`) and by Python (`graphHashes`) recreates the two-language writer problem that §1 holds against the ledger. Name it as a cost of the `verdict` route, next to the Unverified byte-identity point in §4.2. The alternative is a flow-host command that the agent paths call (Open question 1).

**SF3. Readers and fixed strings left out of "By party".** Each one changes with D:
- **Tests.** These plant or assert `screened:` / `graph-hash` lines or the ledger-kind path sets: `cli/test/{commit-on-branch-flip,ledger-phases,prompt-injection-plan,unit-commit-lib,commit-on-branch-unit}.test.mjs` and `devscene-flow-host/tests/{drive_scripts,test_engine_run,test_graph_change,test_ledger,test_run_driver_command,test_run_driver_control,test_run_driver_walk,test_screen_functions,test_screen_record,test_setup_run,test_planning_entry}.py` (`git grep -l -e "screened:" -e graph-hash`).
- **Fixed subjects.** The fixed-form subject list (`.claude/context/conventions.md:218-229` at HEAD, and the copy in `examples/notes-app/.claude/context/conventions.md:131`) needs `chore: Record run state for <branch>`. `autonomous_pause_and_ledger.md:291` states P0 record commits as `chore: Flow progress P0 for <branch>`, and that subject changes.
- **Docs and messages.** `docs/flow-graph-walker.md:235` places the hash in the ledger's `## Run mode` block. The commit-park body says "The `- graph-hash:` line is written in the worktree's ledger" (`host/graph_change.py:131`).
- **Remote readers.** `forge_recognised` (`scripts/remote-run.sh:4876-4882`) and `control_round_newer_than_ledger` (`:6566-6580`) key on the ledger path and its last change. After D, screened-pair commits no longer touch the ledger. Say that both still hold: the re-seed still touches the ledger.

**SF4. Wrong citation for the `UNSAFE` writer.** "Today `verdict` already writes the `UNSAFE` record, as park files (`prompt-injection-screen.sh:52-78`)": lines 52-78 describe `plan` reading the two records. The `verdict` write is at `:179-187` ("UNSAFE parks the findings for <path> through pis_park_write"). Cite that instead.

**SF5. The migration design is now unneeded scope.** The brief now settles that ledgers already on a branch get no backward compatibility: "no read fallbacks to old ledger lines, no one-time conversion at resume" (`_brief.md:21`). §5 "In-flight ledgers" spends design on two read fallbacks, retired on a date. These are the hash fallback through the ledger's `- graph-hash:` line and the screened fallback that greps the ledger. They also keep the gate's step 2 alive to serve them.
- Change: remove both fallbacks from §5, from the "By party" list and from the Proposed-decision "Migration" bullet.
- Drop Open question 5 (how long the fallbacks stay) and the owed check "a branch paused before the change parks once on a changed graph after it".
- At most, keep one optional sentence noting that in-flight branches are restarted rather than migrated.
- Decide the gate's step 2 ("No line recorded: record and commit", `graph_change.py:12`) on #526's own terms, not to serve old ledgers.

**SF6. Length: 4 450 words against the brief's 2 000–4 000.** Cuts that are not earned:
- §2.8's spelling counts. They support only "readers key on prefixes", one sentence.
- §6 repeats §3 B's last line.
- The "By party" bullet repeats §4.3–4.5.
- The verdict's first three sentences restate §1 and §3.

Target about 3 800.

**SF7. "No `schemas/` entry: that directory is for what a person writes" is an unlabelled inference that skips a counter-precedent.**
- `schemas/README.md:3-5` describes the config schema and points flow graphs to GraphScene. It does not state a "person-written only" rule.
- `plugin/schemas/*.return.json` are JSON Schemas for machine-produced documents, and `prompt-injection-screen.sh:173-177` mirrors one of them by hand.
- Label the sentence Inference, and weigh a schema file plus a negative fixture (`schemas/negative/`, `schemas/validate.mjs`) against the hand-written Python validator.

## Nice to Have

**NtH1.** §4.2 "Keys are lowerCamelCase, as every persisted key of `devscene.config.json` is". `.claude/context/conventions.md:85` binds the config's TypeScript readers. Applying it to a new record is the fork's own extension, so label it Inference, citing `.claude/context/devscene-flow-host.md:42` for the snake_case attribute side.

**NtH2.** `plugin/commands/branch-status.md:63-75` is the park-loop / paused guidance and does not show the registry read. Cite the step that reads the registry. §1.7's own sentence (`autonomous_pause_and_ledger.md:418`) already carries the claim.

**NtH3.** `hr_ledger_phases` opens at `scripts/lib/harness-run-lib.sh:2880`, not `:2884`.

Verified as stated:
- `autonomous_pause_and_ledger.md` at `:115-118`, `:138-142`, `:210-216`, `:233-243`, `:248-257`, `:259-265`, `:276-279`, `:285-287`, `:297-301`, `:325-329`, `:418-419` and `:431-438`.
- `harness-run-lib.sh` at `:143-144` and `:522-527`; `hr_ledger_phases`' header parse and round; `hr_run_ledger_state` at `:2963-2974`.
- `prompt-injection-screen.sh:215-217`, `:609-626` and the `--branch` / `--engine` arguments of `verdict`.
- `unit-commit-lib.sh` at `:187`, `:211`, `:562-564`, `:609-620` and `:625-640`.
- `commit-on-branch.sh` at `:203-212`, `:332-334`, `:656-659` and `:980-1002`.
- `remote-run.sh` at `:381-392`, `:5401-5420` and `:6541-6560`; `autonomous-watcher.sh:3898`.
- `cli/src/doctor/checks.ts:1677-1688`; `docs/cli.md:740`; `cli/src/generators/stateDir.ts:88-112`; `cli/templates/repo/gitattributes:4-6`; `flow_progress/README.md:3`.
- `docs/flow-graph-walker.md:170`: the walk-state version 3, "never migrated", sits late in the line.
- `devscene-flow-host/pyproject.toml:6-8`; `.claude/context/devscene-flow-host.md:28-30` and `:41-42`; `.claude/context/conventions.md:85` and `:89`.
- `records/graph_hash.py:3-4`; `records/ledger.py:135-149`, `:198-248` and `:226-237`.
- `host/graph_change.py:12` and `:320-343`; `host/screen_record.py:58-112`; `host/screen_functions.py:38-42`, `:192-213` and `:232-243`; `host/commit_points.py:204`; `host/engine_run.py` steps 3-5.
- `prompt_injection_screen.md:30` and `:72-75`; `user_review_fix_plan_writing_instructions_autonomous.md:124` and `:129`; `branch-resume.md:29`; `core_agreement.py:129-132` and `:232`.
- No code reader of `phases:` or `remote-skipped:`.
- The sample counts: 181 ledgers, 96 `screened:` lines, 2 with `graph-hash:`, and the duplicate-answer ledger at `chore_devscene_github_surface_progress.md:11-16`.
- Settled framing is respected: no database, prose stays Markdown, nothing depends on the run mode, GraphScene is untouched.
- Hard cases that hold under D: a fresh task-engine launch before and after #526; a kill between a work commit and its push; round 2 keeping round 1's `screened` pairs; a remote job continued from the pushed branch (an unpushed record commit costs a re-screen, as today); a graph-change `continue`; two machines (the same non-fast-forward exposure as the ledger, deferred to fork 03).
