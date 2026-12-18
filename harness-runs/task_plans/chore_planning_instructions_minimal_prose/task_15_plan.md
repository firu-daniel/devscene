### Task 15 — Bring the orchestration core's Phases G and D and closing lists to the bar

**Goal:** Cut the run driver's behaviour, the reasons behind the wait rules, the repeated explanations in the Done summary's bullets, and list entries that restate a phase.

**Depends on:** Task 14, which owns Phase E, and Task 9, which already shortened the STOP entry, the cap entry and the binding bullet here and in the other cores; leave those three.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host devscene-run-report docs .claude`, ignoring dated records under `docs/*-research/`. The known copies are under **Targets**; a further plugin copy gets the same edit here too, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

**Literals that stay byte-identical:**

- Every heading; every fenced block; every heartbeat; G.1's step 1 and step 4 `Print` lines; `` `>= 5` `` under G.2.1; `` `MAX_GATE_ROUNDS = 5`. Increment``.
- G.0's three `grep` forms and its labels **Pending an answer.** and **Which Phase G answers G.0 consumes.**
- ``When `<gate_launcher>` is `none`, issue the run form``; in G.1, the names `Monitor` and `sleep`, which other files say it forbids.
- The two bullets and two sentences under **The `fixable: 0` park's routes.**; the sentence opening `A later park's question file names an earlier park`; **An answered park never buys a fresh cap.**, whose paragraph keeps naming `fixable: 0` and `G.2`.
- Every origin opening `Phase G`; in D.2, each quoted report wording; the `git rev-list` commands; the bullet opening `- Do NOT open a park's question or answer file`.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md`, from `## Phase G — Run gates` to the end
- **FC** `plugin/instructions/user_review_fixes_instructions_core.md` → `### D.2 Done summary`, for the blocks it shares with this file's
- `plugin/instructions/mode_contract.md` (one clause)

**Work:**

- [ ] **Phase G.**
  - Cut the paragraph opening `On the opt-in script-driven planning path`, and in G.1 the sentence opening `The one exception is the run driver's own wait`.
  - Opening: keep that this is the only place the two commands run over the whole tree, that you read one line and never the log, and the round cap. In the blockquote, keep the bindings, that the four test-fix paths are resolved again every round, and where other names resolve.
  - G.1: keep every step, branch and refusal. In the forbidden-waits bullet, keep the three prohibitions and cut reasons (a) to (c). In the uncapped-`--wait` bullet, keep that `pending` means call again and that STOP ends the wait but not the suite. Cut `The run is not a tool task, so no tool-level limit applies to it` with its citation.
  - G.5: cut the sentence comparing the cost of one round with fail-fast, and in the first sentence the comparison with other loops.
- [ ] **Phase D, opening and D.1.** Replace the driver paragraph, its two bullets and the sentence after them with ``Where this flow keeps a ledger and `Ds` is already resolved, skip D.1.`` In D.1, cut the second sentence of the first paragraph. Keep both outcome routes and that `not_written` never halts.
- [ ] **D.2 Done summary, in this file and in FC.** FC carries the opening, the QA bullet, the dispositioned bullet, the **Branch delivery** bullet and the hand-off sentences. Make every cut below in both, so the shared sentences read the same; FC keeps its own nouns (`fix item`, `this round`), its own `no_ui` arm, and the bullets only it has. Also cut its QA bullet's `This phase runs Phase E verbatim, so it inherits the arm …, and this bullet is where it lands.`
  - Opening: keep the rule on where a figure may come from, and that an unreachable figure is named and never omitted.
  - Parity, architecture, skeptic and QA bullets: keep every arm and its wording. State once, before them, `Never report one arm in another's words.`, and cut each bullet's own explanation of why its arms differ. In the QA bullet keep the `liveness unverified` and blocked-tests clauses, and how a re-entered session finds the blocked tests.
  - Dispositioned units: keep where the set comes from in each of the two arms, that an unaccounted session says so, and that no findings file is opened. Branch delivery: keep both commands, the plain form, the no-remote fallback with `say which base you used`, and how each push result is read. Cut the account of which script moves which ref.
  - Cut `This is a hand-off line, never a gate: …` from each bullet, stating once before the list `No bullet is a gate.`
- [ ] **`## Stop conditions`.** Delete the three entries for the A1.5.3, A2.3 and C2 loops: the entry opening `Any review loop hits `iteration >= 5`` covers them; check that it names the findings file. Then, in `mode_contract.md` → `## Binding vocabulary`, the `<escalate>` row, replace `carries 21 halt-and-report escalation sites` and `are counted among the 21 sites but` with wording that gives no count.
- [ ] **`## What you must NOT do`.** In the two E.2 exceptions, keep what may be read or written and its limit; cut why. In the Phase B bullet, end at `because Phase A "looked clean."`

**Not copies, so left alone:** FC's `## Phase G — Run gates` and `user_review_fixes_instructions.md` Phase 3 cite G.1 in their own words and repeat none of its reasons.

**Verification:**

- `git grep -n -F -e 'This is a hand-off line, never a gate' -e 'no shipped script ever fast-forwards the local' -e 'arms are **not** interchangeable' -e 'an absent bullet and an unreachable figure' -- plugin` prints nothing.
- Every literal listed above is still present, and no fenced line changed.
- Every stop the phases name still has an entry, or falls under a general one.
- `git grep -n -e 'script-driven planning path' -e 'driver paragraph' -- plugin/instructions/plan_orchestration_instructions_core.md` and `git grep -n -F -e '21 halt' -e '21 sites' -- plugin` print nothing.
