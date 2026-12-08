### Task 3 — Restate Override G's `C2g` / `C2m` bullet in Phase B's tick order

**Goal:** Override G's Phase C2 bullet states the generic `*g` / `*m` order that `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` → **Planning entries are coarse on purpose.** already states, and that the `Bg` / `Bm` bullet beside it states: `C2g` rides C2.3's commit, which lands only after the C2.2 meta-review's `PASS`; `C2m` follows alone.

**What is wrong today.** The bullet reads *"`C2g` — after **C2.3**'s commit … `C2m` — after the **C2.2** meta-review returns PASS"*. That is the order before Phase B settled it: it names `C2m`'s trigger as the meta `PASS`, which precedes C2.3's commit, so a reader could flip `C2m` ahead of `C2g`. The ledger must stay monotonic — `C2m` is never `[x]` while `C2g` is `[ ]`.

**Where this task stops.** One bullet of one plugin file. Keep every clause about a `PASS` carrying questions: it flips nothing until the answer re-dispatch returns, that return is read as C2.1's, and a question-free `PASS` from it is what flips `C2g` and then `C2m`. These belong to other tasks; do not edit their files:
- the core's Phase C2 sections: Task 2;
- `autonomous_pause_and_ledger.md`, which already states the generic order and is not changed.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G`, the bullet opening `` - `C2g` — ``

**Work:**

- [ ] Rewrite the `C2g` clause in the `Bg` clause's shape: after **C2.3**'s commit of the Phase C2 `skeptic-reviewer` index, which lands only after the **C2.2** `review-plan-reviewer` meta-review returns an `outcome` of `PASS` — the commit the core's `## Review questions — every one parks` makes before a park flips nothing — **or** when the reviewer returned a question-free `PASS` and wrote no file (no artifact commit behind it). Keep the sentences on a `PASS` carrying questions unchanged in meaning.
- [ ] Rewrite the `C2m` clause: after `C2g`, flipped alone, and never while `C2g` is `[ ]` — on the `FAIL` path once C2.3's commit has carried `C2g`, and on the question-free `PASS` path right after `C2g`, since C2.2 is never entered there. Keep *"a C2.1 `PASS` carrying questions does not flip it, and the answer re-dispatch's question-free `PASS` does"*.
- [ ] Add, as the `Bg` clause has, the script-driven sentence: on the opt-in script-driven path C2.3's commit itself carries `C2g` (`--flip C2g`, canonical-doc §1.6's ride-on form) and `C2m` is flipped alone (`${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Phase C2 — Adversarial skeptic review of the implemented branch`).
- [ ] Leave the `C2f` clause unchanged.

**Verification:**

- The bullet names no trigger for `C2m` that precedes `C2g`'s on either path.
- `grep -n -- '--flip C2g' plugin/instructions/plan_orchestration_instructions_autonomous.md` finds the new sentence.
- The `Bg` bullet and every other Override G bullet are byte-identical to before (`git diff` touches one bullet).
