### 6. The rejected-findings paragraph opens with a bold summary that restates its own rule

**File:** `plugin/agents/task-plan-writer.md`, `plugin/agents/test-fix-plan-writer.md`, `plugin/agents/ui-tests-plan-writer.md`, `plugin/agents/user-review-fix-plan-writer.md` (each `## Revision mode`) — "**A reviewer finding you judge wrong is resolved or recorded — never only answered in your return.**"
**Class:** Broken contract
**Failure:** If `task-plan-writer` loads `plugin/agents/task-plan-writer.md`, then it reads "**A reviewer finding you judge wrong is resolved or recorded — never only answered in your return.** Record it as one line of …", whose first sentence changes nothing it does that the direct instruction after it does not already make it do.

**Problem.** Tasks 4–6 marked this paragraph "Never edit" without giving a reason. Each sentence, read against the bar:

| Sentence | Verdict | Reader who would go wrong without it |
|---|---|---|
| `**A reviewer finding you judge wrong is resolved or recorded — never only answered in your return.**` | **Cut**, and fold its subject into the next sentence | None. Once the next sentence says "Record each reviewer finding you judge wrong …", no writer reads recording as optional. |
| `Record it as one line of a \`## Rejected findings\` section at the END of the index: \`- **<finding number or title>** (rejected round <i>) — <reason>\`.` | **Reword** to carry the subject; the template is byte-identical | The writer, which needs the heading and the line shape. `devscene-flow-host/src/devscene_flow_host/records/index_evidence.py` parses `## Rejected findings`, and `plan_orchestration_instructions_core.md` names it in its escalation. |
| `When a later round re-raises it, update that same line to \`- **<finding number or title>** (rejected round <i>; rebutted round <j> — call stands) — <reason>\`.` | **Keep** | The writer on a later round, which would otherwise add a second line. `index_evidence.py` treats a line without `call stands` as open. |
| `A user's own observation is authoritative: never record it here.` (absent from `test-fix-plan-writer.md`) | **Keep**, as the user's review asks | The writer revising per user feedback. Without it, the writer files a user observation it disagrees with as a rejection instead of applying it. |
| `**\`call stands\` is unavailable for a Must Fix:** record the rejection and its reason only; a Must Fix you do not resolve stays open into the next round.` | **Keep**, as the user's review asks | The writer on a re-raised Must Fix. Without it, the writer writes `call stands`, and `index_evidence.py` closes the entry. |
| `A finding that loses on precedence is recorded in … \`## A rejection recorded under precedence\` form instead.` (task-plan and user-review writers only) | **Keep** | The writer resolving two incompatible findings, which would otherwise use the wrong line shape. `plan_review_rounds.md` reads the precedence form. |

**Fix.** In each of the four files, replace this exact text:

```
**A reviewer finding you judge wrong is resolved or recorded — never only answered in your return.** Record it as one line of a `## Rejected findings` section at the END of the index: `- **<finding number or title>** (rejected round <i>) — <reason>`.
```

with:

```
Record each reviewer finding you judge wrong as one line of a `## Rejected findings` section at the END of the index: `- **<finding number or title>** (rejected round <i>) — <reason>`.
```

Leave the rest of each paragraph byte-identical. The four variants keep their existing differences: `test-fix-plan-writer.md` carries no user-observation sentence and no precedence sentence, and `task-plan-writer.md` says "that module's" where `user-review-fix-plan-writer.md` gives the full path. The new opening is the same in all four.

**Verification:** `git grep -n -F 'resolved or recorded — never only answered' -- plugin` prints nothing. `git grep -c -F 'Record each reviewer finding you judge wrong as one line of a \`## Rejected findings\` section at the END of the index:' -- plugin/agents` prints `1` for each of the four files. `git grep -c -F 'call stands) — <reason>' -- plugin/agents` still prints `1` for each of the four.
