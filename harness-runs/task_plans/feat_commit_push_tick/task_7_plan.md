### Task 7 — Align Override G, commit points 9/16/18 and the push sentences with the new commits

**Goal:** Bring the orchestration fork's commit-point list, its Override G and every "never escalated" push sentence into line with the new commits. A phase flip rides on its closing artifact commit where the fork spells that commit, and flips alone where it does not. A push now reports one of five `pushed:` values, and the sentences say which ones change nothing and which end the run elsewhere.

**Depends on:** Task 5 and Task 6.
- **Task 5's** §1.6 owns the two flip forms and the five `pushed:` values (`yes`, `no`, `failed`, `gone`, `refused`). This task cites §1.6 for them and restates neither.
- **Task 6's** planning fork owns the `P1`–`P3` ride-on calls, which commit points 9 and 16 point at.

Override G's `## Implementation` flips stay flip-alone here. Their closing commits are core commit points (`--unit review_plan_file`, the unit loop's last `--unit task` / `review_item`) that this fork does not spell, and the ride-on forms for them come with Phase A's commit nodes (task prompt, "Not this branch's").

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`: `<commit_call>`'s push bullet, Override G's flip paragraph, commit points 9, 16 and 18, and **Post-commit push.**
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`: its `<commit_call>` push bullet.
- `plugin/instructions/improvement_observations_instructions.md`: the `pushed: failed` sentence.
- `plugin/docs/AUTONOMOUS_FLOW.md`: the "Working-copy lifecycle" row.

**Work:**

- [ ] Both forks' `<commit_call>` bullet **The push is best-effort inside the wrapper.** Replace "`pushed: failed` is reported without undoing the commit, and is never escalated" with this: no `pushed:` value undoes the commit, and none is escalated. `refused` is the push guard's refusal, whose record fails the run through the watcher (§1.6). Keep the two bullets byte-identical to each other except where they already differ.
- [ ] Commit point 9 (ledger creation and flips): a phase flip rides on the commit that makes its last artifact durable, with `--flip <entry-id>`, where the flow spells that commit (the planning fork's Overrides 3, 4 and 6). Every other flip keeps the flip-alone `--artifact ledger-flip` call. Both are canonical in §1.6. The idempotency sentence covers both forms.
- [ ] Commit point 16 (plan-review rounds): the converged round's call carries `--flip P1`, per the planning fork's Override 6. "a refusal or failure is surfaced" names exits 1, 2 and 4. Commit point 18 (fix-plan rounds): name exit 4 in the same sentence only. Its `R1` flip stays flip-alone, because the user-review fix-plan fork's Overrides 3, 5 and 6 belong to that item (task prompt, "Not this branch's").
- [ ] Override G: in the paragraph introducing the Implementation flips ("each flip an edit of the ledger, then **one** call"), add one sentence. In this fork every Implementation entry is flipped alone, because its closing commit is a core commit point this fork does not spell, and §1.6's ride-on form reaches these entries when those commit points become nodes. Leave the entry bullets and the dispatch-additions paragraph unchanged.
- [ ] **Post-commit push.**: replace "a refused or failed push is never escalated" with the five-value sentence from the first bullet, citing §1.6. In `improvement_observations_instructions.md`, say that a `pushed:` value other than `yes` is surfaced but never blocks the D.2 Done summary. In `AUTONOMOUS_FLOW.md`'s "Working-copy lifecycle" row, add `restore-run-copy.sh`, run by the planning driver at the start of each drive.

**Verification:**

- `grep -rn 'never escalated' plugin/instructions/plan_orchestration_instructions_autonomous.md plugin/instructions/user_review_fixes_instructions_autonomous.md` shows each remaining hit naming the five `pushed:` values or §1.6, and no `pushed: failed … is never escalated` wording remains.
- `grep -n -- '--flip' plugin/instructions/plan_orchestration_instructions_autonomous.md` finds commit points 9 and 16.
- The headings `## Autonomous-fork commit points — the clean-tree invariant (single source of truth)`, `## Override G — pause/resume + flow-progress ledger (autonomous fork only)` and `### \`<commit_call>\` — the main checkout's wrapper, with \`--push\`` are byte-identical to before.

**Deviations from plan:**
- Commit point 18 names exits 1, 2 and 4 in its "a refusal or failure … is surfaced" sentence, identical to point 16's wording, reading "name exit 4 in the same sentence only" as "only that sentence changes" (no `--flip`).
- Commit point 16 also dropped "the `P1` flip" from its "land before …" list, since `P1` now rides on that commit rather than following it.
- The `never escalated` grep still hits commit points 5, 10 and 11 (`plan_orchestration_instructions_autonomous.md`); those sentences concern wrapper commit refusals (exit 2 / exit 1) of best-effort artifact commits, not pushes, lie outside this task's targets, and were left unchanged. No `pushed: failed … never escalated` wording remains in either fork.
