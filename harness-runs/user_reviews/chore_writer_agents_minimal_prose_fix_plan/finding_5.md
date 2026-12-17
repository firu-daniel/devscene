### 5. The `<docs_root>` and `<docs_retrieval>` rows explain instead of instructing

**File:** `plugin/agents/*.md`, `## Resolved values`, the `| \`<docs_root>\` |` and `| \`<docs_retrieval>\` |` rows — "otherwise the corpus does not exist" and "the tool does not exist even though your `tools:` allowlist names it"
**Class:** Broken contract
**Failure:** If `task-plan-writer` loads `plugin/agents/task-plan-writer.md`, then it reads "otherwise the corpus does not exist" and "the tool does not exist even though your `tools:` allowlist names it", which change nothing it does beyond the instructions beside them.

**Problem.** Two clauses explain instead of instructing:

- **`<docs_root>`:** `Read **only** when \`phases.docs\` is \`true\`; otherwise the corpus does not exist.` The instruction is "Read only when". The clause after the semicolon is an explanation, and no reader acts on it. `plugin/agents/test-fix-plan-writer.md` already carries the row without the clause.
- **`<docs_retrieval>`:** `When \`false\`, the tool does not exist even though your \`tools:\` allowlist names it: ignore \`mcp__devscene-docs__search_docs\` wherever this file names it.` The one instruction is "ignore … wherever this file names it". The words before it explain why.

**Copies, found with `git grep -c -F -e 'otherwise the corpus does not exist' -e 'even though your \`tools:\` allowlist names it' -- plugin cli/templates docs ARCHITECTURE.md README.md .claude`:**

- `<docs_root>` clause, 11 files: `architecture-reviewer.md`, `branch-reviewer.md`, `business-parity-reviewer.md`, `qa-tester.md`, `review-plan-reviewer.md`, `skeptic-reviewer.md`, `task-plan-reviewer.md`, `task-plan-writer.md`, `ui-tests-plan-reviewer.md`, `ui-tests-plan-writer.md`, `user-review-fix-plan-writer.md`.
- `<docs_retrieval>` clause, 11 files: the same list without `qa-tester.md` and with `test-fix-plan-writer.md`.

No file outside `plugin/agents/` carries either clause, and no test pins either one.

**Fix.** In every listed file:

1. Replace

   ```
   Read **only** when `phases.docs` is `true`; otherwise the corpus does not exist. |
   ```

   with

   ```
   Read **only** when `phases.docs` is `true`. |
   ```

2. Replace

   ```
   When `false`, the tool does not exist even though your `tools:` allowlist names it: ignore `mcp__devscene-docs__search_docs` wherever this file names it. |
   ```

   with

   ```
   When `false`, ignore `mcp__devscene-docs__search_docs` wherever this file names it. |
   ```

The rest of each row stays byte-identical: `docs.root` / `docs.retrieval`, the `Read **only** when` gate, and `an absent key is \`false\``.

**Kept, with the reader who needs it:**
- `an absent key is \`false\``. Reader: an agent in a repository whose configuration omits `docs.retrieval`. Without the clause it would treat the missing key as unknown and call the tool.
- `ignore \`mcp__devscene-docs__search_docs\` wherever this file names it`. Reader: an agent whose allowlist carries the tool while retrieval is off. Without the instruction it would follow the `## Read first` bullet that names the tool.

**Verification:** `git grep -n -F -e 'otherwise the corpus does not exist' -e 'even though your \`tools:\` allowlist names it' -- plugin` prints nothing. `git grep -c -F 'When \`false\`, ignore \`mcp__devscene-docs__search_docs\` wherever this file names it.' -- plugin/agents` prints `1` for each of the 11 `<docs_retrieval>` files.
