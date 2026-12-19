### Task 13 — Bring the autonomous fixes fork's bindings and reroute to the bar

**Goal:** The reroute of `user_review_fixes_instructions_autonomous.md` opens on one sentence of some 300 words that lists every blocker the core already names. Leave when to park, what the file must say, and how a resume picks the answers up.

**Depends on:** Task 3, which edited this file's Overrides A, B and H, its `<commit_call>` subsection and shared rows, and the same parts of **OA** below. Task 14 owns `## Override G` and what follows it.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**.

**Literals that stay byte-identical:** every heading; the `<MAIN_REPO>`, `<park_answer_lookup>`, `<gate_launcher>` and `<commit_call>` rows, which `plan_orchestration_instructions_autonomous.md` also carries; the text of `<next_step_note>`; the `PARKED:` line; the three `Phase G …` origins; the one citation of `untrusted_input.md` → `## The markers`; the label **On resume**, which `task_plan_writing_instructions_autonomous.md` cites; the sentence opening `Before Phase D, never open, quote or summarise a Phase G pair's`.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md` (**OA**), for its `<app_root>` row and its statistics paragraph

**Work:**

- [ ] **Tables.**
  - Paragraph above the binding table: keep the first sentence. Cut the rest, on what the declared set covers and on `<planning_command>`.
  - `<repo_root>` binding: ``The **current run copy** root, never the main checkout, resolved as `## Resolved values` above states. Derive it **once at session start**.``
  - `<app_root>`: ``` `APP_ROOT=$REPO_ROOT/<app_dir>`. It is **not** a working directory: run every configured `commands.*` string from `$REPO_ROOT`, exactly as written.``` Give OA's row the same words. Each core's `<test_cmd>` row states the refused-call form and `<none>`, and its `## Setup` step 3 the rule for any other package script. `<per_unit_review>`: change nothing.
  - `<escalate>`: end the row after ``### `<escalate>` / `<ask>` — the park-and-yield clarification reroute`` below`, with a full stop, cutting `, together with the closed list of the sites it covers — and the one halt it never covers`. `<ask>`: ``**The same park-and-yield reroute.** Stated in full in the same subsection below.``
  - `<reentry_command>`: keep the command name alone. Cut the clause on "the calling command": the paths that command passes have already arrived when this row is read.
- [ ] **The reroute, what triggers it.** Replace the first two paragraphs with these rules:
  - both bindings resolve to the same file-based channel, and differ only in what triggers them;
  - `<ask>`: the `ui-tests-plan-writer` returns `questions` in QA.0, each item one `## Q<k>` section;
  - `<escalate>`: every other point where the core, or a section it cites, names it, and nothing else;
  - first apply the ask-vs-assume policy, at its cited section, with one exception: the Phase-D completion check (`## Override G`) always parks;
  - when the policy says *ask*, act by entry point.
- [ ] **The reroute, the two bullets.** Headless: keep one file per park and what it names (the phase, the item, the latest findings path, the decision needed); the Phase G origins and which parks name the index; the `PARKED:` line; tearing the server down; ending the session; the ban on polling; the pointer to the file format, without `it is not restated here`. Manual: keep surfacing it live, stopping and writing no file.
- [ ] **On resume, and the last paragraph.** Keep: Phases A and QA resume from their readiness entries; read every top-level answered pair whose question file names a Phase `A`/`QA`/`D` origin; append each question file and its answer, between the markers, to the next prompt for the blocked item or phase; a Phase `G` pair is never appended, with the pointer to what G.0 consumes; leave the pairs where they are. Cut the aside on the other fork's Override 2(a) and the last sentence, on which command a halt names. In the paragraph opening `**Neither binding reaches a STOP-file halt.**`, keep that sentence and that the cap hit does go through `<escalate>`.
- [ ] **`## Per-run statistics / Done summary` and `### Override D`.** Replace the first paragraph with ``In the Done summary, also roll up every assumption made under the ask-vs-assume policy during this run.`` `## Override K` states when it replaces a bullet. In OA, under `## Per-run statistics / Done summary across parallel runs`, cut the matching paragraph, opening `Each run writes its own`: the core's D.1 names the file. Keep that heading. Change nothing in either Override D.

**Kept without change, and who needs it:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| Lead-in and token rows | An unattended orchestrator that cannot place a `<…>` name, or calls the wrong checkout's wrapper. |
| `<park_answer_lookup>` row | A resumed orchestrator at G.0 that misses an answer already moved to `answered/`, or takes a question without one. |
| `<gate_launcher>` row, both arms | A headless orchestrator whose launcher call is refused, or a hand-started one that issues a launcher it has no profile for. |
| `<per_unit_review>` row | An orchestrator that skips the per-unit reviewer. |
| `<escalate>` and `<ask>` rows, as cut | An unattended orchestrator that meets either binding in the core, and stops to wait for a user or guesses where the steps are. |
| `<reentry_command>` row: the command name | An orchestrator halted by a STOP file that tells the user to re-run a supervised command. |
| `<next_step_note>` | The user, who reads it as the run's closing line; the orchestrator prints it as written. |
| `Before Phase D, never open …` | A resumed orchestrator that feeds a Phase G answer to an implementer. |
| **The Phase G answer lookup.** | An orchestrator whose park leaves out the index path, so that the resumed run never finds the answer. |
| Override D and Override E | An orchestrator that commits statistics never written, retries a refusal, or pushes twice. |

**Where the cut facts live.** The list of blocker points: the core's `## Stop conditions (halt and do NOT continue)`, and Phases E and G of `plan_orchestration_instructions_core.md`. When the watcher archives an answer: `task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)`. Why one table covers the cited sections: `docs/instruction-files.md` section 2. Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'Take any other package script' -e 'exactly as a supervised flow does' -e 'inside its run copy' -e 'closed list of the sites it covers' -- plugin/instructions` prints nothing.
- Every row of the binding table that points at the reroute subsection describes only what that subsection still holds.
- The `<app_root>` row reads the same in this file and in OA.
- Compare the old list of blocker points with the core's stop list and the cited sections. Each point is named in at least one of them. Where one is not, keep it here and record it under **Deviations from plan:**.
- The fork binds every binding the core declares.
- Each of these has one instruction: a blocker the policy would assume; one it would ask about; a failed completion check; a writer's question; a manual session; a resume with a Phase A answer; a resume with only a Phase G answer.

**Deviations from plan:**

- The `<escalate>` trigger rule also names `## Override L`. The plan limits it to the core and the sections it cites, "and nothing else", but Override L of this fork names `<escalate>` itself, for a writer that returns other paths.
- The old list of blocker points was compared with the core's stop list, its QA.0 step, `unit_loop_core.md`, and Phases E and G of the orchestration core. Each point is named in at least one of them, so none was kept here.
