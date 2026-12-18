### Task 11 — State the dispatch record, its commit and its disclosure as rules

**Goal:** Keep how an orchestrator writes, commits and discloses the additions it made, and move the activation list out of the file.

**Depends on:** Task 1 (the activation list and its closed-list sentence are in `docs/instruction-files.md` → `## 1. Who cites each shared module`), Task 2 (the reasons are in its section 6), Task 7 (which already edited `analyze.md`'s `<layer_names>` row) and Task 10 (the first half of this file).

**Where this task stops.** In `dispatch_discipline_instructions.md` it edits from `## The record — where an addition is written` to the end. In `analyze.md` it edits one sentence.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on. No heading changes. `## Activation` keeps its heading line with no body, because `docs/analyze.md` and `.claude/context/plugin.md` cite it.

### Targets

- `plugin/instructions/dispatch_discipline_instructions.md`
- `plugin/commands/analyze.md`

**Work:**

- [ ] **`## The record — where an addition is written`.** Cut the conflict argument and the two reasons for not using an index. The section then holds these two paragraphs and nothing else:
  - ``The record is `<state_dir>/dispatch_additions/<branch>.md` — **one file per branch, never shared.**``
  - ``**Write mechanics — absolute write, repo-relative commit.** Create or append with the file tool at the absolute path `$REPO_ROOT/<state_dir>/dispatch_additions/<branch>.md`: a bare `<state_dir>/…` path resolves against the main checkout and puts the file on that checkout's branch. The commit wrapper stages the repo-relative path itself.``

  Task 15 writes the second paragraph into the two sibling modules that carry it, with their own paths, so write it exactly as given.
- [ ] **`## The entry format` and `## Write point — once per phase, never per dispatch`.** Keep: one block per dispatch that carried an addition or returned a report; the three forms of the key, with the agent name and iteration always in it; the fenced block, byte-identical; a returned report forces a block, with the two `added:` values for it and `n/a`; `verbatim:` is a quotation. Then: write once at the end of each phase that owes a block and before its completion marker; a flow with no phases writes once at its terminal point; a phase that owes none writes nothing; read the file first and skip a key already there; never rewrite a block. Cut the explanations, the **honest limit** bullet and the test of when a block is finished.
- [ ] **`## Commit mechanics` and `## Push`.** Keep both commands, which flow uses which, the no-`$` rule, the exits, that exit 3 is normal for a re-entry that added nothing, and the revert duty on an exit 1, 2 or 4 over a tracked record, with the file tool because `git restore` and `git checkout` are refused. Reduce `## Push` to: use the form with `--push` in a flow that pushes its commits and the other in a flow that does not, and issue no separate push. Cut **Why it is issued here**.
- [ ] **`## Best-effort — never a gate`, `## The disclosure line`, `## Activation`.** Best-effort stays, in two sentences. The disclosure line keeps both literals byte-identical, that one of them is always printed, what `<N>` counts, and the exit code on the same line when the commit did not land. Remove the body of `## Activation`.
- [ ] **`plugin/commands/analyze.md`.** In **What governs the prompt beyond that block.**, cut the clause `: that file's activation list is closed and this command is not on it`. The sentence then ends after the path. Change nothing else in that file.

**Kept, and who needs it:**

| Kept text | Agent that goes wrong without it |
|---|---|
| The absolute write path, with its reason | An orchestrator in a run copy that writes the record onto another branch. |
| The key's three forms | An orchestrator whose second fix-loop dispatch takes the same key and is skipped as already recorded. |
| A returned report forces a block | An orchestrator sure its own prompt was clean, which drops the report. |
| Write before the phase's completion marker | An orchestrator whose resume skips the phase and loses the block. |
| The revert duty | An orchestrator that leaves the tree dirty and blocks the next pause. |
| Both disclosure literals | `devscene-run-report` parses the two forms, and an orchestrator must print one of them. |

**Verification:**

- The entry-format fence, both commands, the subject `chore: Log dispatch additions for <branch>` and both disclosure lines are byte-identical.
- `git grep -n -F -e 'dispatch_discipline_instructions.md' -- plugin` — every citing sentence is still true of the section it names. Correct one that is not, and record it under **Deviations from plan:**.
- Each removed reason is in `docs/instruction-files.md`, section 1 or 6.
