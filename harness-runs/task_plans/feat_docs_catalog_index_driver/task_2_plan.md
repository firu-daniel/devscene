### Task 2 — Remove the docs run's hand-off to an engine session from the watcher

**Goal:** On a docs run the driver takes, the watcher never launches an engine session: `next: done` ends the launch, and any other `next:` line is a failed drive. The prompt text that served the hand-off is gone.

**Depends on:** Task 1, which edits the same two files (the classification of a finished checklist).

**The contract with the driver.** From Task 9 on, `devscene-run-driver --engine docs` answers one of: exit `0` with `consumed:…` then `next: done`, once every box is ticked and every configured end-of-run check passed; exit `3` with `stopped: <kind>`; exit `2` for a fault. It never answers `next: checklist` again.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh` — the header, `spawn_engine`'s docs prompts, `planning_driver_ready`, `planning_driver_run`.
- `cli/test/watcher-planning-driver.test.mjs` — the docs run's cases, constants and header.

**Work:**

- [ ] `spawn_engine`: remove the `docs` branch's `handoff_prompt` with its `THE RUN DRIVER STARTED THIS DOCS RUN` sentence, and the comment naming it. `launch_prompt` for `docs` stays byte for byte as it is, with and without the pause clause, since a run with the key or `phases.docs` off still uses it.
- [ ] `planning_driver_run`: with `engine` `docs`, a well-formed hand-off whose entry is not `done` is not a hand-off: it takes the existing failed-drive route, one log line and return `2`, with no pair archived and no session. The other engines' grammar is unchanged.
- [ ] `planning_driver_ready`: the `docs` arm needs `.claude-plugin/plugin.json`, `instructions/prompt_injection_screen.md` and `instructions/docs_orchestration_instructions_autonomous.md`, which the driver cuts its prompts from, in place of `commands/branch-start-docs-autonomous.md`, which only the removed session read. A missing one still turns the driver off, with today's reason line.
- [ ] Update the header (**THE SEQUENCE**, **THE DRIVER'S ARGV**, **READY only when**) and `planning_driver_run`'s comment: a docs run's driver writes every entry, the `INDEX` included, runs the end-of-run checks and hands off only at `done`. Leave no mention of a `checklist` hand-off or of the removed literal.
- [ ] Tests: `DOCS_HANDOFF` becomes `next: done`, and the stub driver's `files` tick the checklist where a case ends `completed`. Every docs case, local and job, asserts no `engine` call. Add `next: checklist` on a docs run: `failed`, no session, nothing archived. `DOCS_FILES` follows the readiness list. Delete `DOCS_STARTED`, `DOCS_HANDOFF_CLAUSE`, the case *"the docs-run-started literal is the one the docs command reads"* and the case whose session leaves an entry open; the resume after `stopped: unfinished` covers the last. Bring the suite header in line.

**Deviations from plan:** "Nothing archived" on `next: checklist` holds for `planning_driver_run`. `classify_run_exit` still archives every pair answered before launch on any non-pause exit, as it does for every failed drive of any engine. The test therefore has the driver leave a lone `answer_1.md` during the drive and name it as consumed, so it shows that the watcher does not archive it.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes.
- `git grep -n "THE RUN DRIVER STARTED THIS DOCS RUN" -- cli` prints nothing.
- The cases for the key off, for `phases.docs` off and for each missing plugin file still see one engine session with the launch prompt byte for byte.
- A docs run answered from a park, and a job resumed with `pause`, each call the driver again and complete with no session.
