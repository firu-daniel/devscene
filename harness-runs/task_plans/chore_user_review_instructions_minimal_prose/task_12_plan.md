### Task 12 — Bring the fixes core's closing phase and stop lists to the bar

**Goal:** Trim Phase D's lead-ins and the closing lists of `user_review_fixes_instructions_core.md`. The Done summary's bullets stay: each one tells the orchestrator where a figure comes from and what to say when it cannot get it.

**Depends on:** Tasks 2 and 11, which edited this file; Task 10, which edited **OC** below.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**.

**Literals that stay byte-identical:** every heading; the fenced heartbeat and statistics prompt; the `grep -lE` command and its citation of `review_files.md` → `## A file with no finding`; in D.2, every quoted arm, and `git rev-list --count <default_branch>..HEAD`.

### Targets

- `plugin/instructions/user_review_fixes_instructions_core.md`
- `plugin/instructions/plan_orchestration_instructions_core.md` (**OC**), for its copies of the implementer stop entry and the routing bullet

**Work:**

- [ ] **Phase D and D.1.** Keep `This is the **last** phase, run after Phase G (Run gates).` and cut the two sentences after it on the update being additive; Phase QA already tears the server down before it ends. D.1: make the first paragraph ``Dispatch the `statistics-plan-writer` agent once to **update** the branch-statistics file, never a round-suffixed one.`` Keep the safety contract sentence, the prompt and both return routes.
- [ ] **D.2, the command above the bullets.** Keep the command, that a severity heading appears only when an item sits under it, and not to read the contents. Cut the sentence saying a file's existence alone says nothing, and the parenthesis quoting another section's rule.
- [ ] **`## Stop conditions`.** In the implementer entry, keep the outcomes that are not a stop and cut the sentences that repeat that the loop continues and `<escalate>` is not used, with the one after them on every other implementer stop. In OC's implementer entry, make the same cut, from `that loop continues past it` to the end. In this file's Phase G entry, cut `and none is restated here`. Change no other entry in either file.
- [ ] **`## What you must NOT do`.** In the routing bullet of both files, keep the rule, the tag as the source, and that you pass the path on; cut the rest, `routing is an index-only operation` included. Change no other bullet.

**Kept without change, and who needs it.** Most D.2 bullets have a near copy in `plan_orchestration_instructions_core.md`, so each is listed.

| Kept text | Who reaches the wrong answer without it |
|---|---|
| D.2's rule on where figures come from | A resumed orchestrator that states a number it remembers. |
| `say **that** and name what is missing`; never report one arm in another's words | One that leaves a bullet out, or reports a phase that was off as passed. |
| QA bullet: each arm and its authority | One that cannot tell a phase switched off from one with no UI. |
| QA bullet: `liveness unverified` | One whose server probe was refused and which reports a clean pass. |
| QA bullet: blocked tests, and how a resumed session counts them | One that reports a pass over tests nobody ran. |
| Run gates bullet: what was covered, the two counts, the uncollected runs | One that claims a type check the repository does not have, or counts only its own session. |
| Dispositioned items: both arms, and `never "none"` on a resume | One that says no item was closed without a fix when it cannot know. |
| Delivery bullet: both commands, the remote base, the fallback, the three readings | One that counts against a stale local branch, or reports commits as pushed that are not. |
| Delivery bullet: resolved before the command is issued, bare, no pipe | An unattended one whose command is refused. |
| `Then stop. Do not push …` | One that opens a pull request, or runs the suite again. |
| Each stop entry | One that meets the condition and continues, or escalates the operator's stop. |
| `Do NOT edit code or plan files`, `bundle commits`, `modify the plan`, `read the implementer's files` | One that repairs a unit itself, which no reviewer would then see. |
| `Do NOT run a section that uses a binding your fork has not bound`, with its second sentence | One that halts on an unread placeholder. |

**Where the cut facts live.** How the statistics file is counted across rounds: `plugin/agents/statistics-plan-writer.md`. Which outcomes close a unit without a fix: `unit_loop_core.md` → `### The dispositioned outcome`. Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'hat loop continues past it' -e 'routing is an index-only operation' -- plugin` prints nothing.
- D.2's bullets are unchanged in `git diff HEAD`, apart from Task 2's edit to the disclosure line.
- The stop list still has one entry per condition it had.
- The statistics prompt is identical to the one in `user_review_fixes_instructions.md`.
