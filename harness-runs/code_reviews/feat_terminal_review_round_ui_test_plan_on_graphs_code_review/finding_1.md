### 1. The fixes fork's `<ask>` row tells the session that nothing raises the binding

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` (`## Mode contract — bindings`, the `<ask>` row) — "Nothing this session runs raises it."
**Class:** Broken contract
**Failure:** If the session of a typed user-review round loads `user_review_fixes_instructions_autonomous.md`, then it reads "Nothing this session runs raises it.", which changes nothing it does.

The branch rewrote the row to:

```
| `<ask>` | **Surface the questions live**, as the same subsection below states for `<escalate>`. Nothing this session runs raises it. |
```

The first sentence is the binding's value, and the mode contract needs it: a fork binds every binding its core declares. The second sentence is a note on how the flow is built. It gives the session no step, no fact it needs for a step and no edge case, so `.claude/context/plugin.md` → `## Writing agent prose` rules it out.

It is also not true. `plugin/instructions/untrusted_input.md` → `## The markers` sends a text that contains the closing marker and has no file "through the flow's `<ask>` route". This session follows that section when it relays an answer, and an answer typed live has no file.

**Fix:** delete the second sentence and leave the rest of the row as it is:

```
| `<ask>` | **Surface the questions live**, as the same subsection below states for `<escalate>`. |
```

Change nothing else in the file. No other file quotes the sentence.
