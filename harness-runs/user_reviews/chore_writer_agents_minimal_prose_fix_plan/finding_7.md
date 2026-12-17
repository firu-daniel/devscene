### 7. The mobile QA variants carry an inheritance section describing a future implementation

**File:** `plugin/agents/qa-tester-mobile-mcp.md` and `plugin/agents/qa-tester-mobile-maestro.md` (`## Operating contract — inherited by pointer`) — "An implementation of this variant inherits everything driver-neutral"
**Class:** Broken contract
**Failure:** If `qa-tester-mobile-mcp` loads `plugin/agents/qa-tester-mobile-mcp.md`, then it reads "An implementation of this variant inherits everything driver-neutral from `${CLAUDE_PLUGIN_ROOT}/agents/qa-tester.md` rather than restating it: …", which changes nothing it does, because on every dispatch it returns a blocker.

**Problem.** Each mobile variant is a stub. Its only reader is the dispatched stub agent, and that agent returns a `blocker` on every dispatch. The section `## Operating contract — inherited by pointer` has two paragraphs, and neither gives that agent anything to act on:

- `An implementation of this variant inherits everything driver-neutral from … rather than restating it: …` (53 words). This describes a future implementation.
- `That pointer runs one way: it does **not** make … qa-tester.md runnable under this driver. An implementation adds only the driver-specific half: …`. This depends on the first paragraph and also describes the future implementation. Once the first paragraph goes, it has no antecedent ("That pointer"). Nothing it says changes the stub's behaviour: `qa-tester.md`'s own driver gate already refuses a non-`web-playwright` driver.

Nothing cites the section. `git grep -n -F -e 'Operating contract' -e 'inherited by pointer' -e 'driver-neutral' -- . ':!harness-runs' ':!docs/work-report-research'` prints only these two files. `ARCHITECTURE.md` § 8 quotes only the declaration sentence (`This file is a **declaration**: …`) and `Stopping loudly is the point. …`, and both stay byte-identical. The declaration sentence says the file "records … which contract it would follow". It stays true without the section: the not-implemented paragraph names `qa-tester.md → ## Output contract → "4. The run cannot proceed"` as the return shape, and the third bullet of `## What this variant would drive` ends "as the implemented variant does".

**Fix.** In both files, delete the heading `## Operating contract — inherited by pointer` and both paragraphs under it, together with the blank line that separated the section from `## Output contract`. Afterwards, `## What it must never do` is followed directly by `## Output contract`. Add no replacement text.

Change nothing else in these sections. The frontmatter, the declaration sentence, the `Stopping loudly is the point.` paragraph, both fenced blocker lines and the `### Return fields` lines stay byte-identical. Finding 1 separately rewrites the `## Resolved values` lead-in of both files.

**Verification:** `git grep -n -F -e 'Operating contract' -e 'driver-neutral' -e 'That pointer runs one way' -- plugin/agents/qa-tester-mobile-mcp.md plugin/agents/qa-tester-mobile-maestro.md` prints nothing. `git grep -n -F -e 'Stopping loudly is the point.' -e 'This file is a **declaration**' -- plugin/agents/qa-tester-mobile-mcp.md plugin/agents/qa-tester-mobile-maestro.md` prints four lines.
