### Task 5 — Reword the developer docs' round-ending statements to best effort

**Goal:** Reword every developer-doc statement this branch owns about what ending a Run gates round does, so that each says it is best effort and none promises that the round's processes end.

**Depends on:** Tasks 1–4, whose wording these documents describe: the launcher's `ENDING A ROUND` (Task 1), the Phase G driver paragraph (Task 2), `host/gate_round.py`'s docstring and its `signal_group` keyword (Task 3), and the README (Task 4). This catch-all task ships last because it documents what the layers above already say. It changes no code.

**The story-wide rule this task acts on.** This rule was decided by the owner on 2026-12-10. Ending a Run gates round is best effort on every arm: the driver's STOP, kill-switch and PAUSE path, the Linux `bwrap` arm and the macOS Seatbelt arm alike. A round that could not be ended, or whose end could not be confirmed, is narrated, and the halt goes ahead. Nothing fails, parks or blocks a resume on it, because the next launch reuses a finished verdict, joins a live round or starts a dead one. Nothing detects a process by its environment, and nothing sweeps. The Linux PID namespace (`bwrap --unshare-all --die-with-parent`) stays: the kernel ends it, so a sentence stating that mechanism is not rewritten. Only a claim that *depends on* that end is in scope. The macOS gap stays `docs/sandbox-record.md` residual 13. A document of record states a decision with its date, so add the new decision beside the old ones rather than erasing them.

**How this task's implementer reads the conventions.** This is the `general` layer, so read `.claude/context/conventions.md` → `## Documents of record`. A measured fact keeps its command and message, and the earlier decision dates in row G stay.

### Targets

- `docs/flow-graph-walker.md` — row G: the **What ends the round, case by case** bullet, the **Changed 2026-12-10 (`feat_macos_run_gates_sandbox`).** paragraph, and the **Not yet run.** paragraph.
- `docs/watcher.md` — the `launch-sandboxed-gates.sh` row of the scripts table.
- `docs/sandbox-record.md` — `## 6. The residuals`, residual 13, the **On macOS** bullet beginning "there is no PID namespace and no `--die-with-parent`".

**Work:**

- [ ] `docs/flow-graph-walker.md` → **What ends the round, case by case**: retitle it, for example **What tries to end the round, case by case**. Add *"made best effort on every arm 2026-12-10 (`chore_run_gates_round_end_best_effort`)"* to its decision dates. Reword it so that STOP, the kill switch and PAUSE each **try to** end the round's process group, *so the machine is freed where the attempt lands*. Add the narrate-and-halt rule: a round not ended or not confirmed is narrated, and the halt goes ahead with nothing failing, parking or blocking a resume. In the `_end_round` sentence, mention the injectable `signal_group` beside the process-table read, and keep its **Reason:** text.
- [ ] `docs/flow-graph-walker.md` → **Changed 2026-12-10** and **Not yet run.**: change *"so `_end_round` ends a macOS round on STOP, the kill switch or PAUSE as on Linux"* to say that it *tries to* end one there as on Linux, with residual 13 for what it cannot reach. Change the owed hand check *"a PAUSE mid-round that ends the round's process group"* to one whose observation is the driver's narration line for the attempt.
- [ ] `docs/watcher.md` → `launch-sandboxed-gates.sh` row: change *"the run driver ends the round's process group itself"* to *"the run driver tries to end the round's process group itself, best effort"*, keeping its two citations.
- [ ] `docs/sandbox-record.md` → residual 13, the macOS bullet: change the lead clause *"the round ends through `TERM` to the supervisor's process group, whose worker takes it itself"* to say that the driver **tries to** end the round through that `TERM`. Keep the rest of the bullet, including the existing *"Ending a round is best effort by design on this arm (owner decision, 2026-12-10) …"* sentence and the `bwrap` namespace clause.

**Verification:**

- Re-run the story index's scope-register derivation entries A and B, both from the checkout root. Every hit is either a row the register disposes of as `no-change`, or a line on which the matched sentence now says *tries to* / *best effort*. No hit should fall outside the register's rows.
  - Entry A: `git grep -nE "(end|ends|ended|ending) (the|a|a macOS) round|round's process group|ENDING A ROUND" -- '*.md' ':!harness-runs/**' ':!examples/**'`
  - Entry B: `git grep -nE "round ends through|machine is freed|free the machine|Stops the worker's process group" -- '*.md' ':!harness-runs/**' ':!examples/**'`
- `grep -c '2026-12-01' docs/flow-graph-walker.md` and `grep -c '2026-12-09' docs/flow-graph-walker.md` are no lower than before the edit, so the earlier decision dates survive.
- `git diff --stat` touches only the three target documents.
