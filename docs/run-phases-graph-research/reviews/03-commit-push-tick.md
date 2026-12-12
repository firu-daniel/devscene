# Review — 03-commit-push-tick.md
verdict: FAIL
Checks run 2026-12-01: 34 repository citations checked against `11cb8c03`; 0 fetches (the fork cites no web source); 9 searches (artifact kinds in `unit-commit-lib.sh`, hook declarations in `task_plan_writing.graph.json`, the docs checklist format, the protected-set and workflow-dir helpers, the self-pause mechanism, untracked-file handling in the reset, `pushed:` failure lines, §1.6's retry sentence, forks 01 and 05 on restore and pin); 6 hard cases walked (killed mid-node, remote job cut at the time limit, refused push, commit landed but not pushed, PAUSE between nodes, retry after a partial effect).

## Must Fix

**MF1. The refused-push proposal weakens the guard instead of adding detection on the run side.** §4 (lines 139–143) proposes that the watcher's tick pass "leaves the run alone" and that `classify_run_exit` "reads a driver park written over a push refusal as `parked`, filing the record as handled". The §4 table maps `pushed: refused` to `Completed("push_refused")` → park. Evidence: today every record fails the run "whatever its reason" (`scripts/autonomous-watcher.sh:525-537`, `:5286-5309`, `:4325-4331`). The maintainer has settled that this failure is correct attack prevention and must stay as it is. The gap the maintainer sees is that a run never looks ahead. The proposal also folds the credential refusal into the park (`push-branch.sh:68-97`). A "push it by hand" park on a commit that carries a credential is the worst outcome. Change:
- Leave `push-branch.sh`, `check_push_refusals` and `classify_run_exit` unchanged.
- Add a pre-push check function node. It lists the commits to send, using the same `rev-list` as `push-branch.sh`, and tests their paths against the protected surface: the workflow prefix `HR_REMOTE_WORKFLOWS_DIR` (`scripts/lib/harness-run-lib.sh:6213`), and possibly the protected set behind `hr_run_surface_check_var` (`:4438-4448`). Factor the match into one library helper that both `push-branch.sh` and the node call, so the two cannot drift.
- On a hit, the commit stays local (commit without `--push`) and the node parks with a clarification asking the user to push by hand in a supervised session. On resume, `publish` finds nothing to send.
- A refusal that still reaches `push-branch.sh` means the pre-check missed. That stays a run failure, as today.
- Remove the `push_refused → park` row and the watcher changes. Rewrite Open question 1 as settled: the guard fails the run; the run pre-detects and parks. Keep the credential case out of the park entirely.

**MF2. The resume rule §5.2 ("current is a commit node: do not restore") contradicts forks 01 and 05, and the stall watchdog breaks it.**
- Fork 01 continues only from a pin taken *after* a landed commit, and assumes "a dirty tree is restored to HEAD before a phase is entered" (`01-driver-shape.md:175`, `:259`). A live walk sitting on a commit node is therefore never resumed.
- Fork 05 rules that "a tree restore throws the saved walk away and re-enters through `Walker.start`" (`05-runtime-sized-sets.md:193`, `:215`).
- Independently, the watchdog resets the tree before every stall resume (`autonomous-watcher.sh:5184-5209`; `hr_run_reset_var` at `harness-run-lib.sh:4599-4611`). So the saved walk on a commit node meets a tree whose tracked edits are gone.
- `--require-work` guards only `--unit task` / `review_item`. An artifact commit node (`plan-round`, `review_plan_file`, `fix-plan-round`) gets exit 3. §4 reads that as `Completed("committed")`, and the walk moves on past lost tracked edits: the mixed-revision hazard `docs/remote-execution.md:215` describes.

Change: adopt one rule across the three forks. Any restore, by the driver or the watchdog, discards the live walk, and the driver continues only from fork 01's pin or rebuilds from the ledger. Drop §5.2 and the "Do not restore" sentence in the verdict. Add to *Dependencies* that the watchdog's reset must invalidate the live walk (or the pin check makes that automatic).

**MF3. Planning's convergence commits are miscounted, and P2's row describes a commit that does not exist.**
- The §3 table row `P2` says "UI-test round, then flip … same shape on the UI-test loop". No UI-test round commit exists: the artifact kinds are listed at `scripts/lib/unit-commit-lib.sh:496-573`, with no UI-test round kind. UI-test drafts stay untracked until convergence (`docs/remote-execution.md:215`).
- `P2` passes on `ui_review` PASS or `no_ui` into `convergence` (`scripts/flows/task_plan_writing.graph.json:174`, `:191`). The terminal's `before` runs `flip_ledger` and then `commit_convergence` (`:212`).
- So convergence today is up to **four** commits: `ledger-flip P2`, `ui-test-plan`, `task-plan`, `ledger-flip P3` (`host/planning_hooks.py:99-114`). P2 is also flipped *before* its artifact commits, which breaks §1.2 today (`autonomous_pause_and_ledger.md:50-54`). The fork does not notice that.
- The Proposed decision says the change ends "convergence's three commits", yet the proposal itself keeps two.

Change: fix §1.3 (four commits, P2 flipped first). Make the `P2` row `--artifact ui-test-plan --flip P2` and the `P3` row `--artifact task-plan --flip P3`. State that convergence goes from four commits to two, or to one if a single call may carry both flips. Correct the Proposed-decision bullet and the verdict to match.

## Should Fix

**SF1. The hold-signals flag costs the decided boundary rule something and buys little; label it and constrain it.** The real backstop is the step timeout, which kills mid-anything (`docs/remote-execution.md:207`), so `--require-work` and fork 01's pin are what make the gap safe. The flag is generic as a flag (`RunSignals` is GraphScene's own concept, `engine/safety.py:1-10`). But it removes node boundaries from the decided "preferred stopping point" rule, and the fork should label that as a cost of the decision. The 240-minute self-pause is a PAUSE file the job drops (`cli/templates/github/workflows/devscene-run.yml:346-347`), so the flag defers it by one node and does not lose it. Say so. If the flag is kept:
- name it for its generic meaning (for example "atomic with predecessor");
- add a static check that the node has one predecessor and that held nodes do not chain, or PAUSE can be starved;
- have the host's boundary time check budget the work node and its commit node as a pair;
- note how it interacts with fork 05's per-launch PAUSE inside `each` rounds.
Otherwise drop the flag, and rely on the pin plus `--require-work`.

