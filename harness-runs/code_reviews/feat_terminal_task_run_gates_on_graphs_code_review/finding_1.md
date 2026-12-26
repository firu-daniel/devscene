### 1. The orchestration fork teaches its session to classify Phase G pairs that it must leave unread anyway

**File:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` → ``### `<escalate>` — the clarification reroute`` — "A Phase G pair is one whose origin opens `Phase G`, or names the task engine's row `task_run_gates`."
**Class:** Broken contract
**Failure:** If the session of a typed task run loads `plan_orchestration_instructions_autonomous.md`, then it reads "A Phase G pair is one whose origin opens `Phase G`, or names the task engine's row `task_run_gates`. … either one decides.", which changes nothing it does.

This branch rewrote the passage on pairs a parked run left. Its first paragraph now settles every pair, whatever its origin: no step of the fork but `## Override J`'s digest reads one, none is passed to an agent, and all stay where they are. `## Override J` runs in Phase D.

The second paragraph, whose definition this branch adds, then tells the session how to recognise one kind of pair and not to open that kind's answer before Phase D. Since no pair is read before Phase D, no step needs to know the origin. The core's `## What you must NOT do`, which binds this fork, already bars every park's files: "Do NOT open a park's question or answer file before Phase D". The added paragraph also sits badly with that bullet, because it says to tell the origin "from its `question_<n>.md`", a file the bullet says not to open.

Before this branch the distinction was needed, because the session ran Phase G and its G.0 read those answers. The flow host does that now.

Confirmed by reading the fork, the core's bullet and the test named below.

**Fix:**

1. In `plugin/instructions/plan_orchestration_instructions_autonomous.md`, delete the whole paragraph that opens "A Phase G pair is one whose origin opens `Phase G`" and ends "tell the pair's origin from its `question_<n>.md` alone.", with one of the blank lines around it. Keep the paragraph before it, **A pair a parked run left.**, byte for byte.

2. In `cli/test/run-gates-park-answer.test.mjs`, case (g) pins the deleted sentence for the task flow. Have it pin the sentence that now carries the rule there, and leave the two user-review sites on `noRead`:

   ```js
   test('(g) the task flow and both user-review forks forbid opening a Phase G answer', () => {
     const taskNoRead =
       "No step of this fork but `## Override J`'s digest reads a question and answer pair under `<state_dir>/clarifications/<branch>/`, whatever origin its question names.";
     assert.ok(
       taskFlowCarries(PLANNING_FORK, TASK_FORK, taskNoRead),
       `the no-read passage is in neither ${PLANNING_FORK.rel} → ${PLANNING_CARRIER} nor ${TASK_FORK.rel} → ${IMPLEMENTATION_CARRIER}`,
     );
     const noRead =
       "Before Phase D, never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone.";
     const sites = [
       section(FIX_PLANNING_FORK, '## Override 2 — resumability'),
       section(REVIEW_FORK, '### `<escalate>` / `<ask>` — the clarification reroute'),
     ];
     for (const sec of sites) {
       assert.ok(sec.text.includes(noRead), `${sec.where}: the Phase G no-read passage not found`);
     }
   });
   ```

Change neither user-review file: their sessions still run Phase G and need the distinction.
