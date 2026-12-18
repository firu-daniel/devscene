### Task 6 — Bring the fix-plan core's gates, round close and convergence to the bar

**Goal:** Steps 7 and 8 describe the same gate shape twice and wrap the round's rules in one long paragraph. State each rule once, where the orchestrator needs it.

**Depends on:** Task 5, which edited the first half of the fix-plan core and two sentences of the second target.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**.

**Literals that stay byte-identical:** every heading; every step number; the labels `**The round's set**`, `**The round-file check:**` and `**Round close**`; both fenced gate blocks, which `user_review_fixes_instructions_autonomous.md` cites for their `findings_folder:` lines; both fenced writer prompts; the `flow-walker.sh check-round-file` command; the quoted summary `5 review rounds on the fix plan did not converge`, which `docs/converging-plan-reviews.md` searches for; the second citation of `untrusted_input.md` → `## The markers`, in step 11.

### Targets

- `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`
- `plugin/instructions/task_plan_writing_instructions_core.md`, for its copy of the hand-off bullet

**Work:**

- [ ] **Step 7, lead and the round's set.** Keep the skip rule and what a skipped gate means. Replace the second paragraph with: ``Steps 7 and 8 are review round `fix_round`'s set, and the join decides what follows. Do NOT pause between rounds.`` Rewrite **The round's set** as a list that keeps every one of these rules, and cut the reasons between them:
  - the due gates: step 7 unless `phases.parity` is `false`, read once before the set goes out; step 8 always;
  - dispatch them together, in one message, once step 6 has cleared; record returns in any order;
  - the check command, run before recording a `PASS` or `FAIL`, from the checkout root, as one literal command;
  - exit 0 records the outcome; exit 3 is a return that fails the check, so record nothing and dispatch that gate again, and on the third consecutive failure take the held binding, naming the printed line;
  - any other non-zero exit, or a missing script, is a held binding at once, naming the printed line, with no reviewer re-dispatch;
  - a gate's `blocker`, or its third consecutive failing return, is a held binding: record it and act on none until the join;
  - the join is reached once every due gate has an outcome or a held binding; a held binding is escalated there once, naming every gate that returned one, instead of closing the round, and recorded round files stand.
- [ ] **Steps 7 and 8, the dispatches.** Before each fenced block keep only which agent to dispatch, in **plan-review mode**. After each, keep only that the reviewer creates its folder, so do NOT `mkdir -p` it. Cut the lead paragraph of step 8, the sentences on which artifact plays which role, and the paragraph that defines placeholders steps 2, 3 and 5 define. Give each return paragraph this shape: read it as `agent_return_contract.md` → `## Reading a return` states; on `PASS` or `FAIL`, `<findings_file>` is that gate's `findings_file`; apply the round-file check; on exit 0 record both.
- [ ] **Round close.** Keep both routes, the cap and all it must name. Cut the parenthesis comparing this prompt with step 11's, and `a listing order and never the order the gates ran`. Keep the file order: business parity, then architecture.
- [ ] **Steps 9 to 11 and `## Convergence`.** Make the steps 9–10 line ``**Steps 9–10 are `<terminal_handoff>`: your fork states them.**`` In step 11, cut the last paragraph, on the step being mode-free. In `## Convergence`, keep the condition, the excluded-gate rule, the record step and the list of facts.
- [ ] **`## Context discipline`.** Merge the two round-file bullets and the revision-note bullet: ``Do NOT read the gates' round files or the writer's revision notes under `<state_dir>/plan_revisions/<branch>/`. Pass their paths.`` Make the hand-off bullet ``Do NOT decide for yourself what happens after `## Convergence`, and do NOT auto-proceed: do what `<terminal_handoff>` states.`` Keep the other bullets. In `task_plan_writing_instructions_core.md` → `## What you must NOT do`, make the matching bullet ``Do NOT decide for yourself what happens after `## Convergence`: do what `<terminal_handoff>` states. Add no gate it does not state, and skip none it does.``

**Kept without change, and who needs it:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| The two gate blocks | Either reviewer, which takes its paths and its round number from them. |
| Step 11's counter rules, `-1` when no file exists included | An orchestrator that enters on an **extend** and would number the first round 1, or inherit a spent cap. |
| Step 11: where the marked feedback goes, and its source | An orchestrator that passes user text on as an instruction. |
| `Do NOT read the fix-plan index`, `that user-review file`; `Do NOT edit` | An orchestrator that grades or repairs the plan itself. |
| `Do NOT run a section that uses a binding your fork has not bound`, with its second sentence | An orchestrator that halts on an unread placeholder. |
| The list of facts and `do not paste` | An orchestrator that opens the plan to describe it. |
| `plugin/agents/architecture-reviewer.md` and `plugin/agents/business-parity-reviewer.md`: which artifact `plays the role of` which. Not targets. | Either reviewer, whose plan-review checks name a story index and per-task files, and which would find neither in a fix plan. |

**Where the cut facts live.** How the fix plan maps onto a story plan: `plugin/agents/architecture-reviewer.md` and `plugin/agents/business-parity-reviewer.md`, each in its own invocation contract. Why an old walker exits 1: `docs/flow-graph-walker.md`, in the entry on the round-file check. Why rounds and counters work this way: `docs/converging-plan-reviews.md`. Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'That section states the facts the hand-off carries' -- plugin` prints nothing.
- Read the old step 7 (`git show HEAD:plugin/instructions/user_review_fix_plan_writing_instructions_core.md`) beside the new one: each of the seven rules listed above has one sentence.
- Each of these still has one clear route: both gates pass; one fails; parity is off; one gate returns a blocker while the other passes; the walker script is missing; a round file is refused three times; the cap is reached; feedback arrives for an existing plan.
- The four fenced blocks and the check command are unchanged in `git diff HEAD`.

**Deviations from plan:**

- **Assumption:** the closing `Then go back to step 6` lines of **Round close** and step 11, and the hand-off sentence of `## Convergence`, were shortened too, because they restated step 6 and the list below them. No route changes, and the old wording is in git.
- **Assumption:** **Round close** keeps its pointer to `plan_review_rounds.md` → `## The writer's revision`. It is now this core's only citation of that file, whose `## Who may cite this` lists the core. Dropping it later means dropping that entry as well.
