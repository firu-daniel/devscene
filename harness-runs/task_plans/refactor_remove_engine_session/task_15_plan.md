### Task 15 — Record the decision, and correct the architecture, authoring and verification documents

**Goal:** the project records why the engine session is gone, its maintainers' documents describe the tree without it, and the command-spelling check matches the watcher as it now is.

**Depends on:** every earlier task. What they did:

- The watcher starts only the run driver. `session_exec`, `engine_pipeline`, `launch_prompt` and the three `ENGINE_COMMAND_*` constants are gone, and `session_flags` in `spawn_engine` builds the shared session flags. A driver that answers a ledger entry instead of `done` is a failed run on every engine.
- The plugin's autonomous commands have one entry point, a person in a terminal. The binding `<gate_launcher>` and the user-review command's round-started paragraph are gone. The forks' subsection is `— the clarification reroute` in all four.
- `cli/templates/scripts/autonomous-watcher.sh` spells no slash command. The self-adopted `scripts/autonomous-watcher.sh` still does, until it is re-rendered after the merge.

### Targets

- `docs/flow-graph-walker.md`
- `ARCHITECTURE.md`
- `ROADMAP.md`
- `docs/instruction-files.md`
- `docs/converging-plan-reviews.md`
- `docs/development.md`
- `scripts/check-command-spelling.sh`

**Work:**

- [ ] `docs/flow-graph-walker.md`: a dated entry under its own heading at the end of §5, `**Decision 2026-12-25 (`refactor_remove_engine_session`).**`, giving each decision with its reason: no fallback and no setting (decided 2026-12-19); the flows typed in a terminal keep their session (decided 2026-12-19); a ledger entry in the driver's answer is a failed run (decided 2026-12-25); the analytics keep their engine session records. List what it supersedes, the previous entry's **What stays.** among it, and mark that paragraph the way the document marks others. No older dated entry loses text.
- [ ] `ARCHITECTURE.md`: §3's quotes and identifiers, §5's launch rows, its first-message row and the paragraph on it, its derivation command and the sentence on the driver's vector, and §7's first operation. The engine is now reached from the driver's executor and from the mention session of `remote-run.sh`. Re-run §5's derivation command and give every site it reaches a row or a disposition. `ROADMAP.md`: the script-driven row is done.
- [ ] `docs/instruction-files.md`: the autonomous forks serve a flow typed in a terminal; correct the text on the entry points, on the prompt the watcher builds, on the resume prompts and on who runs which step of a round. `docs/converging-plan-reviews.md`: in the closing paragraph the prose routing is what a terminal, supervised or semi-autonomous session follows. Its dated decisions keep their text.
- [ ] `scripts/check-command-spelling.sh`: drop every exemption of `cli/templates/scripts/autonomous-watcher.sh` and of `docs/watcher.md`'s table, whose lines are gone. Keep those of `scripts/autonomous-watcher.sh`, which the re-render after the merge drops together with their lines, and say so in the comment above them.
- [ ] `docs/development.md` §5, gate 6d: the same change to its list of carve-outs. §6's measurement record keeps its text.

**Deviations from plan:**

- `ARCHITECTURE.md` is corrected beyond the parts named above, because the same facts were stale there: §4's sentence on the watcher's binary; §5's exit row and its closing paragraph; §6's command bullet and sub-agent row; §7's diagram, seventh operation and paragraph on the two comments; and §9's requirement on the exit status. The run driver, not a session, now writes the pause, park and ledger signals.
- `ROADMAP.md`: the done row also leaves the index of outstanding work, whose later rows are renumbered, and two rows that spoke of it as future work are corrected.
- `bash -n scripts/check-command-spelling.sh` was refused by the permission mode. The claim rests on the shell parse check inside `bash scripts/typecheck.sh`, which parses the tracked shell files and reported 0 failed.

**Verification:**

- Check the exemption table by reading; gate 6d itself is graded at Run gates:
  - `bash -n scripts/check-command-spelling.sh` exits 0.
  - `grep -nE "'(cli/templates/scripts/autonomous-watcher\.sh|docs/watcher\.md)\|" scripts/check-command-spelling.sh` has no hits.
  - The text of each remaining entry is on exactly one line of the file it names.
  - `git grep -nE '(^|[^A-Za-z0-9_.}/:-])/branch-' -- cli/templates/scripts/autonomous-watcher.sh docs/watcher.md` has no hits.
- `git diff HEAD -- docs/flow-graph-walker.md` removes no line but the one that gains the superseded mark.
- Re-run the story index's three derivation entries: every file they list has a row in the register, and each `change` row's file no longer describes an engine session in a headless run.
- Every anchor this branch renamed or deleted is cited nowhere: grep the tree outside `harness-runs/` for `Two entry points, one engine`, `the headless clarification reroute`, `the park-and-yield clarification reroute`, `gate_launcher` and `A round the run driver started`. The hits left are the conventions document, dated entries, research, the self-adopted copies under `scripts/`, and the text that `cli/test/gate-launcher-entry-points.test.mjs` asserts is absent.
