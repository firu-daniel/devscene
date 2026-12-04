# Task plan review — round 2

verdict: PASS
review_mode: converging

Both Must Fix items from round 1 are resolved in the current text.

- **Must Fix 1 (provenance spelling).** Tasks 5 and 6 now spell the provenance as *the `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` header of `push-branch.sh` in `<scripts_dir>`*. Each task also gains a `**Verification:**` grep showing that `<scripts_dir>/push-branch` is absent from its file. `cli/test/main-repo-resolution-corpus.test.mjs` polices only `/(?<!<MAIN_REPO>\/)<scripts_dir>\/push-branch\.sh/` and `/push-branch\.sh\s+"?\$/`, and the file's header says outright that the bare name `push-branch.sh` is not policed. The new spelling therefore passes the guard.
- **Must Fix 2 (static check for the conventions pair).** Task 7's **Depends on:** now restates the writer's bullet label byte-for-byte, and restates the header literal with the three files it must appear in. A new `**Work:**` bullet adds the two `test(...)`s. Task 8's **Depends on:** names all seven read files, and its `**Work:**` appends one `treeGuards` entry per file.
  - Task 6's check (17) is written as a `17. **…**` list item on the same line as the label. That matches the existing `16. **Every sweep row is grounded**` format of `plugin/agents/conventions-reviewer.md`, which Task 7's line search depends on.
  - Task 7 stays within the granularity budget: 15 points, 5 `**Work:**` bullets.

The index still has no `## Rejected findings` section. The story index and the 9 per-task files still correspond 1:1.

Scope register: I re-ran derivation entry 1 verbatim. Its output (`devscene-run.yml`, both copies of `push-branch.sh`, and seven `docs/` files) is ⊆ the rows' `Site` paths. I re-walked entry 3, which reaches row 23. I re-walked entry 4 and found no ledger rule naming a workflow edit, a `.github/workflows/` path or the push refusal. I re-walked entry 2; the gap is under Should Fix 2. The new "Re-executed in revision round 2" paragraph is accurate: the three newly read files are rows 1, 16 and 17.

## Should Fix
1. **`task_5_plan.md` (*its provenance* item under **What this task defines**) and `task_6_plan.md` (second `**Work:**` bullet) name a `treeGuards` test neither task creates nor edits.** Both name `cli/test/main-repo-resolution-corpus.test.mjs`, and both add that `unit_loop_core.md` → `## The test-run rule` point 7 "runs it on this unit". Point 4 says "No plan names a tree guard the task neither creates nor edits". The guard run belongs to the loop, never to the plan.
   - Why not Must Fix: the guard named is exactly the one point 7 selects for a `plugin/**/*.md` change, and neither bullet asks for any other run, so I cannot complete a failure sentence.
   - Fix: state the forbidden pattern and the grep-absence check without naming the guard file or point 7. The `**Verification:**` greps already carry the property.
2. **Scope register, disposition (ii), still not acted on (round 1 Should Fix 3).** The register changed this round, so the duty re-ran in full. Derivation entry 2 still reaches neither of these sites, which route an implementer park's answered pair on resume:
   - `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 2 — resumability` case (a);
   - `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` → the writer-pairs rule.

   Corrected entry 2: add *"for the resume on the answer, every section that routes an answered clarification pair to an agent on re-entry"* to its per-candidate decision rule. Both sites are `no-change`.
3. **Round 1 Should Fix items 1, 2 and 4 are unchanged and stay open as a record:**
   - the job-resume citation to `hr_run_fast_forward_var` in the third `Assumption:`;
   - the macOS clone sync-in before Phase A;
   - Task 4's `**Work:**` and `**Verification:**` disagreeing about fenced commands.

## Nice to Have
1. **`task_6_plan.md` → **Depends on:**.** The closing fence of the label's code block is followed on the same line by text ("``` Task 5 also adds the writer's …"). In CommonMark that is not a closing fence, so the rest of the file renders as code. No parser reads per-task files, so this is formatting only. Put the closing fence on its own line.