**SF2. `--require-work` covers too little.** It applies to unit forms only, so artifact commit nodes have no guard (see MF2). "The work node's recorded outcome is `implemented`" is also ambiguous for a multi-layer unit, which has one node per layer (`unit_loop_core.md:86`). Define it as "any layer node of the unit recorded `implemented`". Either name what guards artifact commit nodes (the pin), or extend the guard to them.

**SF3. The `--flip` refusal "while the readiness index keeps a `[ ]`" breaks Phase E.** `E` flips when "QA passed with only per-test-blocked tests left `[ ]`" (`plugin/instructions/plan_orchestration_instructions_autonomous.md:185`). Limit the refusal to the rows whose flip rule is "all `[x]`" (A, C, A1.5f, A2f, C2f, R3), or have E flip alone.

**SF4. The `pushed:` split leaves out the deleted-branch case.** `pushed: failed` also covers `… no longer has …` (the branch was deleted on its remote) and `— nothing to push` (`scripts/commit-on-branch.sh:985-993`; `push-branch.sh:45-66`). Treating a deleted branch as a transient failure plus an observation keeps a run working on a branch its remote deleted (Gate 12 round 9, cited in `push-branch.sh:59-61`). Add a distinct value, and route it to stop.

**SF5. The case against hooks is overstated.** `run_loop.py:62-64` adds that "a host that must not lose one makes it re-derivable from what `current` returns, as the harness's round and ledger hooks are". Every planning commit hook is a round after-hook or an end before-hook (`task_plan_writing.graph.json:135`, `:212`), and those re-run on `continue_run` (`run_loop.py:49-51`). The node choice still stands on routing (park, `no_work`, bounded retry). Restate §2's table row, the first Proposed-decision bullet and the verdict so they do not imply that planning's commits can be lost.

