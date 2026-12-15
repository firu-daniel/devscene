# Review — README.md
verdict: FAIL
Checks run 2026-12-15: 36 `NN → §x` fork citations checked against the revised forks; 12 repository literals re-read in source (`host/run_control.py:48`, `flow-walker.sh:224`, `devscene-run.yml:1035-1037`, `model/walk_state.py:9`, `paid-team-layer-research.md:32`, `host/run_summary.py:34-40`, `host/observations.py:59-78`, `:115-116`, `unit-commit-lib.sh:649-656`, `.gitignore:40-46`, `:88-91`, `harness-run-lib.sh:4617-4637`, `autonomous-watcher.sh:5460-5476`, `restore-run-copy.sh:1-40`); method table: 5 rows × (MF/SF/NtH counts, check counts, final state) against `reviews/*.md` and each `## Review response`, plus the word counts (`wc -w`); 7 §7 conflicts walked from both sides, plus a search across the forks for unnamed conflicts (4 found); #621 → *Done when* walked item by item; 16 branches' *Waits on* checked; 10 hard cases walked through §5 and §6; 0 fetches.

## Must Fix

**MF1. §4 and §8 branch 1 cite fork 04's state from before its revision: the helpers.** §4 says `write` reaches "three standard-library helpers (`one_line`, `replace_file`, the machine-path functions), which move down into `records` first", cited to `04 → §2.2` and review 04 MF1. Revised fork 04 says "two standard-library helpers" move (`04 → ## Fork verdict`), and `one_line` "is copied rather than imported" (`04 → §3.2`). Its Review response says "'three helpers' is gone" (`04 → ## Review response` MF1). `one_line` sits in `host/observations.py:115-116`, a module that imports `commit_points` (`:67`), and the synthesis took fork 01's pre-04 wording (`01 → ## Proposed answer` item 4). **Change:** in §4 and in branch 1, say "`replace_file` (`atomic_file`) and the machine-path functions move into `records`; `one_line` is copied". Or name the disagreement between 01 and 04 and resolve it in §7.

**MF2. C4's resolution cannot work as written.** C4 says the flow host "commits [the event file] with the run reports record at the same points". The forks say otherwise:
- Fork 04 puts the file "under the run's log directory" (`04 → §4.1`). That directory is ignored (`.gitignore:44-45`, `harness-runs/autonomous_logs/*`), and fork 05 keeps it off the branch because it carries machine paths (`05 → §3.6`).
- The `run-reports` artifact kind stages exactly one path, `run_summaries/${branch}_reports.json` (`unit-commit-lib.sh:649-651`). "With" therefore needs a wrapper change: a new kind, or a widened one. The `--artifact` table in branch 12 needs it too.
- On a refusal, `commit_run_reports` puts the record back to its `HEAD` bytes (`05 → §1.3`). C4 does not say whether the event file is put back too, which would lose a drive's events, or left dirty.
- The wrapper keeps the reports record out of every unit commit while a drive runs (`05 → §1.3`, `commit-on-branch.sh:336-342`). The event file needs the same exclusion.

**Change:** in C4 and branch 12, name the file's tracked home under `<stateDir>` outside `autonomous_logs/`, its machine-path scrub, the artifact kind (new or widened), its refusal behaviour and its unit-commit exclusion. Add these to §5's event-file row.

**MF3. A conflict between fork 01 and fork 05 is missed, and the case of a session killed mid-node breaks because of it.**
- Fork 01 says a stall restart "resets tracked files to the last commit (`harness-run-lib.sh:4636`), so a modified record is lost" (`01 → §1.1`, reports-record row).
- Fork 05 says, for the same case, the record is "dirty; survives the restore; committed by the next drive end" (`05 → §1.6`, stall-watchdog row). It cites `restore-run-copy.sh`.
- Source settles it for fork 01. The stall watchdog calls `hr_run_reset_var` (`autonomous-watcher.sh:5472`), which runs `read-tree --reset -u` to the tip (`harness-run-lib.sh:4636`), "the watchdog's reset of the copy" (`:4617`). `restore-run-copy.sh` is the planning driver's resume (`:1-5`), a different path.

So after a stall kill, a tracked event file loses every event since its last commit, including the killed node's `AttemptStarted`. §3's rule, "a continuing run closes attempts left open at the next `RunStarted(mode="continue")`", then has nothing to close. The same holds for the reports record. **Change:** add the conflict to §7, resolved for fork 01. State the loss in §5's hard cases and in §3 → *Durability*. Bound it the way branch 3 bounds the reports record, or keep the event file untracked until its commit point.

