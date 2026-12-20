### 2. Move the fix-planning park's prose blocks into its template directory

**Site:** `devscene-flow-host/src/devscene_flow_host/host/fix_plan_exits.py` → the constants `FAILED_ROUND` ("Review round {number} failed, and the plan has not been revised since. ") and `REJECTED_ENTRIES` ("Open entries of the plan's `## Rejected findings` section:"), used in `_Actor._failed_round` and `_Actor._limit`.

**Problem.** Both constants are multi-line blocks of a park body, written as string literals in code. `FAILED_ROUND` is a full paragraph joined from adjacent literals, with blank lines and a slot for the failed reviews. The row already has a template directory, `host/fix_plan_templates/`, and renders the rest of each park body from it, so the text a person reads in one question is split between that directory and the module.

**Rule.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: "Prose a `host` step writes or sends — a park body, an agent prompt, a ledger or digest block — is a `.md` template in a `<area>_templates/` directory beside its module, named by a `Final` constant, read as package data through `importlib.resources`". `harness-runs/lessons.md` → `## Code structure` adds: "Never hold it as string literals joined in code; only the values substituted into it stay in code."

This is a Should Fix: the rendered text is correct, so no step gives a wrong result.

**Fix.**

1. Add `devscene-flow-host/src/devscene_flow_host/host/fix_plan_templates/failed_round.md`:

   ```
   Review round <number> failed, and the plan has not been revised since. These reviews failed it:

   <failed>
   ```

2. Add `devscene-flow-host/src/devscene_flow_host/host/fix_plan_templates/rejected_entries.md`. Its first line is blank:

   ```

   Open entries of the plan's `## Rejected findings` section:

   <entries>
   ```

3. In `fix_plan_exits.py`, replace the two constants with file-name constants beside `LIMIT_TEMPLATE`: `FAILED_ROUND_TEMPLATE: Final = "failed_round.md"` and `REJECTED_ENTRIES_TEMPLATE: Final = "rejected_entries.md"`.
4. In `_failed_round`, return `_rendered(FAILED_ROUND_TEMPLATE, {"number": str(evidence.round), "failed": failed})`.
5. In `_limit`, set `"rejected"` to `_rendered(REJECTED_ENTRIES_TEMPLATE, {"entries": "\n".join(rejected)})` when `rejected` is not empty, and to `""` otherwise.

`fix_plan_template` drops each file's one trailing newline and `_rendered` adds one back, so every park body stays byte for byte what it is now. The single-line items and titles in the module (`FAILED_REVIEW`, `BLOCKER_ITEM`, `REFUSED_OPENING`, `BRANCH_GONE_OPENING`, `STOP_TITLE`, `REFUSED_TITLE`) are values put into a template and stay as they are.

**Verification:** the park bodies asserted in `devscene-flow-host/tests/test_fix_plan_exits.py` describe the same text before and after, so no expected value there changes.

**Deviations from plan:** The claim that every park body stays byte for byte the same rests on reading the two templates, `fix_plan_template` and `_rendered` against the removed literals, not on execution. This unit did not edit `devscene-flow-host/tests/test_fix_plan_exits.py`, so its run is deferred to the Run gates phase.