**SF6. §1.6 is quoted against its own text.** The §4 table row "other exit 1, exit 2 → park … (§1.6: 'treat the commit as **not landed**')" uses the sentence as a reason not to retry. The same sentence goes on: "and re-run it as a plain single-statement command" (`autonomous_pause_and_ledger.md:339-340`). Cite `unit_loop_core.md:97` instead ("**1 or 2** — the `error:` line it prints `<escalate>`s"), and note that §1.6's re-run is retired.

**SF7. The docs engine is left Unverified when the source is readable.** The checklist format is at `plugin/instructions/docs_orchestration_instructions_autonomous.md:34`. The box flips in the same commit as the doc (`:59`, `:73-75`), and the commit form is at `:104-110`. So the docs engine already meets "work and tick in one commit". What `--unit doc` needs is a checklist kind that `ucl` classifies, which is not a readiness index today. Also separate the docs engine from the docs *phase* (Override H, `docs_phase_instructions.md`), which §3 conflates under "the docs flows".

**SF8. Unlabelled inferences.**
- "A commit takes seconds, so the exemption costs no time budget" (§2) needs an Inference label.
- "a remote job does not carry tracked edits" is cited as Documented to `remote-execution.md:215`. That paragraph says "only planning is carried". Mark the conclusion as Inference from that line.

**SF9. Length: 4 607 words against the brief's 2 000–4 000.** Cuts that are not earned:
- §1 (1 213 words). §1.1's exit table and the "Two details" bullets can shrink to the three literals the proposal uses (`pushed:`, exit 3, the ref-lock line).
- §1.4 is restated in §4's best-effort paragraph.
- The "Changes by party" bullet repeats §3 and §4.
- The verdict's first four sentences restate §2.
Target about 3 800.

## Nice to Have

**NtH1.** Add Setup's `--artifact ledger` creation commit and the `rescreened-input` gate commit (`plan_orchestration_instructions_autonomous.md:298`) to §3's table, so every phase in #504 appears, Setup included.

**NtH2.** The ref-lock exit already exists internally as case 4 (`commit-on-branch.sh:1150-1151`). Say that the change only exposes it in front-end forms.

**NtH3.** Align `publish` with fork 01's "a landed but unpushed commit in the same checkout is pushed first" (`01-driver-shape.md:184`), so the synthesis names one node.

Verified as stated:
- The five front-end forms and the usage block (`commit-on-branch.sh:249-254`, `:348-354`), and the duplicate-flag usage error (`:536`).
- The return block fields (`:323-330`).
- The tick as the last step before the commit, with restore on refusal (`:285-294`, `:1018-1031`, `fe_untick` `:479-488`).
- `--entry` accepted on every artifact kind (`:583-585`) and validated only (`unit-commit-lib.sh:502-504`).
- `ledger-flip`'s subject and paths (`:529-532`).
- `ucl_stage_set` counting only plan, detail and findings as index-only (`:433-476`).
- Exit 3 on an already-`[x]` entry with no diff (`:913-915`), and `already-[x]` reporting (`:949-951`).
- `--push` after exit 0 or 3 (`:339-346`, `:997-1002`).
- An open entry over an empty diff commits index-only with only a notice (`:913-948`, `unit_loop_core.md:100`).
- `commit_points.commit_artifact` returns on the exit code alone and never reads `pushed:` (`commit_points.py:96-102`).
- Hook exceptions propagate, and a dispatch after-hook is never re-run (`model/hooks.py:13`, `run_loop.py:49-51`, `:277-286`).
- `CommitPointError` is exit 2 (`planning_driver.py:13-14`, `:166-173`).
- The watcher's push-refusal fail and kill (`autonomous-watcher.sh:525-537`, `:5286-5309`, `:4325-4331`), and `planning driver failed` (`:3985-3987`).
- The watchdog reset is `read-tree --reset -u`, which leaves untracked files in place (`harness-run-lib.sh:4599-4611`). The untracked-file claim holds, and `--unit task` sweeps such files in (`commit-on-branch.sh:910`).
- `attempts.py:1-21` failure classes, and `clear_set` checking PAUSE and STOP before each set.
- The 19 commit points, the docs plain-form commits and the "never escalated" sentences (`plan_orchestration_instructions_autonomous.md:67`, `:276-306`).
- Best-effort observations revert their own edit (`observations.py:164-172`).
- The job's `always()` push (`devscene-run.yml:1044-1051`).
- `run_exits._partial` (`:413-419`).