**MF4. One trace per run breaks for every run the flow host does not drive.** §2.1 says the trace id "travels with the run's committed records, so a parked run, a multi-session run and a remote job continued by a new job keep one trace". §6 puts the ids in the flow host's event file. But:
- The driver runs only for the task engine with `scriptDrivenPlanning` on, which defaults to off (`01 → §1.0`). User-review runs, docs runs and default task runs therefore have no event file.
- For engine sessions, §2.1 and §6 say only that "the watcher does the same". They name no record the watcher writes the ids into and no commit point, and §5's table has no row for them.
- Neither section says who mints the run's single trace id when the driver and the watcher both launch sessions in one run, or how the second reads it.

A user-review run continued by a new remote job therefore starts a new trace. **Change:**
1. Make one party the run's trace-id minter, the watcher, which launches both the driver and the engine sessions.
2. Name the committed record that carries the id and the engine-session span ids, for example `run-analytics.json` or a watcher-committed file. Add it to §5.
3. Add the watcher's part to branch 12, or to a branch of its own.

**MF5. C5 states only half of fork 03's requirement, and a park breaks for shape (b).** Fork 03 asks for two things: the ids must exist before a session starts, and the parent spans must reach the backend in time. "Late parents can drop live child spans … A run that parks overnight loses its sessions' detail without an error", with a 12-hour LangSmith buffer and Langfuse requiring the root span (`03 → §9`). The synthesis sends every harness span after the fact: from committed records, at the next drive's start or after the analytics commit (§5 trace-export row, §6 step 4, `05 → §3.5`). Claude Code pushes its child spans live (`03 → §6`). Under (b), with Claude Code's spans on, a parked or continued run's sessions can therefore be dropped silently. §2.1 names a mitigation, sending each parent at launch and again at close, but no branch builds it. It also needs a live sender in the flow host or the watcher, which §4 does not provide (the flow host "Never: `tracescene`"). **Change:** in C5, state the timing half as unresolved and name where a launch-time send would live: a raw OTLP post by the watcher, or no Claude Code spans until open question 7 is settled. Tie open questions 7 and 8 to it, and qualify §1 row 2 accordingly.

## Should Fix

**SF1. §8's track rule contradicts its own *Waits on* lines, and two trace branches omit branch 1.** The header says the trace track "can start any time after branch 1 and waits on nothing in the reporting track after it". Branch 12 waits on 3, which is in the reporting track, and branches 9 and 11 wait on nothing, not on 1. Branches 13 (`tracescene/`) and 14 (`devscene-tracescene`) add shipped packages. They need branch 1's change that turns the shipped two-package layout into a list (§4 → *What a new shipped package costs*), yet 13 says "Waits on nothing in code". **Change:** rewrite the header as "independent of the reporting track except where stated", and add "1" to branches 13 and 14.

**SF2. §4 says the flow host "renders and writes no report", then keeps three that render.** In the same paragraph, the observations, clarification-digest and statistics rows "stay for now". Fork 01 classes closing observations and the digest as rendering, and the observations file text as "writing a report" (`01 → §3` table). **Change:** say "it renders no run summary. The observations, digest and statistics rows still render, pending open question 2."

**SF3. The synthesis does not show the statement kind of each claim, which #621 → *Done when* requires.** Line 29 carries over only the Documented label ("a fork cites a source; its label carries over"). An unattributed claim is said to be the synthesis's own Inference. Many cited sentences, however, are fork *Inferences* that appear unlabelled and read as fact:
- "(a) closes off neither (b) nor (c)" (§2.2; Inference in `03 → §8`);
- "Refused push … on a job, `Push the branch` retries" (§5; Inference in `05 → §3.2`);
- the cancelled-job sentence, whose loss bound is Inference in `05 → §3.3`;
- the whole §1 answer table.

**Change:** state the rule "a cited claim carries the label the fork gave it", and add *(I)* to the §1 table and to §5's hard cases where the fork marked Inference.

**SF4. The method section misstates length and one final state.**
- Fork 02 is 4 395 words (`wc -w`), also over the 4 000-word target, but the limits paragraph lists only forks 03, 04 and 05.
- Fork 02's final state is given as "All applied", but its response marks NtH5 "superseded by the framing amendment" (`02 → ## Review response`).

**Change:** add fork 02 to the over-length list, and write "All applied, NtH5 superseded".

**SF5. Branch 12 escapes the stop rule the synthesis cites.** §8 applies `06-suite-as-built.md` → §6.4 only to branches 13–15. It paraphrases the rule as "wait for a user to ask, the maintainer included". §6.4 actually leaves "TraceScene beyond a local B1 view" unbuilt "until a team asks", and "the maintainer included" empties that gate. Branch 12 adds a committed event file and `TRACEPARENT` minting to every run before any consumer exists, which is open question 4's branch noise for nothing yet. **Change:** quote §6.4 as written. Either put branches 9–12 behind the same gate or say why they are worth building without a consumer: branch 10 is, since it makes the usage pairing exact.

