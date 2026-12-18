### Task 12 — Bring the autonomous planning fork's commit overrides, channel and closing sections to the bar

**Goal:** Each commit override spends most of its text on why the commit exists and how it relates to later ones. The closing section is addressed to someone moving a heading. Cut both, and trim the clarification channel to the rules its readers apply.

**Depends on:** Task 11, which edited the sections before Override 3 and Override 5; leave those. Task 10 removed the other entry of the class this task deletes from `mode_contract.md`.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host docs`, ignoring dated records under `docs/*-research/`. The known copies are under **Targets**; a further plugin copy gets the same edit here too, recorded under **Deviations from plan:**, except the `**Why a commit is needed here.**` and `**Interaction with the hard boundary.**` paragraphs of the two autonomous orchestration forks, which are Task 16's. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

**Literals that stay byte-identical:** every heading, `## Override 2 — resumability`, the clarification-channel heading and `## Ask-vs-assume policy` above all; every fenced call; `question_<n>.md`, `answer_<n>.md`, `answered/`, `## Q<k> — <decision needed>`; `Park answer consumed:`; `**Assumption:** `; the subject `chore: Plan round <n> for <branch>`.

### Targets

- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- **WA** `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`: Overrides 3 and 6, the closing sentence of `## Ask-vs-assume policy`, and the closing section
- `plugin/instructions/user_review_fixes_instructions_autonomous.md` (one clause)
- `plugin/instructions/mode_contract.md` (one class)

**Work:**

- [ ] **Overrides 3 and 4.** In each, keep: when it fires; when it does nothing; the call, issued once and alone, through the main checkout's wrapper and never a direct `git add` or `git commit`; what exit 1, 2, 3 and 4 mean; and that the push is best-effort. Cut the paragraphs **Why a commit is needed here.**, **Interaction with …** and **Push after the commit.**, moving the best-effort fact into the sentence on exit codes.
  - Override 3: merge the `no_ui`, phase-off and seeded-`P2` cases into one sentence: no plan was written, so make no commit and raise no error; on `no_ui`, flip `P2` alone as Override 5 states.
  - Override 4: cut **Scope**, keeping that `<state_dir>/*_point_reviews/` files are never committed. Keep the list of staged paths, whose folders `improvement_observations_instructions.md` refers to.
  - WA's Override 3 carries the same paragraphs: make the same cuts, **Why the two gate folders belong here.** included. Keep its trigger, **Active-round suffix.**, its list of staged paths, that neither gate folder is round-suffixed, that `<state_dir>/user_review_fix_plan_point_reviews/` is never committed, and that a zero-finding round commits too.
- [ ] **Override 6, here and in WA.** In WA keep its own trigger, `<k>` and `<N>`, path set and subject. Here keep the trigger, that the commit comes before anything else the action printed, both calls, when `--flip P1` is added, and that exit 3 is normal on a re-print. In both, cut the **Commit mechanism.** paragraph down to a pointer: Override 4's spelling here, Override 3's in WA.
- [ ] **Clarification channel.**
  - **Directory**: keep the path, per run copy, machine-local, and that Phase D's digest is the record that survives.
  - **Question file**: keep one file per park, the index rule across both locations and never reused, self-contained, the opening origin and findings path, the `## Q<k>` sections and what each states, the screen's several files, and that the file names no answer channel. Cut the explanation of why the archive makes the index rule matter.
  - Cut **Why one file per park**. Keep **Answer file**, **Parks written before this layout** and **The run never deletes its own question file**.
  - **Consume-then-archive**: keep when the watcher resumes; that the pairs stay at the top level until the resumed run exits; that all pairs present at launch are then archived; who reads each kind of pair; that a Phase G or review-question pair archived unread is still found under `answered/` and judged by its `Park answer consumed:` line; the fix-flow exception; that an `UNSAFE` answer is removed unread and its question asked again; and `park_loop`. Cut the sentences saying what this ordering achieves and which comments cite it.
- [ ] **`## Ask-vs-assume policy`.** Cut the opening line and the closing sentence's `; nothing is silently decided`. Keep every bullet. Cut its two copies: WA's `Nothing is silently decided.`, and `, so nothing is silently decided` in `user_review_fixes_instructions_autonomous.md` → `## Per-run statistics / Done summary`.
- [ ] **Closing section, both forks, and `mode_contract.md`.**
  - `task_plan_writing_instructions_autonomous.md` → `## What this file does NOT redefine`: replace the bullets with ``Everything else is canonical in the core, and the heartbeat format, the caps and the phase gates in the planning graph the walker walks. Two additions apply: Override 5's PAUSE check follows the STOP check, and Override 7 records each `task-plan-writer` return before the walker is told its outcome.`` Cut the three paragraphs after the list.
  - WA: replace its list with ``Everything else is canonical in the core.`` and cut the three paragraphs after it, from `**Anchors resolved from outside this file.**` to the end.
  - `mode_contract.md` → `### Sanctioned cross-fork anchors`: before cutting, confirm that its class (i) and (i-b) text already tells a maintainer to re-derive the citers of these anchors by search. Then delete class (iii), whose remaining entry describes a paragraph this task cuts, and change `none of the four classes above covers` to `none of the three classes above covers`.

**Clarification channel, kept sentences and their readers:** the watcher's resume and the index pairing are for an orchestrator that parks twice on one branch and would reuse an index; the origin line is for a resumed orchestrator that must tell which agent an answer belongs to without opening it; the no-answer-channel rule is for an orchestrator whose question may be answered from a terminal or from GitHub.

**Verification:**

- Every literal listed above is still present, and every fenced call is unchanged.
- `git grep -n -F -e 'Resolution form is a per-site fact' -e 'Anchors resolved from outside' -e 'Class (iii)' -e 'Push after the commit' -e 'othing is silently decided' -- plugin` prints nothing.
- `git grep -n -i -e 'override 4' -e 'clarification channel' -- plugin docs/watcher.md` shows no citation of a paragraph this task cut.

**Deviations from plan:**

- WA's Override 3 named only exits 1 and 2. It now also states exits 3 and 4, as the Work bullet asks, in the wording of `autonomous_pause_and_ledger.md` §1.6.
- Both Override 6 sections also lost their opening sentence on local runs and remote jobs, which is in neither keep list.
- Kept the bold label **Commit mechanism** in every override: `devscene-flow-host/src/devscene_flow_host/host/commit_points.py` cites Override 4's by that name.
