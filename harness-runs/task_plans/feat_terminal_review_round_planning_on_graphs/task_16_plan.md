### Task 16 — Free the flow host from the screen steps the session loses

**Goal:** Five modules of the flow host explain their rule by a numbered step of `plugin/instructions/prompt_injection_screen.md`. Task 26 removes those steps, because no session runs the screen any more. Make each module state its rule itself.

**Where this task stops.** It changes docstrings and comments only, no code and no text a person or an agent reads at run time.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/screen_calls.py`
- `devscene-flow-host/src/devscene_flow_host/host/screen_dispatch.py`
- `devscene-flow-host/src/devscene_flow_host/host/screen_record.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py`
- `devscene-flow-host/src/devscene_flow_host/records/worktree_status.py`
- `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py`
- `devscene-flow-host/tests/core_agreement.py`

**Work:**

- [ ] Each of the first five files names step 0, 3, 4 or 5 of the screen's document. Replace each with the rule in the module's own words: which outcome of a script call halts the screen, what the reviewer's reply file holds, which paths are committed after a re-screen, and where a `SAFE` pair is recorded. Where the module already says it, drop the citation alone.
- [ ] `ledger_creation.py` and `screen_record.py` cite §1.4 of `plugin/instructions/autonomous_pause_and_ledger.md` for the per-round create and re-seed, which Task 22 removes. State the rule there: when a ledger is written, when one is replaced, and what is carried over.
- [ ] `core_agreement.py`: the comment on `user_review_setup` says the graph moves the command's steps 4 and 5. Say instead that the command is the flow's entry and holds none of the graph's steps.
- [ ] The citations of `### The reviewer's dispatch block`, of §1.3's templates and of §1.8 stay: that text stays.

**Verification:**

- `git grep -nE "prompt_injection_screen\.md. step|step-0|§1\.4" -- devscene-flow-host/src devscene-flow-host/tests/core_agreement.py` has no hit.
- `git diff` shows no changed line outside docstrings and comments.
