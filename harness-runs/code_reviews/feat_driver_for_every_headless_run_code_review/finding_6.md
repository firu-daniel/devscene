### 6. A watcher suite's header still ties a driver flag to the removed setting

**File:** `cli/test/watcher-headless-qa-skip.test.mjs` (the file header, "Deliberately not covered") — "`--remote-skipped qa` flag under `execution.scriptDrivenPlanning` is"

The header says the driver's `--remote-skipped qa` flag is passed "under `execution.scriptDrivenPlanning`". The setting is gone, and the flag now depends only on `phases.qa`. This branch rewrote the next sentence of the same paragraph and left this one.

**Fix:** replace the "Deliberately not covered" paragraph's first sentence with:

```
 * Deliberately not covered: the job half (`JOB_MODE=1`) is `cli/test/watcher-remote-job.test.mjs`'s,
 * and the run driver's `--remote-skipped qa` flag is `cli/test/watcher-planning-driver.test.mjs`'s.
```

Keep the sentence that follows, "No plugin records resolve in this fixture …", unchanged.
