### 5. `mode_contract.md` places the `Override 2(a)` label in a paragraph that no longer carries it

**File:** `plugin/instructions/mode_contract.md` (`### Sanctioned cross-fork anchors`, class (i), the *Reason* paragraph) — "its **Resume-from-ledger** paragraph; the fix-plan fork's is named the same way"

The paragraph lists the sites a maintainer must rewrite before moving the planner's `## Override 2 — resumability`. One of them is given as `plan_orchestration_instructions_autonomous.md` → its **Resume-from-ledger** paragraph. This branch cut the label from that paragraph, which now reads "On **every** (re-)entry, before doing any Implementation phase work, apply canonical-doc §1.7". The fork's only remaining use of the label is in the headless bullet of ``### `<escalate>` — the clarification reroute``: "An answered pair returns through the planner's Override 2(a) in that same file".

That bullet names the file too, so the sentence's claim "with neither filename nor heading" is also no longer true of every site it lists.

**Fix:** make two replacements in that paragraph.

Replace:

```markdown
The planner's section is named as `Override 2(a)`, with neither filename nor heading, by
```

with:

```markdown
The planner's section is named as `Override 2(a)`, without its heading, by
```

Replace:

```markdown
`${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md` → its **Resume-from-ledger** paragraph;
```

with:

```markdown
`${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md` → ``### `<escalate>` — the clarification reroute``, its **Headless / watcher entry point** bullet;
```
