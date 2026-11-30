### Task 5 — Park each question once, heading then detail, and hold the stop lines end to end

**Goal:** Two outcomes. First, a writer's question park carries each question's text once: the item's first line as the `## Q<k> — …` heading, and only the lines after it as the section's body (finding 1). Second, the driver's end-to-end suite proves the stop line Tasks 3 and 4 built: a drive that delivered an answered pair and then paused prints `stopped: pause` then `consumed: <i>`, and a drive whose writer never returned prints the one-line stop.

**Depends on:** Task 2 and Task 4.

- **Task 2** made each writer's `questions` item open with one short line stating the decision needed, the self-contained detail on the lines after it. The item is still one string. This task renders that shape. An item written the old way, as one line, renders as a heading with no body, so nothing repeats.
- **Task 4** made `devscene-planning-driver`'s exit-`3` stdout `stopped: <kind>\n`, followed, only when `PlanningOutcome.consumed` (Task 3: the pairs appended to a writer dispatch whose result the walk took) is non-empty, by `consumed:` + ` <i>` per index + `\n`. This task asserts that contract through `main`. It changes no source behind it.

**Where this layer stops.** The watcher's reading of the second line is **Task 1's**, already landed. This task owns `tests/test_planning_driver_control.py` whole: the existing questions-park assertions that change with the rendering, and the two new stop cases. No other task edits that file.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_exits.py` — `QUESTION_SECTION`, `_ask` and the module docstring.
- `devscene-flow-host/tests/test_run_exits.py` — the ask-park cases.
- `devscene-flow-host/tests/test_planning_driver_control.py` — the questions-park assertions and two new stop cases.

**Work:**

- [ ] `run_exits.py` → `_ask`. For each item, split `_text(raw)` at its first `\n`. The heading is the first line, as today. The body is the rest with leading blank lines removed and its trailing newline normalised. Render the section as `## Q{k} — {first}\n\n{rest}\n\n` when the rest is non-empty, and as `## Q{k} — {first}\n\n` when it is empty. Keep each template a module-level `Final`, replacing `QUESTION_SECTION` with a heading template and a body template, and never write the item's first line twice. Leave `QUESTIONS_NOT_CAPTURED`, `QUESTIONS_TITLE`, the escalation and refused parks, and `CONTINUE_SECTION` unchanged.
- [ ] `run_exits.py` module docstring: add to *"The rule:"* that an ask park renders each `questions` item's first line as its `## Q<k>` heading and only the lines after it as the body. Name this as the one departure from the retired `pd_ask_park`, which wrote the whole item, first line included, under the heading. The task prompt's finding 1 authorises that departure (`harness-runs/lessons.md` → *"A port keeps every output the original produced … a divergence the task prompt must name"*).
- [ ] `test_run_exits.py` → `test_an_ask_parks_one_q_section_per_returned_question`: rewrite the expected file text as literals.
  - The two-line item `"Which storage key does the feature use?\nThe feature persists one value across launches."` renders `## Q1 — Which storage key does the feature use?\n\nThe feature persists one value across launches.\n\n`.
  - The one-line item `"Should the value be cleared on sign-out?"` renders `## Q2 — Should the value be cleared on sign-out?\n\n` and no body.

  Add a case for an item whose detail follows a blank line (`"Decision line\n\nDetail line"` → `## Q1 — Decision line\n\nDetail line\n\n`). Leave `test_an_ask_with_no_return_document_parks_the_not_captured_body` unchanged.
- [ ] `test_planning_driver_control.py` → `test_questions_park_one_section_per_item_and_the_answer_resumes_the_saved_walk`: replace the two `in question` body assertions with the new rendering. Q1's heading is followed by `The feature persists one value across launches.` and not by its own first line again. Q2's heading is followed directly by nothing but the section break. Keep the `## Q` heading-list assertion, the `stopped: park\n` line, the hand-off `consumed: 1\n` line and the rest of the case unchanged.
- [ ] `test_planning_driver_control.py`, two new cases built with this file's `_fixture`, `_write` and `_drive`:
  - **(a) A delivered pair, then a pause.** A top-level writer pair 1 (question opening `Raised by: task-plan-writer`). The writer's step touches `devscene/PAUSE`, as `test_a_pause_raised_while_a_set_runs_lets_it_commit_then_the_next_drive_revises` plants a touch. Assert `(drive.status, drive.stdout) == (3, "stopped: pause\nconsumed: 1\n")`, that the writer's prompt carries the answer between the untrusted-data markers, and that `answer_1.md` is still on disk. The driver never archives.
  - **(b) A pair appended to a writer that never returned.** The same pair, the writer's every attempt returning a document failing its schema. Assert stdout is the single line of the stop it ends in, with no `consumed:` line.

  Extend the module docstring's rule with *"a stop prints the answered pairs a writer was delivered on a second `consumed:` line, and only those"*.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_exits.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_driver_control.py` each pass, from the repository root, as plain foreground commands.
- New case (b) proves the story index's first `Top risks:` entry end to end: an answer appended to a writer that never returned is never reported, so the watcher never archives it unread.
- Every expected string in the changed and new assertions is written out as a literal from this file's rule. None is built from `QUESTION_SECTION`'s replacements or from the code under test (`.claude/context/devscene-flow-host.md` → *"Every expected value is a literal written from the rules"*).
