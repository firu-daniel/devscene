### 2. Four corpus suites keep the allowances that were only needed while the plugin tasks were in progress

**File:**
- `cli/test/agent-return-schemas.test.mjs` (`OPTIONAL_CITER`, `checkRoster`)
- `cli/test/main-repo-resolution-corpus.test.mjs` (`CLAUSE_COUNT_OVERRIDES`, `INHERITED_ROW_COUNTS`, `inheritedRowFiles`, `assertCase`, `assertRowFiles`)
- `cli/test/run-gates-park-answer.test.mjs` (`FIX_PLANNING_CARRIER`, `assertReviewForksForbidReading`)
- `cli/test/untrusted-input-corpus.test.mjs` (`OPTIONAL_CITERS`) — "Task 25 of `feat_terminal_review_round_planning_on_graphs` removes its citation"
- `docs/instruction-files.md` → `### `plugin/instructions/prompt_injection_screen.md`` — the two entries for the first two suites

Task 19 loosened these checks so that they would hold both before and after Tasks 25, 26 and 29. Those tasks have landed, so only the "after" state exists, and each check now accepts a state that is wrong:

- `checkRoster` accepts `prompt_injection_screen.md` on the roster of `agent_return_contract.md` although the file no longer names that module.
- The main-checkout suite accepts the resolution clause twice in `plugin/commands/branch-start-user-review-fix-autonomous.md`, which now holds it once, and accepts a `<MAIN_REPO>` row in `prompt_injection_screen.md`, which now holds none.
- The park-answer suite still looks for a `## Override 2 — resumability` section that the fix-plan file no longer has.
- The untrusted-input suite accepts the fix-plan file on its roster although the file no longer cites `## The markers`.

The comments also describe finished tasks of this branch as still to come. This was confirmed by reading the suites, the plugin files and the rosters; no suite was run.

**Fix:** make each check strict again for the state the tree is in.

1. `cli/test/agent-return-schemas.test.mjs`: undo this branch's change. Delete `OPTIONAL_CITER` with its comment, `SAMPLE_CITER` and the `for` loop of roster cases that uses both. Put back the doc comment and the loop in `checkRoster`:

   ```js
   /** The plugin files naming the module, the module excluded, equal its roster in `ROSTER_DOC`. */
   ```

   ```js
   for (const l of listed) if (!citers.includes(l)) problems.push(`${l} is on the roster but does not name the module`);
   ```

2. `cli/test/main-repo-resolution-corpus.test.mjs`:
   - Delete `CLAUSE_COUNT_OVERRIDES`, `SCREEN`, `INHERITED_ROW_COUNTS`, `caseById`, `assertCase`, `assertRowFiles`, every `accepted:` key, the `for` loop of "accepts … at" / "refuses … at" cases, and the two tests whose names open "the row check".
   - In the clause case, set `expected: Object.fromEntries(ROSTER.map((file) => [file, 1]))`.
   - Let `inheritedRowFiles(exists)` return `exists(commitCalls) ? [commitCalls] : []`. Its first test then expects `['plugin/instructions/commit_calls.md']` and its second `[]`.
   - Put the original `assert.deepEqual` back into `corpus cases`:

     ```js
     // One assertion, so a site reverted to a forbidden string reports both its halves.
     assert.deepEqual(
       { needle: sorted(found), forbidden: forbiddenHits },
       { needle: sorted(row.expected), forbidden: [] },
     );
     ```

   - Put the original body back into the test "every `<MAIN_REPO>` table row carries the literal-spelling sentence, the resolution module excepted":

     ```js
     const spellers = Object.keys(CASES.find((c) => c.id === 'main-repo-literal-spelling').expected);
     const rowFiles = filesUnder('plugin', '.md').filter((file) =>
       readFileSync(join(WORKSPACE_ROOT, file), 'utf8')
         .split('\n')
         .some((line) => line.startsWith('| `<MAIN_REPO>` |')),
     );
     // `MODULE` produces the value and spells no command with it, so it carries no sentence.
     assert.deepEqual(rowFiles.sort(), [...spellers, MODULE].sort());
     ```

   - In the header, write "each carrying the clause once, and every entry must", and drop "and a file in `INHERITED_ROW_COUNTS` may lack the row and the sentence together". In the comment above `CASES`, drop `accepted` and its explanation.

3. `cli/test/run-gates-park-answer.test.mjs`:
   - Delete `FIX_PLANNING_FORK` and `FIX_PLANNING_CARRIER`. Replace `assertReviewForksForbidReading` with a check of the fixes fork alone:

     ```js
     /** Fails unless the fixes fork states `PHASE_G_NO_READ`. */
     function assertReviewForkForbidsReading(fixes) {
       const sec = section(fixes, FIXES_CARRIER);
       assert.ok(sec.text.includes(PHASE_G_NO_READ), `${sec.where}: the Phase G no-read passage not found`);
     }
     ```

   - Call it as `assertReviewForkForbidsReading(REVIEW_FORK)` in case (g), and name that case "the task flow and the user-review fork forbid opening a Phase G answer".
   - Cut the sample loop over `assertReviewForksForbidReading` to three cases that take the fixes sample alone: the heading with the sentence is accepted; the heading without the sentence is refused with `/fixes\.md → .*no-read passage not found/`; a file without the heading is refused with `/fixes\.md: heading not found/`.
   - Leave `PLANNING_CARRIER`, `taskFlowCarries` and their cases as they are. They are the task flow's and older than this branch.

4. `cli/test/untrusted-input-corpus.test.mjs`: remove `'plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md'` and the comment above it from `OPTIONAL_CITERS`. Leave the first member and the rest of the file as they are: every loop and case works with one member.

5. `docs/instruction-files.md` → `### `plugin/instructions/prompt_injection_screen.md``: delete these two lines, since neither suite names the file any more:

   ```
   - `cli/test/main-repo-resolution-corpus.test.mjs` — `inheritedRowFiles`, which names the file and no heading
   - `cli/test/agent-return-schemas.test.mjs` — `OPTIONAL_CITER`, which names the file and no heading
   ```

   Keep the line with the same first path under `### `plugin/instructions/commit_calls.md``: that one still holds.

The tests this fix edits are the four suites above. Run each with the single-file command, for example `npm test --workspace cli -- test/agent-return-schemas.test.mjs`.
