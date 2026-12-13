### Task 3 — Give Phase D five entries in the canonical ledger document

**Goal:** Make `autonomous_pause_and_ledger.md` the one place that defines the task engine's five Phase D entries: their ids and text, what resolves each, who flips them and how, and what the completion check covers.

**Where this task stops.** It names no step's procedure. Task 4 changes the core's Phase D, Task 5 the task fork's overrides, and Task 6 the three shared step modules; each cites this document. Task 7 copies the template block into the flow host byte for byte. The user-review engine's template and its single `R5` keep their text.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] **The template** (`### 1.3 Templates`, the **Task engine** block). Replace the one `D.` line with these five, after `G.`:

  ```
  - [ ] Dd.     Docs phase resolved (docs committed, nothing to write, or failed with the cause logged)
  - [ ] Ds.     Branch statistics resolved (committed & pushed, or none written with the cause logged)
  - [ ] Do.     Improvement observations resolved (committed & pushed, none to write, or failed with the cause logged)
  - [ ] Dc.     Clarification digest resolved (committed & pushed, nothing to digest, or failed with the cause logged)
  - [ ] D.      Run complete (completion check passed; the Done summary follows)
  ```

- [ ] **What resolves them** (§1.2 and §1.3's marker list). The four entries before `D` are best-effort steps. Each is `[x]` once its step wrote its artifact, had nothing to write, or failed and logged why; none ever blocks the run, and a resume never retries a failed one. State this once, in §1.2, as the recorded outcomes those entries name. In §1.5, the rule against `[x]` over a phase that never ran stands; add one clause saying that a Phase D step that failed did run.
- [ ] **The `[-]` seeding** (§1.3).
  - `Dd` joins the `[-]`-eligible task-engine entries, reached by `phases.docs`. Item 4 of *"Which switch reaches which entry"* becomes `phases.docs` → `Dd` in the task-engine template, and nothing in the user-review one, whose docs phase has no entry of its own.
  - The safety-floor list's `D`/`R5` item becomes `Ds`, `Do`, `Dc` and `D`, the closing steps, and `R5`.
  - The sentence saying the docs phase has no ledger entry is limited to the user-review engine.
- [ ] **Who flips, and the form** (§1.5, §1.6). The orchestrator flips all five. On the script-driven path the run driver owns `Ds` and flips it. §1.6's two forms apply as written: a step that commits an artifact carries its tick on that commit with `--flip <id>`; a step that wrote nothing, whose commit was refused, or whose commits are the docs phase's own flips alone.
- [ ] **Resume and the completion check** (§1.7, §1.8). A session that enters Phase D starts at its first open entry and skips the resolved ones. In the task engine §1.8's check covers the four entries before `D` with every other one, and runs when `D` is the only open entry. Keep the predicate, the fail arm and the remedy as they are, and leave §1.7's **The Run gates entries.** paragraph alone.

**Verification:**

- The user-review template block is unchanged: `git diff` shows no edited line inside it.
- `grep -n -e "no ledger entry of its own" -e "statistics bookkeeping" plugin/instructions/autonomous_pause_and_ledger.md` shows no line that claims a task-engine Phase D step has no entry.
- Each new template line matches `^- \[ \] [A-Za-z0-9.]+\.\s`, the form every reader parses.
- Each rule above appears once; §1.5 and §1.8 point to §1.2 for what resolves a step.

**Deviations from plan:** The plan has §1.8's check run when `D` is the only open entry. Implemented as "the only **Phase D** entry still `[ ]`", because the fail arm, which the plan keeps, exists for an earlier entry left open, and the plan's wording would make it unreachable.
