### 1. The closed list of fork-to-fork citations now holds an entry no fork cites

**File:** `plugin/instructions/mode_contract.md` (`### Sanctioned cross-fork anchors`, class (ii), first bullet) — "cited by no sibling fork, and by"
**Class:** Broken contract
**Failure:** If a maintainer loads `mode_contract.md`, then it reads "cited by no sibling fork, and by `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` …", which changes nothing it does.

The section opens as "The named, finite list of fork→fork citations this restructure **keeps**". This branch removed every sibling fork's citation of `## Autonomous-fork commit points — the clean-tree invariant (single source of truth)`, then rewrote the bullet to say that no fork cites it and to list three shared modules instead. The entry is therefore not a fork-to-fork citation and does not belong on the list.

The three citers it now names do not help a maintainer either. The same section says "**No list of the non-fork citers exists or can be closed**" and tells the maintainer to re-derive them with `git grep -in "clean-tree invariant"`, a command that stays in place.

**Fix:** delete the whole first bullet of class (ii), the one opening:

```markdown
- `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md` → `## Autonomous-fork commit points — the clean-tree invariant (single source of truth)`, cited by no sibling fork, and by
```

Keep the class (ii) heading line, its second bullet ("The reciprocal \"which fork owns which commit point / ledger range\" sentences those four forks exchange.") and its *Reason* unchanged. Do not touch the cited heading in `plan_orchestration_instructions_autonomous.md`: three modules still point at it.
