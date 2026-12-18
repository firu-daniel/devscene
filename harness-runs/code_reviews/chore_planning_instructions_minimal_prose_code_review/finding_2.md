### 2. `plan_review_rounds.md` still declares two tokens its body never uses

**File:** `plugin/instructions/plan_review_rounds.md` (`## Resolved values`) — "| `<review_mode>` | derived at runtime |" and "| `<revision_note>` | derived at runtime |"
**Class:** Broken contract
**Failure:** If a plan reviewer loads `plan_review_rounds.md`, then it reads the `<review_mode>` and `<revision_note>` rows, which define tokens the file never uses and change nothing it does.

`harness-runs/lessons.md` → `## Agent prose` states: "Never declare a `## Resolved values` token the file's body does not use: drop the row instead of adding a sentence saying it is unused." This file is one of the nine the task prompt puts in scope, and the branch edited it without dropping the rows.

Neither token appears outside its own row. The body names the dispatch keys instead: "Under `review_mode: converging`", "`review_mode: full` or `review_mode: converging`", and "the revision note at `revision_note:`". Those uses already give the two values and say what the key holds.

The rows predate this branch. The finding rests on the task prompt's goal that each in-scope file meets the bar.

**Fix:** delete these two rows from the table, and nothing else:

```markdown
| `<review_mode>` | derived at runtime | The dispatch's `review_mode:` value — `full` or `converging`. |
| `<revision_note>` | derived at runtime | The dispatch's `revision_note:` value — the path of the writer's revision note for the round under review. |
```

The **Placeholder resolution.** paragraph below the table stays true as written. The `<review_mode>` and `<revision_note>` tokens in the two plan-writing cores and in the reviewers' dispatch blocks are separate uses and stay.
