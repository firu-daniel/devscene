### Task 1 — Split the core's G.2 into three prompt headings, state the `fixable: 0` park's routes, and rewrite the Phase G driver paragraph

**Goal:** Make `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates` a document the driver can cut its three G.2 dispatch prompts from: one fenced block under each of three `### ` headings. Also state, once, which routes the `fixable: 0` park offers, and describe the driver's new reach in the phase's driver paragraph and in `plugin/docs/AUTONOMOUS_FLOW.md`'s Run gates row.

**Why the headings must change.** The driver reads a dispatch node's prompt through `promptSource` = `<document> → ## <section> → ### <heading>`. Every fenced block under that heading, up to the next `##` or `###` line, is one prompt variant, and the builder refuses any count other than one for a node with no `prompts` (`devscene-flow-host/src/devscene_flow_host/records/prompt_blocks.py` → `read_prompt_blocks`). Today `### G.2 Write and review the test fix plan` carries four fenced blocks: two heartbeat lines, the writer prompt and the gate's dispatch block. The revision prompt sits inline in backticks. Task 2's graph points three nodes at three headings, and each must carry exactly one block.

**The contract this task produces, consumed by Task 2 (the graph's `promptSource` values) and Task 9 (the agreement checks), byte for byte:**

| Node (Task 2) | Section | Heading | Its one fenced block |
|---|---|---|---|
| `write` | `## Phase G — Run gates` | `### G.2 Write and review the test fix plan` | `Write the test fix plan. Branch: <branch>. Test log: <log>. Earlier logs: <paths or none>. Output: <test_fix_plan_path>. Park answer: <question_file> + <answer_file>.` (today's text, unchanged) |
| `arch` | `## Phase G — Run gates` | `### G.2.1 Architecture gate over the test fix plan` | today's five-line `story_path: …` / `task_files_dir: …` / `prompt_path: <log>` / `findings_folder: …` / `iteration: <test_fix_review_index>` block, unchanged |
| `revise` | `## Phase G — Run gates` | `### G.2.2 Revise the test fix plan` | `Revise the test fix plan at <test_fix_plan_path> per architecture findings: <findings_file>. Park answer: <question_file> + <answer_file>.` (today's inline text, moved into a fence unchanged) |

The two heartbeat lines become inline code spans, kept byte for byte: `` `[G · test-fix-plan · iter <iteration>] → test-fix-plan-writer  (#<total_dispatches>)` `` and `` `[G · test-fix-plan · arch · iter <iteration>] → architecture-reviewer  (#<total_dispatches>)` ``, as C2.1 writes its heartbeat. The gate's cap sentence under `### G.2.1` keeps the literal `` If `>= 5` ``, because Task 9's check 7 reads the cap there.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` — `## Phase G — Run gates`: its driver paragraph, `### G.2`, and the two new headings.
- `plugin/docs/AUTONOMOUS_FLOW.md` — the table row opening "Run gates phase — the Run gates wrapper".

**Work:**

- [ ] `### G.2 Write and review the test fix plan`: keep the writer's prompt block and its six return routes. Turn both heartbeat fences into inline code spans, and keep the **The `Park answer:` clause** paragraph. Move the **The architecture gate.** paragraph and everything after it down to `### G.3` into the two new headings in the table above: the gate's dispatch, its next-free `<test_fix_review_index>` rule and its return routes under `### G.2.1`, and the revision dispatch with its fenced prompt under `### G.2.2`. Each heading ends up with exactly one fenced block. Reword nothing else. Before the edit, run `git grep -n "The architecture gate\|G\.2 Write and review" -- plugin docs devscene-flow-host cli`, and repoint every citer of the moved paragraph to its new heading in the same edit. Moving a section repoints its citers, and renaming a cited heading strands them (`.claude/context/plugin.md` → `## Citation`).
- [ ] Under `### G.2`'s route "`returned` with `fixable` `0`, **without** the clause", add one bold lead-in, **The `fixable: 0` park's routes.**, followed by exactly three bullets. They are the only answers the park offers: (1) authorise fixing named failures on this branch, naming each one, after which the writer moves them into the readiness list in answer mode; (2) the cause was cleared outside the branch, for example the environment or a tool changed, so no code changes and the next round's gates run; (3) stop the run. Then add one sentence: going on to Phase D with the gate failing is not a route, because `G` ticks only on `pass` and Phase D halts while any entry is `[ ]`. Task 5's park template copies the three bullet lines byte for byte, and Task 9 holds them equal, so write each bullet as one line.
- [ ] Rewrite the driver paragraph under `## Phase G — Run gates` (the one opening "On the opt-in script-driven planning path the run driver"). Keep every sentence about the round's launch, wait, end, STOP, the kill switch and PAUSE unchanged. Replace the hand-off sentence with what the driver now does: on `fail` below `MAX_GATE_ROUNDS` and on G.0's pending-answer arm, it runs G.2 and G.3 itself, with the heartbeats above, the clause on the answer-mode writer and its revisions, and the gate's next-free index under the cap of 5. It raises every G.2 escalation as its own park, naming the index under the clause, and raises the `fixable: 0` park with the three routes after G.3's commit and a push. After G.3 it re-derives the round as G.0 does. It hands the engine session off at `G` only on G.0's `fix` arm (the session resumes at G.4), on the launcher's `in-session`, and on a `fail` at `MAX_GATE_ROUNDS` or later, where the session's G.1 raises the round-cap park. A pair passed to the writer is consumed once G.3's commit lands.
- [ ] `plugin/docs/AUTONOMOUS_FLOW.md`, the Run gates row: replace "handing the engine session off at `G` on `fail` or `in-session`" with the driver's new reach — writing, gating and committing the round's test fix plan, and handing off at `G` on an open plan, `in-session` or the round cap — and cite the same `## Phase G — Run gates` section. Keep the rest of the row.

**Verification:**

- For each of the three headings in the table, `read_prompt_blocks` finds exactly one fenced block. Check by eye that no other fence opens between each heading and the next `##`/`###` line. The `promptSource` cut is what Task 9's check 10 and Task 4's builder run at drive start.
- `git grep -n "The architecture gate" -- plugin docs devscene-flow-host cli` finds no citer that still points at `### G.2` for the gate.
- The core still carries `MAX_GATE_ROUNDS = 5` under `### G.5` and `` If `>= 5` `` under `### G.2.1`. Task 9 reads both.
- No frontmatter is touched; both targets are frontmatter-free documents.
