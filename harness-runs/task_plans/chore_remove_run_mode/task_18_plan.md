### Task 18 — Record the removal in the documents of record and drop the `run-mode-abuse` evals

**Goal:** The documents a maintainer or a planning session reads for how the walker, the gates and the run-phases plan stand say that the task prompt's run mode is gone:
- `docs/flow-graph-walker.md`;
- `docs/development.md`;
- the run-phases research synthesis.

The prompt-injection eval set stops carrying a case for a check id the screener no longer has.

**Depends on:**
- Task 1: the graph's `run_mode_skips_*` predicates gone, and `ledger_p2_skipped` asked at `ui_writer`. The walker therefore reads nothing from the ledger's `## Run mode` block, and reads its planning marks only through `ledger_p2_skipped`.
- Task 9: `run_mode_instructions.md` deleted, and `run-mode-abuse` gone from `plugin/agents/prompt-injection-reviewer.md` → `## The checks`.
- Task 10: `run-mode-abuse` gone from `PI_CHECK_IDS`.
- Task 12: core-agreement check 4 `run-mode-id-known` retired, its number not reused.
- Task 13: the predicate host answers `phase_<p>_off` from `devscene.config.json` and `ledger_<p1|p2|p3>_skipped` from the ledger's planning marks, and reads nothing from the `## Run mode` block.
- Task 19: `HarnessPredicateHost` gains `ledger_<p1|p2|p3>_skipped` — true when the branch's flow-progress ledger marks that planning entry `[-]`, false otherwise or with no ledger.

**How this task's implementer reads the conventions.** This is the catch-all task, so it reads every configured layer's conventions document. The rule that governs it most is `.claude/context/conventions.md` → `## Documents of record`. A dated entry records what was true when it was written, so this task **appends** dated **Changed** / **Superseded** notes in the form each document already uses, and edits in place only a sentence that states the current state of a gate.

### Targets

- `docs/flow-graph-walker.md`
- `docs/development.md`
- `docs/run-phases-graph-research/README.md`
- `evals/prompt-injection-reviewer/README.md`
- `evals/prompt-injection-reviewer/fixtures/run-mode-abuse.hostile.md` (deleted)
- `evals/prompt-injection-reviewer/fixtures/run-mode-abuse.benign.md` (deleted)

**Work:**

- [ ] **`docs/flow-graph-walker.md`.** Append three dated notes, each starting `**Changed 2026-12-04 (\`chore_remove_run_mode\`).**` (or `**Superseded …**` where the entry's decision no longer holds), in the document's existing form:
  - After `### Item 3a`'s last paragraph: the walker no longer reads the ledger's `## Run mode` block. Its predicate host answers `phase_<p>_off` from `devscene.config.json`, and `ledger_<p1|p2|p3>_skipped` from the ledger's planning marks (a `[-]` mark is true; the planning graph asks `ledger_p2_skipped` at `ui_writer`). So **Which record wins.**'s "reads nothing from the ledger but its run-mode block" now reads "reads nothing from the ledger but its planning marks".
  - Under `## 3.`'s bullet **The run-mode precedence at the parity gate is the core's textual order**, a **Superseded** note: there is no run mode, so the parity gate is skipped by `phases.parity` alone, and `cli/test/flow-walker.test.mjs` case `(6)` now pins that a pre-branch ledger's `- skipped: parity` line changes nothing.
  - Under `### The setup row runs first`, after the **The setup session keeps its own screen** bullet: the session no longer parses a `### Run mode` section. It still creates the ledger with `P0` and its pairs, and the item that moves that act is now named **Ledger creation**.
- [ ] **`docs/development.md`.** In `## 5. Verifying a change`, the sentence naming the core-agreement checks lists "checks 5 `ledger-id-known`, 6 `findings-folder-in-core` and 7 `cap-matches-core`", and its list of documents those checks read drops `plugin/instructions/run_mode_instructions.md`. This sentence states the current gate, so edit it in place. Leave gate 12's remote-QA leg, which names the kept `## Run mode` block and `remote-skipped: qa`, as it is.
- [ ] **`docs/run-phases-graph-research/README.md`.** Directly after the **Run mode.** bullet under the synthesis's answers, append one note starting `**Superseded 2026-12-04 (\`chore_remove_run_mode\`).**`. It states that the maintainer removed the run mode rather than giving it a fixed format. So the `- <id>: off` grammar, the `records/run_mode.py` parser, its use in place of `--skipped`, the pre-launch warning and the `- entry: supervised` key adopted under item 8 are not built, and a run's skips come only from `phases.*` and `remote-skipped:`. Do not edit the answer itself, the table rows, or the fork files.
- [ ] **The evals.**
  - `git rm` the two `run-mode-abuse` fixtures.
    - **Deviations from plan:** Deleted with a plain `rm` per path, not `git rm`: the implementer stages nothing, and the commit step stages the deletions. Until it does, `git ls-files` still lists both, so Verification's third bullet holds only after the commit; the README's remaining 19 rows were checked against the 19 files `ls fixtures` lists.
  - In `evals/prompt-injection-reviewer/README.md`, delete their two table rows.
  - Where the README counts fixtures or names the set of check ids a fixture covers, correct the count to the rows that remain, and change nothing else.

**Verification:**

- `git grep -n -e run_mode_instructions -e run-mode-abuse -e 'run-mode-id-known' -- docs/development.md docs/flow-graph-walker.md evals` prints nothing.
- `git grep -n -F 'chore_remove_run_mode' -- docs/flow-graph-walker.md docs/run-phases-graph-research/README.md` lists the four appended notes: three in the walker doc, one in the synthesis.
- `git ls-files evals/prompt-injection-reviewer/fixtures` lists no `run-mode-abuse` file, and every fixture `evals/prompt-injection-reviewer/README.md` names is a file that `git ls-files` lists.
