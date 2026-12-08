### 2. The watcher's new `PLANNING_DRIVER_REVIEW_ENTRIES` mirror has no check holding it to the flow host, and names the wrong owner

**File:** `cli/templates/scripts/autonomous-watcher.sh` (`PLANNING_DRIVER_REVIEW_ENTRIES`) — "PLANNING_DRIVER_REVIEW_ENTRIES=\"A1.5g A1.5f A2g A2f\""

This branch adds a second watcher mirror of a flow-host value. Its comment says it "Mirrors the task_parity_review and task_architecture_review rows of devscene-flow-host/src/devscene_flow_host/host/phases.py → PHASE_TABLES". There are two problems with that:

1. **No check holds the mirror to its source.** The watcher's other flow-host mirror, `PLANNING_DRIVER_RAISED_BY_SUFFIX`, is held byte for byte by `cli/test/watcher-planning-driver.test.mjs` → *"the watcher's raised-by suffix is the flow host's RAISED_BY_SUFFIX, byte for byte"*, and its comment points at that check. The new mirror has nothing like it. If a review entry id changes in the flow host (or a review row is added there), this list silently stops matching. The watcher would then log `planning driver off … none is pending` and hand the reviews to the engine session while the driver's table still owns them.
2. **The comment names the wrong owner, and so does the doc that describes it.** `host/phases.py` holds no literal ids. It imports `PARITY_REVIEW_ENTRIES` and `ARCHITECTURE_REVIEW_ENTRIES` from `devscene-flow-host/src/devscene_flow_host/records/ledger.py`, and those two `Final` constants are where the strings are spelled. `docs/watcher.md` → `### Script-driven planning (opt-in pilot)` → **When a launch takes it.** repeats the same wrong owner: "mirroring the review rows of `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES`".

Nothing fails today: the four ids match. That is why this is a Should Fix and not a Must Fix.

**Fix:**

1. In `cli/templates/scripts/autonomous-watcher.sh`, reword the comment above `PLANNING_DRIVER_REVIEW_ENTRIES` to:

   ```bash
   # Mirrors devscene-flow-host/src/devscene_flow_host/records/ledger.py →
   # PARITY_REVIEW_ENTRIES then ARCHITECTURE_REVIEW_ENTRIES, in that order: the
   # ledger entries the task_parity_review and task_architecture_review rows of
   # host/phases.py → PHASE_TABLES own (READY, under SCRIPT-DRIVEN PLANNING IS AN
   # OPT-IN PILOT in the header).
   ```

   Leave the assignment line unchanged.

2. In `cli/test/watcher-planning-driver.test.mjs`, add a `LEDGER_RECORDS` constant beside `RUN_RECORDS`:

   ```js
   const LEDGER_RECORDS = 'devscene-flow-host/src/devscene_flow_host/records/ledger.py';
   ```

   Then add this test directly after the existing *"the watcher's raised-by suffix is the flow host's RAISED_BY_SUFFIX, byte for byte"* test, in the same shape:

   ```js
   test("the watcher's review entries are the flow host's PARITY_REVIEW_ENTRIES then ARCHITECTURE_REVIEW_ENTRIES", () => {
     const watcher = readFileSync(join(WORKSPACE_ROOT, WATCHER), 'utf8');
     const mirrored = [...watcher.matchAll(/^PLANNING_DRIVER_REVIEW_ENTRIES="([^"]*)"$/gm)].map((m) => m[1]);
     assert.equal(mirrored.length, 1, `${WATCHER} must declare PLANNING_DRIVER_REVIEW_ENTRIES="<ids>" exactly once`);
     const ledger = readFileSync(join(WORKSPACE_ROOT, LEDGER_RECORDS), 'utf8');
     const owned = (name) => {
       const found = [...ledger.matchAll(new RegExp(`^${name}: Final = \\(([^)]*)\\)$`, 'gm'))].map((m) => m[1]);
       assert.equal(found.length, 1, `${LEDGER_RECORDS} must declare ${name}: Final = (…) exactly once`);
       return [...found[0].matchAll(/"([^"]+)"/g)].map((m) => m[1]);
     };
     assert.equal(
       mirrored[0],
       [...owned('PARITY_REVIEW_ENTRIES'), ...owned('ARCHITECTURE_REVIEW_ENTRIES')].join(' '),
       `${WATCHER} → PLANNING_DRIVER_REVIEW_ENTRIES mirrors ${LEDGER_RECORDS} → PARITY_REVIEW_ENTRIES, ARCHITECTURE_REVIEW_ENTRIES; edit both together`,
     );
   });
   ```

3. In the suite's header (the `**The rule this suite enforces: …**` paragraph), add that the watcher's review-entry list equals the flow host's two review-entry constants. The suite already states this about the raised-by suffix.

4. In `docs/watcher.md` → `### Script-driven planning (opt-in pilot)` → **When a launch takes it.**, in the parenthesis after the review-entry list, replace this text

   ```markdown
   mirroring the review rows of `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES`
   ```

   with

   ```markdown
   mirroring `devscene-flow-host/src/devscene_flow_host/records/ledger.py` → `PARITY_REVIEW_ENTRIES` then `ARCHITECTURE_REVIEW_ENTRIES`, the entries the review rows of `host/phases.py` → `PHASE_TABLES` own
   ```

   Change nothing else in the paragraph. Finding 1 edits the same paragraph, earlier in the fix order, and replaces only the quoted test name near its end; the two replacements touch different substrings, so apply this one to the paragraph as Finding 1 left it.

Verify with the one test file this fix edits, from the repository root: `npm test --workspace cli -- test/watcher-planning-driver.test.mjs`. Step 4 is prose only and runs no test.

**Deviations from plan:**
- Step 3: the suite header's bold rule paragraph did not mention the raised-by suffix, despite what the finding says. The `cli` dispatch added both clauses there: the review-entry list is `PARITY_REVIEW_ENTRIES` then `ARCHITECTURE_REVIEW_ENTRIES`, and the raised-by suffix is `RAISED_BY_SUFFIX`, byte for byte.
- Step 4 (`docs/watcher.md`) is outside `cli/`. It belongs to this finding's `general` layer dispatch, so the `cli` dispatch left it alone.
