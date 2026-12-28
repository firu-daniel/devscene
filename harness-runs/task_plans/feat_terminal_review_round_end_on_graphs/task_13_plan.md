### Task 13 — Let the flow host own the digest's form and the completion check

**Goal:** No module or test of the flow host names an instruction file for the digest's form or for the completion check, so that Tasks 20 and 21 can take both out of the plugin.

**What is there.** After this story no session writes a digest or makes the check; the flow host does both on every route.

- `plugin/instructions/clarification_digest_instructions.md` is cited as the owner of the digest's form by `host/clarification_digest.py`, `records/digest_keys.py` and four test modules.
- `tests/core_agreement.py` → `CORE_FOR_FLOW` maps both digest flows to that file and reads it, so a missing file fails the check. It maps the two completion flows to two fork files that hold nothing of those graphs.
- `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.8` is cited as the owner of the predicate by `host/completion_check.py` and of the remedy by `host/run_complete_park.py`.
- That document's `### 1.2` and `### 1.3` stay: they name the ledger entry of each of the four flows and what resolves it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/clarification_digest.py`, `devscene-flow-host/src/devscene_flow_host/records/digest_keys.py`
- `devscene-flow-host/src/devscene_flow_host/host/completion_check.py`, `devscene-flow-host/src/devscene_flow_host/host/run_complete_park.py`
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_clarification_digest.py`, `devscene-flow-host/tests/test_digest_keys.py`, `devscene-flow-host/tests/test_user_review_digest_drive.py`, `devscene-flow-host/tests/test_user_review_digest_interruptions.py`

**Work:**

- [ ] The docstrings of the first four modules state their rule as their own: the block's form and the three absent-answer literals; the key's form; the check's predicate; the four dispositions of the park. No behaviour and no template changes.
- [ ] `digest_keys.py` still reads a key with text after the number, since committed digests hold such blocks. Say that and no more.
- [ ] `CORE_FOR_FLOW` maps the two digest flows and the two completion flows to `plugin/instructions/autonomous_pause_and_ledger.md`. The module docstring needs no other change.
- [ ] The four test docstrings name the module that owns the form.

**Verification:**

- `git grep -nE "clarification_digest_instructions|1\.8" -- devscene-flow-host/src devscene-flow-host/tests`: no hit.
- The edited test files pass with their cases unchanged.

**Deviations from plan:**

- The new `CORE_FOR_FLOW` values are checked by `devscene-flow-host/tests/test_core_agreement.py`, which this task does not edit, so it was not run here: deferred to the Run gates phase. Until then the four rows rest on reading `core_agreement_violations`.
- `host/clarification_digest.py`'s "Deliberately not covered" item on an unclosed BEGIN line no longer names a session as its writer, since no session writes a digest after this story.
