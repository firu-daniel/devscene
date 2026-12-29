### Task 17 — Plant a dev server and a tester for the suites

**Goal:** One test-support module gives the end-to-end suites a real small dev server, a scripted tester and a UI-test plan, so that no suite builds its own.

**Depends on:** Task 6's start, which runs `commands.devServer` with the port appended. Task 3's file names. Where Tasks 6 and 13 planted a server or a tester inside their own suites, those suites keep theirs.

**Where this task stops.** Task 18 puts these into the planted task run.

### Targets

- `devscene-flow-host/tests/fake_interactive_tests.py` (new)
- `devscene-flow-host/tests/test_fake_interactive_tests.py` (new)

**Work:**

- [ ] `plant_ui_test_plan(root, titles)`: the index with one open `Test` entry per title, and one detail file per test, in the form `plugin/agents/ui-tests-plan-writer.md` states.
- [ ] `plant_dev_server(root, how)`: a script for `commands.devServer` that writes each start, with its port and process id, to a file outside the repository. `how` is one of: answers, leaving a server behind as the shipped wrapper does; answers from the foreground; exits with an error; never answers; dies after its first answer. `starts()` lists the starts and `alive()` the servers still running.
- [ ] `tester_answers(...)`: what a tester writes and returns for one test: a pass with its index; a failure with findings of given titles, groups and layers; `blocked` with a cause; `blocker` with a line; and text that holds no return. The files and the return follow `plugin/agents/qa-tester.md` → `## Output contract`.
- [ ] A clean-up that ends every server a case started, however the case ended.
- [ ] A small suite over the module: each server kind behaves as named, and each return is valid against `plugin/schemas/qa-tester.return.json`.

**Verification:**

- After the suite no server it started is alive.
- The module opens with *"The rule this module exists to enforce"*.
