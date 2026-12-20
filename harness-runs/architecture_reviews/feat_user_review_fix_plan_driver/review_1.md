# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

- **`task_1_plan.md` — one citation outside the core still points at the blocks' old place.** `plugin/instructions/user_review_fixes_instructions_autonomous.md` says the two gate findings folders are the ones the core's `## Flow` "names in the `findings_folder:` args of step 7 (business-parity, gated on `phases.parity`) and step 8 (architecture)". Task 1 moves both blocks, with their `findings_folder:` lines, to `## Dispatch blocks`, and checks mentions only inside the core. A reader still gets there, because steps 7 and 8 will name the new headings, so this is not a Must Fix. Source: `.claude/context/plugin.md` → `## Citation`, *"A citation names the file and the heading it takes content from"*. Add that file to Task 1's targets and point the sentence at the two gate headings under `## Dispatch blocks`.
- **`task_17_plan.md` and `task_2_plan.md` — the schema validation commands are gate leg `3g`'s.** Carried over from round 0. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` bars "a gate script", and whether the schema validator counts as one is not settled. Reading the new `-d` entry in `package.json` would avoid the question in Task 17.
- **`task_16_plan.md` lands `model.ts`'s wording before `task_17_plan.md` lands the schema's.** Carried over from round 0. `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent`, item 1, puts the schema first. Only a doc comment is affected. Move that bullet after the schema edit, or give the reason in the index's **Ship order.** paragraph.

## Nice to Have

- **`task_7_plan.md` — name the existing reader for the open rejected findings.** The limit park "lists the open entries of its `## Rejected findings`". `devscene-flow-host/src/devscene_flow_host/records/index_evidence.py` → `read_index_evidence` already returns them as `open_rejections`. Naming it in the bullet keeps a second parser out of `host/fix_plan_exits.py`.
