# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **Task 1's reached-review gate hides review artifacts that today's step 5 shows (`task_1_plan.md`)**
   Today step 5 runs when the run has *"status `completed`/`failed`, or review artifacts exist"*. Task 1's new gate counts review artifacts, and a local `completed`/`failed` status, only *"When the ledger is absent"*. With a ledger present, only `Bg` at `[x]` or the user-review header counts. Some review artifacts that step 5 lists are committed before `Bg`:
   - the branch parity review (`A1.5g`) writes `business_parity_branch_reviews/`;
   - the branch architecture review (`A2g`) writes `architecture_branch_reviews/`.

   (`plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates …`, the `A1.5g.` / `A2g.` / `Bg.` lines.) So under the new text, a run parked or failed at `A2f` with open architecture Must Fix items gets the "no review artifacts yet" skip, although those artifacts exist. It also loses the documented blocks and the statistics the task prompt asks the digest to report. That is a regression for local runs, which the prompt's *"Check whether this also helps a local run"* does not license. The prompt's complaint is a remote run being **skipped** on a stale status. It does not ask to narrow the existing triggers.
   **Raised against:** "When the ledger is absent, it has reached review when review artifacts exist in step 3's artifact source, or, for a local record only, when `status` is `completed`/`failed`."
   **Must hold:** Step 5's gate admits every run today's gate admits, whether or not it has a ledger. The ledger, and artifacts read from step 3's artifact source, add new ways in. Only a Remote record's last-synced `status` is barred from deciding a **skip**.
   **Class:** Wrong behaviour
   **Failure:** Take a local record with `status` `failed`, a ledger with `A2g` `[x]` and `Bg` `[ ]`, and a committed `architecture_branch_reviews/<branch>` index with one `[ ]` Must Fix. If the implementer writes step 5's gate as Task 1's Gate bullet states, then `/devscene:branch-status <branch>` prints the "no review artifacts yet" skip line instead of listing that STILL OPEN finding, which today's text lists.
   **Fix:** In `task_1_plan.md`, rewrite the Gate bullet as one disjunction that applies whether or not the ledger exists. The run has reached review when any of these holds:
   - its ledger is the task-engine form with `Bg` at `[x]`, or is the user-review form;
   - review artifacts exist in step 3's artifact source;
   - for a local record, `status` is `completed`/`failed`.

   Keep the sentence that a Remote record's last-synced `status` never decides it. In `task_3_plan.md`, bring the restated *"The "reached review" test comes from that ledger's `Bg` entry, or from a user-review ledger"* in line with the corrected contract, so the guide does not describe the narrower gate.
2. **Task 1 prints an operator command inline in a line of prose (`task_1_plan.md`)**
   The ref-probe line puts the fetch command the operator is meant to run in the middle of a sentence. `harness-runs/lessons.md` → `## Adopter-facing documentation`: *"Every command an adopter is meant to run sits in a fenced block, one command per line; never inline it, join two with prose, or cut its block when compacting a document."* The same command file already follows this for its other operator command: step 6 names the `PARK_LOOP_CLEAR` clear action *"for the operator to run — this command does not run it"* in its own fenced `bash` block. Task 3 applies the lesson to the same fetch command in `docs/remote-execution.md`. Only Task 1 inlines it.
   **Raised against:** "print `Branch on GitHub: <hash> <commit time> "<subject>" — as of this checkout's last fetch; git -C <MAIN_REPO> fetch origin <branch> refreshes it`"
   **Must hold:** Every command the digest names for the operator to run is printed in its own fenced block, one command per line, separate from the status line. Step 6's clear action is the existing example.
   **Class:** Broken contract
   **Failure:** If the implementer writes step 3's ref-probe output as Task 1's Work bullet specifies, then the digest's freshness line carries `git -C <MAIN_REPO> fetch origin <branch>` joined to prose inside one printed line, the form the lessons ledger forbids, where step 6 of the same file fences its operator command.
   **Fix:** In `task_1_plan.md`, end the exit-0 line after the tip and the "as of this checkout's last fetch" clause. Then specify a fenced `bash` block holding `git -C <MAIN_REPO> fetch origin <branch>` with the real values substituted, introduced the way step 6 introduces its clear action: for the operator to run, and not run by this command. Adjust the third Verification bullet so that it locates `fetch` in that block and in the read-only paragraph.

## Should Fix
1. **Task 2 still turns a correct count into a wrong one (`task_2_plan.md`).** Raised in round 0. It is not resolved in the plan and not recorded under `## Rejected findings`. The `### 1.7` paragraph's "Three consumers" already counts the branch-status command: the watcher, *"The branch-status command never opens the ledger at all."*, and `/devscene:branch-resume`. Replacing that sentence adds no consumer, so the Work bullet's *"Change "Three consumers" to "Four consumers""* would leave the paragraph saying four while naming three. Drop that instruction and keep "Three consumers".
2. **Task 1's `fetch` grep still risks contradicting its own Work (`task_1_plan.md`).** Raised in round 0, and neither resolved nor recorded. Work bullet 1 describes the source as *"the branch on GitHub as the main checkout last fetched it"*. Step 4's existing *"as of the main checkout's last fetch"* sentence also travels with the `origin/<branch>` text that bullet moves. The third Verification bullet allows `fetch` only *"as the command printed for the operator, and in the read-only paragraph"*. Text that follows the Work can hit `fetch` outside both places. Match the command form only (`fetch origin`), or allow the step-3 source bullet's freshness wording. Must Fix 2's fix touches the same bullet.

## Nice to Have
1. **`task_1_plan.md`**: the Work bullet updates the frontmatter `description:` and `## Context`. It leaves the H1 `# Scope: On-demand status digest of autonomous runs (registry + log tail), no polling`, which then omits the branch reads the description now names. Consider updating it in the same bullet.
