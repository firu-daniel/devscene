### Task 10 — Hold a terminal run equal to a headless one

**Goal:** Prove that for the same checklist and the same agent answers, both ways of running it send the agents the same prompts and leave the same documents, ticks, records and commits.

**Depends on:** Task 9, whose `devscene-flow-walker run` and `returned` print `action: dispatch` with `node:`, `agent:`, `return_file:`, a delimited `prompt:` and a `then:` command, and end in `action: done`, `ask` or `stopped`.

### Targets

- `devscene-flow-host/tests/terminal_docs_run.py` (new)
- `devscene-flow-host/tests/docs_catalog_drive_run.py`
- `devscene-flow-host/tests/test_terminal_docs_agreement.py` (new)

**Work:**

- [ ] `terminal_docs_run.py`, a support module opening with *"The rule this module exists to enforce"*: a stand-in for the session. It calls the command's `main`, reads the printed action only through its documented grammar, plays each agent from the script a headless drive of `DocsCatalogRun` takes (its writes, then its return), writes the return to `return_file` in the framed form a real `Agent` result has, and issues the `then:` command. It answers a question only when the case says so, and it fails the case on an agent the script does not hold.
- [ ] `docs_catalog_drive_run.py`: expose what the stand-in needs, namely the scripted answers per agent, and one `outcome_of(run)` that gathers the prompts, the commits with their subjects, files and trees, the checklist, the registers, the review files, the run summary and the progress record. Machine paths are replaced by one token per root, so two planted runs can be compared. No existing case changes.
- [ ] `test_terminal_docs_agreement.py`: each case plants the same run twice, drives one through `devscene-run-driver --engine docs` and the other through the stand-in, and asserts that the two outcomes are equal, prompts and commit order included. The cases: two documents and the `INDEX`, all passing; a review that fails once; one that fails after three revisions and is committed with its needs-review line; a review that could not be made; a writer's `blocker`, which leaves the entry open; an entry with `existing:` documents; an agent that reports an untrusted instruction; the parity phase on, with gaps; and a configured end-of-run check whose fix changes a document.
- [ ] One case with an edited checklist in the working copy at the start: both routes screen it and commit it alone, under the same subject.
- [ ] A case that no agent session is started: the terminal drive runs with an agent CLI first on `PATH` that fails the case when it is called.

**Verification:**

- Every comparison covers the prompt texts, not only their number, and a case fails when one byte of one prompt differs.
- The end-of-run case asserts the `chore: Apply end-of-run fixes for feat_x` commit on both routes, after the run summary's.
- Expected endings are literals: the action, the subjects and the ticked boxes, beside the comparison itself, so two equal wrong outcomes do not pass.
