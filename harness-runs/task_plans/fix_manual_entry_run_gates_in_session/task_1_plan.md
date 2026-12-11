### Task 1 — Bind `<gate_launcher>` by entry point in both autonomous implementation forks

**Goal:** When an autonomous engine is started by hand (the manual / interactive entry point), Phase G must run its Run gates in-session under the session's own settings, as the semi-autonomous flows already do. A watcher-launched (headless) run keeps issuing the main checkout's gate launcher. Today both autonomous implementation forks bind `<gate_launcher>` to the launcher unconditionally. In a hand-started session the launcher can only refuse: in a run copy it requires the per-run profile only the watcher records (`the run registry records no per-run profile for '<branch>'`), and in the main checkout it refuses the target outside job mode. G.1 escalates that refusal and forbids the run form, so the run never reaches Phase D.

**The decision this task carries out.** The task prompt offered two routes. This branch takes the first: the fork binding's value depends on the entry point. It does **not** make the launcher answer `in-session` when no `run_profile` is recorded. That would widen a trust check from "the record is present" to "absence is fine" (`harness-runs/lessons.md` → `## Trust checks`), and it would hide a real watcher-run fault behind an unsandboxed fallback. So this task touches no script, no core and no test.

**Where this task stops.** It edits exactly one table row in each of two fork files. Task 2 (layer `cli`) adds the source guard that holds these two rows to the contract below. This task writes no test. Task 3 (layer `general`) scopes the adopter-facing "Run gates never run unsandboxed" claim in `docs/cli.md`. This task touches no `docs/` file.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract — bindings`, the row opening `` | `<gate_launcher>` | ``.
- `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Mode contract — bindings`, the row opening `` | `<gate_launcher>` | ``.

**Work:**

- [ ] In `plugin/instructions/plan_orchestration_instructions_autonomous.md`, replace the whole `<gate_launcher>` row with exactly this one line (one table row, no line break inside it):

  ```
  | `<gate_launcher>` | **By entry point** — the two the engine command's `## Two entry points, one engine` names, told apart as this file's `<escalate>` reroute tells them apart. **Headless / watcher entry point:** `bash <MAIN_REPO>/<scripts_dir>/launch-sandboxed-gates.sh <repo_root> <gate_key>_round_<gate_round>` — `<MAIN_REPO>` and `<repo_root>` each spelled as the literal absolute path it resolves to, with no `$` anywhere in the command, as the commit and push wrapper calls are spelled: the profile's literal `allow` entry is the call's only grant from a run copy, and its excluded entry matches only that exact prefix. `<MAIN_REPO>` resolves per its `## Resolved values` row above. **Manual / interactive entry point:** `none` — this entry point runs under the session's own settings, in which `init` writes no sandbox block, so the run form's detached worker outlives its call there and the core's G.1 issues the run form directly. Never issue the launcher here, in the main checkout or in a run copy: it takes the gate sandbox's protected paths from the per-run profile the watcher records, and a hand-started session has none. A user whose own settings turn the sandbox on under Linux meets `docs/sandbox-verification.md` §5 F10 in this entry point too. |
  ```

  The headless arm's command and the sentences after it are the current row's value, unchanged. The manual arm's first sentence is the semi-autonomous forks' `none` wording, adapted from "this flow" to "this entry point". Do not cite either semi-autonomous fork by path: that would be a fork→fork citation outside `plugin/instructions/mode_contract.md` → `### Sanctioned cross-fork anchors`.
- [ ] In `plugin/instructions/user_review_fixes_instructions_autonomous.md`, replace its `<gate_launcher>` row with the **byte-identical** line above. Both forks carry the same block today, and `.claude/context/plugin.md` → `## Writing agent prose` requires a block several files carry to be copied byte-for-byte. The wording needs no per-fork edit: it names neither engine command, and this fork also has a `<MAIN_REPO>` row in its `## Resolved values` and an `<escalate>` / `<ask>` reroute that distinguishes the two entry points.

  **Contract that Task 2's suite asserts, which these rows must satisfy:**
  - the two rows are byte-identical;
  - each contains the marker `**Headless / watcher entry point:** ` followed by the backticked command `` `bash <MAIN_REPO>/<scripts_dir>/launch-sandboxed-gates.sh <repo_root> <gate_key>_round_<gate_round>` ``;
  - each then contains, after the headless marker, the marker `**Manual / interactive entry point:** ` immediately followed by `` `none` — ``;
  - the text after the manual marker never contains `launch-sandboxed-gates.sh`.

  Keep those marker strings exactly as written.

**Verification:**

- `diff` of the two rows, each taken with `grep -F '| `<gate_launcher>`'` on its file, prints nothing.
- `git grep -n -F 'launch-sandboxed-gates.sh' -- plugin/instructions` lists, in the two autonomous forks, only these rows and the prose they already had (no new launcher mention added elsewhere). The new manual arm names the launcher only in the words "Never issue the launcher here" and never by its file name.
- Re-run the story index's `## Scope register` derivation entries D1 and D3 (`git grep -c -F '<gate_launcher>' -- . ':!harness-runs'` and `git grep -c -F 'Manual / interactive' -- . ':!harness-runs'`). Every file either prints is ⊆ the register's rows.
- Read the core's `### G.1 Run the gates` step 2 against the new manual arm. On `none` it issues `bash <scripts_dir>/run-test-suite.sh <gate_key>_round_<gate_round>` and never reaches the launcher's no-stdout-line escalation. No core edit is needed, and none is made.
