### Task 10 — Let the docs command skip what the driver did

**Goal:** Make the engine session of a docs catalog run the driver started go straight to the docs loop, repeating neither the checklist check nor the screen.

**The contract with Task 11.** Task 11's watcher puts the sentence opening `THE RUN DRIVER STARTED THIS DOCS RUN` in the launch prompt after the driver hands off, and its test asserts that this command names that text in backticks. Spell it exactly so.

### Targets

- `plugin/commands/branch-start-docs-autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] In the command's `## Steps`, between steps 3 and 4, add the paragraph **A docs run the run driver started — after step 3.**: where the launch prompt itself carries `` `THE RUN DRIVER STARTED THIS DOCS RUN` ``, skip step 4 and the prompt-injection screen and go to step 5; without that text, run every step. Follow the form of the matching paragraph in `plugin/commands/branch-start-user-review-fix-autonomous.md`. Add nothing about how the driver works: the session does not act on it.
- [ ] Leave steps 1 to 3 as they are. The kill switch and the branch are still read by the session, and step 5's loop already starts at the first open entry.
- [ ] In `plugin/docs/AUTONOMOUS_FLOW.md` → `## The wiring table`, extend the row *Documentation entry point and its standalone loop*: on the opt-in script-driven path the run driver first walks `flows/docs_catalog_setup.graph.json` in `<scripts_dir>`, which checks that the checklist is there and runs the prompt-injection screen over it. The engine session then goes on at the first open entry and does the rest of the run.

**Verification:**

- Read the command from the top as a session whose prompt carries the text: it reaches step 5 without opening `prompt_injection_screen.md`. Read it again without the text: every step runs as before.
- `grep -rn "THE RUN DRIVER STARTED THIS DOCS RUN" plugin` finds the command file and no other.