**SF6. The (b) push is shown as standard-library only, but Phoenix may need protobuf.** Fork 03 says Phoenix's HTTP endpoint is documented for protobuf only, and an OTLP/JSON push to it is **Unverified** (`03 → §3`). §2.2's (b) row, §1's "an OTLP/HTTP push" and branch 15 ("an adopter's Phoenix or Langfuse") do not mention it. §4's table gives `tracescene` "standard library and its declared deps", while fork 04 says "export libraries as optional extras" (`04 → §3.1`). **Change:** mark the Phoenix JSON push Unverified in §2.2. Say in §4 that protobuf encoding is an optional extra, and in branch 15 that it is needed for Phoenix.

**SF7. Branch 4 drops a fix fork 05 queued, without saying so.** Fork 05's branch 2 also carries "the `Observations._put_back_committed` fix" (`05 → ## Follow-up branches` 2; §4's list of queued work). §8's branch 4 omits it. **Change:** add it to branch 4, or name the branch that takes it.

**SF8. A minor conflict between forks 03 and 04 is not in §7.** Fork 04's `tracescene` row holds "a local store" and "Views, exports and a CLI as fork 03 settles them", and its branch 4 builds "its writer interface and local store" (`04 → §3.1`, `## Follow-up branches` 4). Fork 03 and §2 build no store and no viewer, only files (`03 → §10`). The synthesis silently takes fork 03's position. **Change:** add it as C8, resolved as "the local store is the OTLP JSON file", so that branch 13's planner does not read fork 04's row as a database.

**SF9. Length: 5 261 words against about 4 000.** Concrete cuts, about 1 300 words:
1. Method → *Framing changed three times*: one sentence pointing to `_brief.md` → `## Framing` (about −90).
2. §2 → *What the field shows*: drop it, since §3's first paragraph and §2.3 repeat it (about −80).
3. §2.1: merge the four bullets into two (mint and carry; late parents). The re-export bullet is open question 7 (about −80).
4. §2.2: drop the paragraph restating fork 04's five keep-open points, and cite `04 → §4.2` (about −60).
5. §2.3: cut the precedents paragraph and fold the conditions into one sentence (about −110).
6. §3: shorten *What GraphScene hands a host today* and *Durability* to one sentence each, citing `02 → §1`, `§4.6` (about −120).
7. §4: delete *Why the summary is not in the bridge*, which C1 already carries, and cut *What a new shipped package costs* to one sentence citing `04 → §5` (about −190).
8. §5 → *Today*: keep the per-engine bullet and the gap-1 sentence only (about −110).
9. §6: drop it, or reduce it to a five-line numbered list without prose. Steps 1–3 and 5 repeat §2.1, §3 and §5 (about −180).
10. §7: drop C7 (it says only "§8 merges them") and halve C3 and C5 (about −90).
11. §8: cut branch goals 1, 4 and 12 to their verbs and objects (about −120).
12. §9: merge open questions 7 and 8, and 3 and 4 (about −70).

## Nice to Have

**NtH1. §3 → *Durability* blurs what resets per drive and what resets per call.** It says "`seq` resets per run-mode call in all five drivers". Fork 02 says the flow host resets its dispatch counter *per drive* in all five drivers, and that attempt numbers restart per run-mode call (`02 → §4.6`, §1). **Change:** state both as fork 02 does.

**NtH2. §2.3 drops one of fork 04's extraction conditions.** Fork 04's condition 2, "A use without DevScene works from a clean machine" (`04 → §8`), is missing, and condition 2 shown is fork 03's release rhythm. **Change:** add it.

**NtH3. §5 → *Today* cites the wrong section of fork 01.** It cites `01 → §1.3` for node streams, the manifest and `observations.json` lost with the runner. Those rows are in `01 → §1.1`; only `test_run_logs/` is in §1.3.

**NtH4. Two branch goals are each one sentence, but long.** Branch 1 (59 words) and branch 4 (45 words) pack clauses into a single sentence. **Change:** keep the verb and object, and move the parts list to the cited fork.

**NtH5. The RagScene bridge row's "May depend on" is left as "—".** Fork 04 says it "may need no Python package at all" (`04 → §7`). **Change:** say that in the cell.

**NtH6. §2's "span-identity scheme" sits in TraceScene, but §2.1 has two other parties mint the ids.** The flow host (Python) and the watcher (shell) mint, and neither may import TraceScene. **Change:** say the scheme is W3C random 16- and 8-byte ids (`03 → §9`), so the minters need no shared code, and TraceScene only validates them.

**NtH7. "Pattern 3" is cited to the wrong section of fork 03.** `03 → ## What transfers` only refers to pattern 3; the patterns are defined at the end of `03 → §7`. **Change:** cite §7.

