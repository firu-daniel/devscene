# Review — README.md
verdict: FAIL

Checks run 2026-12-01: 46 fork citations (`NN → §x`) checked against the revised forks and their `## Review response` sections. Every row of the method table was checked: the MF/SF/NtH counts and check counts against all six review files, and the final state against all six Review responses. All four of the synthesis's code checks were re-read at their `path:line`. Three more code reads: `devscene.config.json:10` (`stateDir`), the artifact kinds at `scripts/lib/unit-commit-lib.sh:496-576`, and the watcher's pre-launch commits at `scripts/autonomous-watcher.sh:5660-5725`. Issue #504 was read with `gh issue view`. The chosen resume rule was walked through five cases: a kill mid-node, a watchdog reset, a remote job cut at the time limit, a PAUSE between work and commit, and an in-flight `each` member. Dropping the live-walk exception was weighed against fork 05's §3.1 loop. Paste-ready blocks compared pairwise: 5 × 4. Open questions compared against all six forks. `wc -w`: 4,497. Nothing was run besides read-only `sed`/`grep`/`gh`.

## Must Fix

**MF1. §7.1 and §7.5 say the flag "keeps clean stops out of that gap" between a work node and its commit. That is false, so the cost of dropping the live-walk exception is understated.**
Evidence:
- STOP still applies before a flagged node (`03 → §2.1`; §4's text: "STOP still applies").
- The flag needs "One unflagged predecessor" (§4's text; `03 → §2.1`). In the loop §6 settles, that predecessor is `advance`, not the work node: "`pick` → `implement` → [`review`, capped at 5] → `advance` → `commit`" (§6's text; `05 → §3.1`). A multi-layer unit runs `implement` → `advance` → `implement` … before its one commit (`05 → §3.1`; `unit_loop_core.md:58`).
- So PAUSE and the boundary time check can fall after any `implement` or `review` node, with the tree dirty.
- Fork 01's live walk was usable exactly when the pending node was a commit node and the tree was dirty (`01 → §3.4`). After a crash at that point, dropping the exception redoes the whole unit, not "one work node": every layer's implementer, and in `R3` (per-unit review on) up to 5 implement/review iterations. The pin's counters also come back at their old values.
- The §2 text says "Every clean stop commits, then pins". It does not say what a clean stop commits mid-unit. Committing the work would land work without its tick, against the decided one-commit rule. Not committing it means the restore discards it.

Change:
- In §7.1, §7.5 and §2's text, say that a clean stop inside a unit commits nothing of the unit, and that the next drive restores the tree and re-runs the unit.
- State the cost as the whole uncommitted unit (N layers × up to 5 review iterations in `R3`).
- Then decide again with that cost in view: drop the live-walk exception, or keep fork 01's version. Or fold `advance` into the commit node, so that the flag covers single-layer units without per-unit review, and say that it covers only those.

**MF2. The §3 text block contradicts the §4 and §6 blocks on STOP.**
Evidence:
- §3: "STOP and PAUSE are asked before each (except a node flagged `atomicWithPredecessor`)". This exempts the flagged node from both.
- §4: "no PAUSE and no boundary time stop before it; STOP still applies."
- §6: it "exempts a member's commit from PAUSE and the time check."

Change: in §3, write "STOP and PAUSE are asked before each call. A node flagged `atomicWithPredecessor` skips PAUSE and the time check, never STOP."

## Should Fix

**SF1. The restore's `<stateDir>/` carve-out has two problems: "planning's drafts excepted" changes nothing, and the carve-out keeps every untracked file a killed node left there.**
Evidence: `stateDir` is `harness-runs` (`devscene.config.json:10`), and the drafts already live under it (`unit-commit-lib.sh:521-523`: `$s/ui_test_plans/…`, `$s/plan_revisions/…`). A half-written findings or review file under `<stateDir>/` survives the restore. Entry rules and `_usable` read such files ("when its findings file is missing", `01 → §1.2`).
Change: replace the clause in §2's text with "untracked paths under `<stateDir>/` are kept; outside planning, entry rules read only committed artifacts". Add the leftover-file case to §9.

**SF2. R1 and R2 would reverse a "Decided 2026-12-01" item, and neither §3's text nor §10 Q1 says so. §3's block also names R1–R4 without defining them.**
Evidence: #504 → Function nodes records as decided that "the dev server … the gate worker … are function nodes". R1 makes both of them dispatch nodes: "Two deterministic steps become dispatches" (`02 → §7`). R2 moves the server into each `qa-tester`.
Change: label R1 and R2 as reopening the decision, which needs the maintainer's explicit reversal. R3 and R4 stay within it. Give each route a one-line definition inside the §3 block so the block can be pasted as it stands.

**SF3. §10 loses five fork open questions.**
- 01: fresh loop budgets after a rebuild.
- 03: whether the `flow progress <id>` body line is wanted. §4's text also never mentions it or `ledger_flipped:`.
- 05: whether lock-step is enough until waves land.
- 05: on a mid-wave kill, whether finished but uncommitted members are committed first.
- 05: where a wave-end failure on a path no member owns goes.

Change: add the first three to §10 Q8. Add one line deferring the two wave questions to the waves session.

**SF4. The §7.7 "one cutover" row mixes two documents and ignores delivery order.**
Evidence:
- Graph `formatVersion` 6 is the graph document (`02 → §2`). Walk v3 is the walk document (`05 → §4`). §3's text keeps `formatVersion` 6 but never says that `awaiting: "call"` needs the walk bump.
- `each`, `subgraphs`, `exclusive` and `atomicWithPredecessor` change the graph's key set again. Under the rule `02 → §2` cites, that is another graph-format bump, and no block mentions it.
- Function nodes are needed by the first rows (setup). `each` is needed only at Phase E.

Change: say that walk v3 ships with the function node, either reserving `items` and members or planning a v4. Add the graph-format bump for the `each` features to §6's text.

**SF5. Four citations point to the wrong fork or section.**
- §7.7 "Goes away headless (`04 → §1`)": fork 04 §1 says nothing about the dispatch-additions record going away. The source is `02 → §6` ("empty with no orchestrator") and `02 → ## Dependencies`.
- §7.7 "no artifact kind for them (`03 → ## How this was researched`)": that search found no kind "for a UI-test review round", which is a planning artifact. It says nothing about Phase E's per-test files. The fact still holds: `unit-commit-lib.sh:496-576` has no QA kind. Cite that.
- §7.1 "cannot hold in an `each` round (`05 → §4`)": fork 05 says this of fork 03's withdrawn case 2, not of fork 01's live walk. Label it Inference.
- §8 "No sample task prompt exists (`04 → §2`)": the fact is in fork 04's method section, under "Searches that found nothing".

Change: fix all four.

## Nice to Have

**NtH1.** §11 says "five generic features", but §3's text also adds a per-node `maxAttempts`, `FunctionHost` and `CallRun` rows. List them, or say "five, plus …".

**NtH2.** The §8 row "`MAX_TOTAL_DISPATCHES` per phase" paraphrases #504. The issue's text is "Each phase must keep … the `MAX_TOTAL_DISPATCHES` counter". Quote it.

**NtH3.** §9 risk 2 and §10 Q5 both cover removing untracked files. Keep the question and cut the risk to a pointer.

**NtH4.** §5's "prose that no fixed grammar parses" overstates `04 → §2`, which says the precedent "would not parse" under this grammar. Reword it.

**NtH5.** At 4,497 words the file is at the 4,500 cap, and the fixes above add text. Offset them: §7.7's formatVersion and dispatch-additions rows, and §7.3's "GraphScene gains" list, which names one item that waits and one that does not come.

Verified as stated:
- **Method table.** Every MF/SF/NtH count and check count matches its review: 01 2/9/5 with 31/0/9/7; 02 2/7/4 with 31/3/6/6; 03 3/9/3 with 34/0/9/6; 04 3/8/6 with 41/0/31/6; 05 3/9/3 with 34/3/9/6; 06 2/7/6 with 18/31/2/6. Every final state matches its Review response, including the 01 SF9, 04 SF3 and 06 MF1 partials.
- **The four code checks.** `record_run_analytics` "after every session" (`autonomous-watcher.sh:4170-4174`), called at `:3796`. The single `observations.flush` in the driver's `finally` (`planning_driver.py:259`). The intake file committed "as the `observations` artifact" (`host/observations.py:1-3`). "hold-signals flag" at `reviews/03-commit-push-tick.md:32`.
- **Fork citations that hold.** `01 → §1.2`, `§1.4`, `§2`, `§2.1`, `§3.3`, `§3.4` (four live-walk conditions, set pin to `Walker.start`), `§3.5`, `§3.6` (still names fork 03's park), `## Dependencies` (end-of-drive flush). `02 → §1`, `§3`, `§4`, `§5`, `§6` (park, flush, E.2; teardown on halt or pause), `§7`, `## Dependencies`. `03 → §1.1`, `§1.2`, `§1.3`, `§2`, `§2.1`, `§3` (`--artifact doc`, four commits to two), `§4.2`, `§5` (pin equality, Unverified `rm`), `## Dependencies`. `04 → §1` (seven duties, three carriers), `§2`, `§3`, `§4`, `## Open questions`. `05 → §1`, `§2`, `§3.1` (`--unit doc` marker), `§3.2`, `§3.3`, `§3.3a` ("neither proposed here"), `§3.4`, `§4` (equality cited), `## Fork verdict`. `06 → §2`, `§3`, `§4`, `§5.1`, `§5.3`, `§6.2`, `## What transfers`, `## Open questions`. `reviews/01 → MF1`.
- **Resolutions that follow from the evidence.** §7.2 (per-node flush). §7.3 (same document, inlined). §7.4 (a list). §7.6 (only the pre-check parks; a credential refusal never parks). The §7.7 rows on map against loop, nested maps, `--unit doc` and failure class.
- **Resume-rule walks that hold.** A kill mid-node restores the tree and continues from the pin. A watchdog reset is caught by the untracked-file restore with no signal from the watcher. A remote job cut at the time limit resumes from a pin carried as `<enc>.json`, and rebuilds when the push or the pin write was lost. An in-flight `each` member restarts under the member clause.
- **Paste-ready blocks.** Consistent with one another apart from MF2, SF2 and SF4. No block reopens a decision apart from SF2. Every GraphScene feature named is generic.
- **§8 findings.** Each is supported by the fork it cites, apart from SF5's §8 row.
- **Fixed opening.** Title, `**Who reads this:**`, `## How this was researched`.
- **Watcher pre-launch commits.** The task-prompt and checklist commits land only when the inbox is dropped (`autonomous-watcher.sh:5670-5725`), so they do not invalidate pins on a resume.
