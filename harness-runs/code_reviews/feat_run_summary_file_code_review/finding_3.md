### 3. Both reviewer definitions gain a rationale clause their reader does not act on

**File:** `plugin/agents/branch-reviewer.md` (`### Pass 1 — Independent review (always)`, the paragraph after step 7, "a conventions document is never an implementer's target") and `plugin/agents/skeptic-reviewer.md` (the same paragraph, same quoted text)
**Class:** Broken contract
**Failure:** If `branch-reviewer` or `skeptic-reviewer` loads its definition, it reads ": a conventions document is never an implementer's target", which changes nothing it does. "never a question and never a finding" already tells it what to do with the entry.

The paragraph this branch adds to both reviewers ends:

> … return it as a `corpus_staleness` entry — never a question and never a finding: a conventions document is never an implementer's target.

The text after the colon gives the reason for the instruction before it. The reviewer acts on "never a question and never a finding", and the reason adds no step, fact or edge case. `.claude/context/plugin.md` → `## Writing agent prose`: "Drop rationale the agent does not act on" and "An agent's growth is paid for by behaviour". Text an agent definition gains beyond what its reader must do is a Must Fix under this reviewer's `**Prose volume — the receiving side.**` rule. No instruction replaces it.

**Fix:** in both `plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md`, change the end of that paragraph from

```
… return it as a `corpus_staleness` entry — never a question and never a finding: a conventions document is never an implementer's target.
```

to

```
… return it as a `corpus_staleness` entry — never a question and never a finding.
```

Leave the rest of the paragraph untouched, and keep the two lines byte-identical to each other. Finding 2's check holds them equal. Run no test for this fix alone: Finding 2 edits and runs the test that covers these lines.
