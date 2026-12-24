### Task 9 — Move the suites that pin plugin text to the text that remains

**Goal:** the source guards over the plugin's instructions check the text as Tasks 5 to 8 left it. A check goes only where what it covered is gone.

**Depends on:** Task 7, which

- removed the binding `<gate_launcher>` from both cores, the mode contract and all four forks, so that G.1's step 2 issues `bash <scripts_dir>/run-test-suite.sh <gate_key>_round_<gate_round>` directly;
- renamed the fixes fork's subsection to ``### `<escalate>` / `<ask>` — the clarification reroute``, and kept the task fork's ``### `<escalate>` — the clarification reroute``.

### Targets

- `cli/test/gate-launcher-entry-points.test.mjs`
- `cli/test/run-gates-park-answer.test.mjs`

**Work:**

- [ ] `gate-launcher-entry-points.test.mjs`: the rule left to hold is that no session's instructions issue the gate launcher. Read the two cores, the mode contract and the four forks by name, and assert that none carries `<gate_launcher>` or `launch-sandboxed-gates.sh`, and that `### G.1 Run the gates` issues the run form. Keep a case that feeds the checker a violating text held as data. The two cases about entry points and the semi-autonomous `none` go with the binding. Rewrite the header to the new rule. The suite reads seven fixed files, not a tree, so it owes no `treeGuards` entry.
- [ ] `run-gates-park-answer.test.mjs`: read the fixes fork's section under its new heading in cases (c) and (g). Every pinned literal stays as it is.

**Verification:**

- Both suites pass.
- Each literal the two suites pin is still checked, except the launcher's command and its two entry-point markers.
