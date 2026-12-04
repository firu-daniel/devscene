# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_5_plan.md` — the renamed fork paragraph restates §1.4's seeding rule while its own Depends-on says it restates none of it.** Task 5's Work bullet for `## Override 5` has the paragraph **Record the phase lines in that same write.** say that the creation act "marks a `[-]`-eligible entry `[-]` when the `phases.*` flag gating it is `false` or the launch prompt's remote-job clause excludes it (`E`, never `P2`)". Task 5's own **Depends on** says: "This task restates none of that and cites §1.3–§1.5 as the fork already does". Task 3 makes `plugin/instructions/autonomous_pause_and_ledger.md` §1.4 the sole owner of the seeding grounds. `.claude/context/plugin.md` → `## Writing agent prose` (*"Each rule is stated once."*) and `## Cores, forks and the single-owner rule` require the fork to cite that rule, not carry a second copy of its grounds. The current fork paragraph already has this shape (it lists the grounds, then says "none of them is restated here"), so this is not a new defect. No step fails today; the risk is that the two copies drift apart the next time a provenance changes. Suggested change: word the paragraph as "writes the ledger's `## Run mode` block and seeds the `[-]`-eligible entries per canonical-doc §1.4 — one write, one commit", and drop the inline list of grounds.

## Incidental findings (not gating)

- `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` and `## Shared code and constants` currently name `run_mode_skips_<id>`, `read_run_mode`, `RunModeUnresolved`, `_RUN_MODE_HEADING` and `_SKIPPED_PREFIX` as observed rules and examples. Tasks 13, 15 and 19 falsify them. The story index records the document as `no-change` with a `corpus_staleness` `stale-rule` entry (scope register row 2). That is the right route, because a conventions document is never a plan target. The end-of-branch review should confirm that entry was raised.
