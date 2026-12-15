### 2. The reviewers' shared `corpus_staleness` rule paragraph is stated in two agent definitions with no static check holding them equal

**File:** `cli/test/agent-return-schemas.test.mjs` (`checkStalenessTypeLines`, `STALENESS_COPIES`); the copies are `plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md`, the line opening "When this branch's work falsifies a rule a conventions document states"
**Class:** Broken contract
**Failure:** If a later change rewords that paragraph in `plugin/agents/branch-reviewer.md` only, `npm test --workspace cli -- test/agent-return-schemas.test.mjs` still exits 0, and the two reviewers apply different bars for when a staleness entry is returned.

This branch adds one identical paragraph to both reviewer definitions. It states when to return a `corpus_staleness` entry and that it is never a question or a finding. That is one rule stated in two agent definitions. The lessons ledger requires "When a change makes agent definitions state one rule in two places, such as a checklist and a table, the same change ships the static check that holds the two aligned" (`harness-runs/lessons.md` → `## Agent prose`). `.claude/context/plugin.md` → `## Writing agent prose` adds "A block several agents carry is one wording, copied byte-for-byte into every copy".

The check Task 3 added, `checkStalenessTypeLines`, compares only the two type sub-bullets (`stale-rule`, `undescribed-layer`) under `### Return fields` against `task-plan-writer.md`. Nothing compares the rule paragraph. The paragraph has no counterpart in `task-plan-writer.md`, so it must be held between the two reviewers.

**Fix:** in `cli/test/agent-return-schemas.test.mjs`:

1. Add after `checkStalenessTypeLines`:

   ```js
   const STALENESS_RULE_PREFIX = "When this branch's work falsifies a rule a conventions document states";

   /** The one line opening STALENESS_RULE_PREFIX, or null when there is none or more than one. */
   export function stalenessRuleLine(agentText) {
     const found = agentText.split('\n').filter((l) => l.startsWith(STALENESS_RULE_PREFIX));
     return found.length === 1 ? found[0] : null;
   }

   /** Every copy carries the rule line once and all copies are equal; a list of problems. */
   export function checkStalenessRuleLines(copies) {
     const problems = [];
     const lines = copies.map(({ path, text }) => ({ path, line: stalenessRuleLine(text) }));
     for (const { path, line } of lines) {
       if (line === null) problems.push(`${path} carries no single corpus_staleness rule line`);
     }
     const [first, ...rest] = lines;
     for (const { path, line } of rest) {
       if (first.line !== null && line !== null && line !== first.line) {
         problems.push(`${path}: corpus_staleness rule line differs from ${first.path}`);
       }
     }
     return problems;
   }
   ```

2. Add a real-tree case beside `the reviewers' corpus_staleness type lines equal task-plan-writer's`:

   ```js
   test('the reviewers\' corpus_staleness rule lines are equal', () => {
     const copies = STALENESS_COPIES.map((path) => ({ path, text: readFileSync(join(WORKSPACE_ROOT, path), 'utf8') }));
     assert.deepEqual(checkStalenessRuleLines(copies), []);
   });
   ```

3. Add a bad-samples case. It builds two texts, `a` holding `${STALENESS_RULE_PREFIX}, return it as a corpus_staleness entry.` and `b` holding the same line with `entry` changed to `item`. It asserts:
   - `checkStalenessRuleLines([{ path: 'a.md', text: a }, { path: 'b.md', text: b }])` equals `['b.md: corpus_staleness rule line differs from a.md']`;
   - a copy without the line yields `'<path> carries no single corpus_staleness rule line'`.

4. In the file header, extend the sentence added for Task 3 with: "and their one rule line opening `When this branch's work falsifies a rule a conventions document states` is equal between the two."

Apply Finding 3 first: it edits that same line in both agents, and this check then holds the edited copies equal. Verify with the one test file this fix edits: `npm test --workspace cli -- test/agent-return-schemas.test.mjs`.