Verified as stated:
- **Method table.** All five MF/SF/NtH counts (01 2/6/3, 02 0/5/5, 03 1/4/6, 04 2/6/3, 05 3/6/3) and all five check counts match `reviews/*.md`. The final states for 01, 03, 04 and 05 match their Review responses, as do the word counts for forks 03, 04 and 05.
- **Fork 03 facts.**
  - GenAI conventions "Status: Development" and v0.1.0 on 2026-11-21 (`03 → §1`).
  - Langfuse's legacy API stopped on 2026-11-16 (`03 → §2`).
  - The session span as `gen_ai.client.invoke_agent`, the walk as `invoke_workflow` and the verdict as `gen_ai.evaluation.result`, with tokens only on the session span (`03 → §9`, `§10`).
  - `TRACEPARENT` read by `claude -p` (`03 → §6`).
  - LangSmith's orphan drop, `200` and 12-hour buffer, and Langfuse's root span (`03 → §9`).
  - The Langfuse footprint of 4 cores / 16 GiB (`03 → §8`).
  - "What not to build yet" (`03 → §10`).
  - The remote-job collector and CI-secret route (`03 → §8`, review 03 SF3).
- **Fork 02 facts.**
  - Eight events, `fan_out`, about 170 lines of code and 300–400 of tests, no schema change (`02 → §4`, verdict).
  - The `DispatchCounter.increment` and context-variable route with no API change (`02 → §4.4`).
  - Hooks are graph-declared and the flow host passes none (`02 → §1`, §2).
  - The walk state is a position (`model/walk_state.py:9`).
  - Fork 02's dependency on the bridge owning the observer, and on the event file being committed (`02 → ## Dependencies on other forks`).
- **Fork 04 facts.**
  - The import chain `report` → `host/run_reports.py` → `commit_points` → `run_control` → `graphscene` (`host/run_control.py:48` imports `Call, Dispatch, ExecutionLimits` from `graphscene`).
  - The console-script split, with the plugin literals unchanged (`04 → §2.2`).
  - Homes A/B/C and the verdict C (`04 → §2.1`).
  - The shipping cost rows, including `flow-walker.sh:224` (`04 → §5`).
  - The uv workspace lean (`04 → §5`).
  - The five keep-open points (`04 → §4.2`).
  - The engine sessions via `run-analytics.json` and the idempotent feed (`04 → §4.1`).
  - `feat_tracescene_server` (`04 → ## Follow-up branches` 9).
  - The extraction precedents (`04 → §8`).
- **Fork 05 facts.**
  - The `D` row's nodes, `--flip D`, `atomicWithPredecessor` and `not_committed → tick_done` (`05 → §3.2`).
  - The rule that the walk's owner commits and the bridge commits nothing (`05 → §3.1`).
  - The cancelled-job case (`devscene-run.yml:1035-1037` reads "A cancelled or timed-out `Run DevScene` step kills the watcher with its session") and the clean budget stop (`05 → §1.5`).
  - Gap 1, tick before summary (`05 → §2`).
  - Move first, then build the `D` row (`05 → §4`).
  - The per-engine summary rows (`05 → ## Proposed answer`).
- **Fork 01 facts.**
  - The driver runs for task runs with `scriptDrivenPlanning` only, defaulting to off, and only `run-analytics.json` covers every engine (`01 → §1.0`).
  - The analytics exceptions for a stall kill, a refused push and `timeout-minutes` (`01 → §1.3`).
  - Fork 01's choice to leave the summary's home to fork 04 (`01 → ## Proposed answer` 3), and to put the analytics port in the bridge (item 5).
- **Conflicts C1, C2, C3 and C6.** Each is stated correctly from both sides, and each resolution is consistent with the framing.
- **Branch mappings.** Every `(NN k)` fork-branch tag in §8 maps to the branch named in that fork.
- **Open questions.** Questions 1–11 each match the fork open question they cite.
- **#621's five questions and package map.** Each question has an answer. Each package is named with what it holds, what it may depend on and what it must never do. The scopes of `devscene-flow-host` and GraphScene are stated, and the writer's extraction is branch 1.
- **Framing.** No scene imports, depends on or reads another scene's shapes. All mapping between scenes sits in `devscene-tracescene`. GraphScene's observer and TraceScene's ingestion interface are generic support. Hosting shape (b) is kept as an endpoint setting and (c) as the maintainer's call, with evidence (`03 → §8`).
- **Hard cases that hold.** The PAUSE between nodes, the budget stop, the refused summary commit, the second summary write (`unchanged`), the failed run, an adopter with TraceScene and no DevScene, and a GraphScene adopter without DevScene all hold, apart from what MF2–MF5 name.
