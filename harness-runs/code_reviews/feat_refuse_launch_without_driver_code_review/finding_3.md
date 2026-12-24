### 3. Fourteen assertions look for a log line the watcher no longer writes, so they cannot fail

**File:** `cli/test/watcher-planning-driver.test.mjs` — "planning driver off"

This branch removed the `planning driver off for '<branch>': <reason>` line from `autonomous-watcher.sh`. A search of `cli/templates` finds the text nowhere. Fourteen assertions in this suite still check that the line is absent:

- twelve of the form ``assert.equal(watcherLines(f, `planning driver off for '${BRANCH}': `).length, 0, show(f));``
- one `assert.equal(f.watcherLog().includes('planning driver off'), false, show(f));`
- one `assert.equal(f.watcherLog().includes('planning driver off'), false, detail);`

They pass whatever the watcher does. They were written to show that a ready launch logs no "not ready" line, and that line is now `not launching '<branch>': <reason>`.

**Fix:** in `cli/test/watcher-planning-driver.test.mjs`, replace every occurrence:

- `` `planning driver off for '${BRANCH}': ` `` becomes `` `not launching '${BRANCH}': ` ``
- `'planning driver off'` becomes `'not launching'`

Afterwards the file holds no `planning driver off`. Run that file alone with the single-file command.

**Deviations from plan:**

- Evidence downgrade — "the edited suite passes": `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passed the 600 s foreground limit and the tool layer moved it to the background, so it counts as not run, not as a pass. The claim rests on reading: each of the fourteen assertions sits in a case that also asserts the driver was called, and the new text is the one `assertRefused` in the same file matches on a refused launch. The Run gates phase's suite run verifies it.
