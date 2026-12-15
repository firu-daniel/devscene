### Task 2 — Say in the digest directory's README who writes a block and what it holds

**Goal:** Correct the README `init` writes into an adopter's `clarification_digests/` directory, which says only the run's orchestrator writes a block and describes only that orchestrator's format.

**The two writers.** With the run driver on (`execution.scriptDrivenPlanning`), the driver writes the delivery run's blocks: each holds the question file and the answer file word for word, with only this machine's paths rewritten. Where an engine session runs the step — without the driver, when it finds the step still open, and in a hands-on-review round — the session writes them: it summarises the question, quotes the ruling, and adds what the ruling settles beyond the branch. One file can hold both kinds.

**Where this task stops.** The formats themselves belong to `plugin/instructions/clarification_digest_instructions.md`, Task 3's file. The copy at `harness-runs/clarification_digests/README.md` is re-rendered after the merge.

### Targets

- `cli/templates/state-dir/clarification_digests/README.md`

**Work:**

- [ ] **First paragraph.** A block holds what was asked and the operator's ruling in the words it was given. What the ruling settles beyond the questions is in an engine session's blocks only. The append-only and key sentences stay.
- [ ] **Second paragraph.** Each block is written at the end of the run, by the run driver where it runs the step and by the run's orchestrator otherwise, with the difference between the two formats in one sentence each. Point to `${CLAUDE_PLUGIN_ROOT}/instructions/clarification_digest_instructions.md` as the policy, as the sibling `improvement_observations/README.md` points to its own.

**Verification:**

- `git grep -n "written by the run's own orchestrator at the end of the run" -- cli/templates/state-dir/clarification_digests` prints nothing.
- The paragraphs on an absent file and on editing a recorded ruling are unchanged in `git diff`.
