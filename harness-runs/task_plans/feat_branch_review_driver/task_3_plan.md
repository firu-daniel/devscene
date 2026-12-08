### Task 3 — Settle the `Bg` / `Bm` tick order and an absent per-task findings root

**Goal:** Two documents say different things about when `Bg` and `Bm` tick, and this task makes them agree.
- `plan_orchestration_instructions_autonomous.md` → `## Override G` flips `Bg` after B.3's commit and `Bm` after B.2's `PASS`. B.2 runs first, so read literally `Bm` would flip before `Bg`, out of ledger order.
- `autonomous_pause_and_ledger.md` §1.3 says *"A meta FAIL regenerates the review (a new commit; `*g` stays `[x]`)"*. That describes a commit and a tick before the meta-review, which neither the core nor the run driver makes.

The order settled for this branch: B.2's meta-review loop runs before any review commit, so neither `Bg` nor `Bm` is `[x]` while it runs. After its `PASS`, B.3's commit lands and `Bg` flips — on the driver path riding that commit through `--flip Bg`. Then `Bm` flips alone. The task also makes `branch-reviewer` read an absent `per_task_findings_root` as it reads an empty one. With per-unit review off, B.1 passes `<state_dir>/task_plan_point_reviews/<branch>_task_plan/`, which never exists on this engine.

**Where this task stops.** It edits three documents' sentences, no code. Three things belong to other tasks: the core's Phase B / C driver-path notes are Task 2's; the driver's commit with `--flip Bg` is Task 7's (`host/entry_loop.py` → `commit_review`); the `Bm` flip is Task 7's `flip_meta_entry`. The `C2g` / `C2m` / `C2f` bullet of `## Override G` stays as it is: Phase C2 is its own item, which copies this order. The review-question park literals in the autonomous fork stay byte-identical. A word added to `branch-reviewer.md` is paid for by the behaviour it adds, `.claude/context/plugin.md` → **An agent's growth is paid for by behaviour.**

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G` → the `Bg` / `Bm` bullet
- `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` → **Planning entries are coarse on purpose.** (the `*g stays [x]` sentence)
- `plugin/agents/branch-reviewer.md` → *"The `per_task_findings_root` may legitimately be empty"*

**Work:**

- [ ] `## Override G`, the `Bg` / `Bm` bullet. State the order: `Bg` after **B.3**'s commit, which comes after B.2's `PASS`; `Bm` after `Bg`, flipped alone. Keep the existing clause *"the commit the core's `## Review questions — every one parks` makes before a park flips nothing"* verbatim. Add one sentence: on the opt-in script-driven path B.3's commit itself carries `Bg` (`--flip Bg`, §1.6's ride-on form) and `Bm` is flipped alone, citing the core's `## Phase B` note by heading.
- [ ] §1.3, the sentence *"A meta FAIL regenerates the review (a new commit; `*g` stays `[x]`) and re-runs the meta; …"*. Replace its first clause with: a meta-review `FAIL` re-dispatches the writer before any review commit, so neither `*g` nor `*m` is `[x]` while the meta-review loop runs, and both flip after its `PASS`, `*g` first with the review's commit. Keep the rest of the sentence (*"the ledger tracks convergence, not the iteration count (the existing `>= 5` caps own that)"*).
- [ ] `branch-reviewer.md`: *"may legitimately be empty when per-unit review was off"* becomes *"may legitimately be empty, or absent, when per-unit review was off"*. Change nothing else in the file.

**Verification:**

- `grep -n "stays \`\[x\]\`" plugin/instructions/autonomous_pause_and_ledger.md` finds nothing.
- The `Bg` / `Bm` bullet names `Bg` before `Bm` in time, and nothing in `## Override G` licenses a `Bm` flip while `Bg` is `[ ]`.
- `git diff` on the autonomous fork touches only the `Bg` / `Bm` bullet. Its `<park_answer_lookup>` row, **A review question.** and the `C2*` bullet are unchanged.
