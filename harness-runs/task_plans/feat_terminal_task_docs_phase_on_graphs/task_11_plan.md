### Task 11 — Document the typed docs phase in the flow host's README

**Goal:** `devscene-flow-host/README.md` says how a typed task run takes its documentation phase, and no sentence in it still ends such a run at `G`.

**Depends on:** Tasks 1 to 6. **What to describe:**

- The docs-survey row is the last row of a typed task run. The drive goes to it from the gates in the same call, and hands over at the first open entry after `Dd`. With `phases.docs` off for the run it is passed over.
- `host/docs_row_state.py` keeps the survey's range, the target and the documents written so far between two calls.
- `host/docs_list_changes.py` and `host/docs_phase_changes.py` tell the user's changes from the run's by `HEAD` and the docs progress record. `host/terminal_docs_phase.py` asks before a step touches them, and has an edited task prompt screened before an agent goes out.
- An answer about the switched-off phase is archived once it was acted on.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A task run typed in a terminal.**: the row, the hand-over, the row's state, the answers, the edited prompt and the user's changes. Extend the bullets that hold for the gates instead of repeating them.
- [ ] `## The layers`: the new modules in the `host` row.
- [ ] `## What it is`, **The run driver.** and the paragraphs on the docs phase: how far `run` and `returned` drive, and that a headless drive asks about no file of the user's.
- [ ] `## The command line`: the entry a finished typed task run names.

**Verification:**

- Each path and symbol the README names exists.
- `git grep -nE "until .*G|after .G." -- devscene-flow-host/README.md` finds no sentence that ends a typed task run at the gates.
- What the README says of a docs catalog run and of a user-review round's docs phase keeps its text.
