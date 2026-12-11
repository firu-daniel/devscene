### Task 3 — State Phase G's new driver path in the core's driver paragraph and in `AUTONOMOUS_FLOW.md`

**Goal:** Rewrite the core's Phase G driver paragraph so it states what the run driver now runs: G.0, G.1, G.2, G.3, the `fixable: 0` park and its answer mode, and the re-run after a no-code answer. It also states the hand-offs that remain. Bring the two `AUTONOMOUS_FLOW.md` routing rows into line by citing that paragraph.

**Where this layer stops.** Prose only. G.0–G.5 themselves do not change: the driver ports them, and Task 11 holds the driver's copies of G.2's blocks to them. State the new behaviour once, in the driver paragraph, and have `AUTONOMOUS_FLOW.md` cite it rather than re-walk it (`harness-runs/lessons.md` → *"State a new behaviour once, in the section that decides it"*). No adopter value is a literal here: write `<scripts_dir>`, `<repo_root>`, `<gate_key>` and the Setup placeholders.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` — `## Phase G — Run gates`, the paragraph opening *"On the opt-in script-driven planning path the run driver, `devscene-run-driver`, walks `<scripts_dir>/flows/task_run_gates.graph.json`"*.
- `plugin/docs/AUTONOMOUS_FLOW.md` — the planning-loop routing row and the Run gates phase row.

**Work:**

- [ ] **Keep** the paragraph's sentences on G.0's derivation, the launcher call, the lane wait, the step-1 and step-4 lines, the `pass` tick and push, the best-effort round end, a detached round surviving a failure, and the launcher-refusal park.
- [ ] **Replace** the hand-off sentence (*"It hands the engine session off at `G` on `fail`, … and on a G.0 arm that resumes at G.2 or G.4; …"*) with the new routes, in G's order:
  - **On `fail` below `MAX_GATE_ROUNDS`,** the driver runs G.2 itself. One headless `test-fix-plan-writer` session gets G.2's prompt, `Earlier logs:` included, and the `Park answer:` clause only in answer mode. Then `architecture-reviewer` gets the architecture gate's block, its `<test_fix_review_index>` the next free index. A gate `FAIL` re-dispatches the writer with the revision sentence, under the gate's `>= 5` cap counted within one drive.
  - Before the first writer dispatch of a round, the driver removes a `<test_fix_plan_path>` and a `<test_fix_findings_dir>` that git does not track.
  - G.3's call follows with no `--flip`, then a push.
  - **After the push,** the committed index decides:
    - `[ ]` entries hand the engine session off at `G`, whose G.0 takes the `fix` arm to G.4;
    - no entry with a `Park answer consumed:` line is G.5's re-run of the next round's G.1 on the driver;
    - no entry and no such line is the `fixable: 0` park.
  - **G.0's `answer` arm** is now the driver's: answer mode re-dispatches the writer with every pair the lookup yields for the index, and a commit that lands consumes those pairs.
  - **The driver still hands off at `G`** on a `fail` at `MAX_GATE_ROUNDS`, where the session's G.1 escalates; on `in-session`; and on G.0's `fix` arm.
- [ ] **One sentence on the parks:**
  - Every G.2 escalation, and the `fixable: 0` park, is raised by the driver, so the watcher relaunches the driver once it is answered. Each is titled with G.2's origin, `Phase G test-fix-plan-writer` or `Phase G architecture-reviewer gate`, and carries `(Run gates, round <gate_round>)` on its `Raised by:` line.
  - It names the index by its repo-relative `<test_fix_plan_path>` exactly where G.2 says to: under the clause, and on the `fixable: 0` park.
  - A drive finding such a park unanswered runs nothing.
- [ ] **`AUTONOMOUS_FLOW.md`**:
  - The planning-loop row: replace *"G.0's round and one gate round through the main checkout's launcher, ticking `G` on `pass`"* with G.0's round, one gate round, and on `fail` the test fix plan written, gated and committed.
  - The Run gates phase row: replace *"handing the engine session off at `G` on `fail` or `in-session`"* with handing it off at `G` once a committed plan has open entries, or on `in-session`. Keep both rows' existing citation of `## Phase G — Run gates`.

**Verification:**

- `git grep -n -F "resumes at G.2 or G.4" -- plugin` prints nothing.
- `git grep -n -F "on \`fail\` or \`in-session\`" -- plugin/docs/AUTONOMOUS_FLOW.md` prints nothing.
- Read the rewritten paragraph against `### G.2 Write and review the test fix plan` and `### G.3 Commit the test fix plan`. Every literal it quotes is one of those sections' own, character for character:
  - the origins `Phase G test-fix-plan-writer` and `Phase G architecture-reviewer gate`;
  - `Park answer consumed:` and `MAX_GATE_ROUNDS`;
  - the `>= 5` cap;
  - G.3's call `<commit_call> --unit review_plan_file --plan <test_fix_plan_path> --extra <test_fix_review_folder>`.
- The `### G.0` – `### G.5` headings and bodies are byte-unchanged (`git diff` touches only the driver paragraph in the core).
