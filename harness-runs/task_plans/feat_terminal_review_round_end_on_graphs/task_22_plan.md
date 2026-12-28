### Task 22 — Say in the plugin's flow documents who ends a round

**Goal:** The two flow documents say that the flow host runs a user-review round typed in a terminal to its end, and that the interactive tests are the one part its session orchestrates.

**Depends on:** Tasks 18 to 21, which changed the instruction files these documents describe: the digest's module and the ledger document's completion check are gone, the round's fork covers the interactive tests alone, and the session shows the round's section and its own report at the end.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`, the wiring table: the rows on `flow-walker.sh`, the unattended hands-on-review entry point, the fix-implementation core and its forks, the clarification digest and the run summary. The digest and the summary are the flow host's on every route, and no Override activates either.
- [ ] `AUTONOMOUS_FLOW.md`, the body: the closing phase, the parks outside the ask-vs-assume policy, the resume paragraph and `## Clarification digest`, wherever a typed round's session writes, checks or flips something after the observations.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the same facts where it says who does what in a flow started from a terminal.

**Verification:**

- `git grep -nE "clarification_digest_instructions|Override [JKLM][^A-Za-z]" -- plugin`: no hit.
- No sentence says that a typed round gets end-of-run checks.
- Each cited heading exists in the file it is cited from.

**Deviations from plan:**

- `AUTONOMOUS_FLOW_WHITEBOARD.md` also counts the files under `plugin/instructions/`. Task 20 removed one, so the counts went down by one.
- `claude plugin validate --strict plugin`, which the plugin conventions name as the manifest gate, was refused by the permission mode and did not run. That the manifests still hold rests on the diff, which touches only two files under `plugin/docs/`.
