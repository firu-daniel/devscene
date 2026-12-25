### 7. The run driver suite still speaks of an engine session

**File:** `cli/test/watcher-planning-driver.test.mjs` — the module header ("is refused: no driver call, no engine"), seven test titles, and "const continued =await f.job({}, 'pause');"

The task prompt asks that comments describe a headless run without an engine session. The suite's header and seven titles still say "no engine session", while the header's rewritten sentences and the new cases say "no agent session". One edited line also lost the space after `=`. The assertions are right; only wording and spacing change. Confirmed by reading.

**Fix:**

- In the module header, change "no driver call, no engine session, the record `failed`" to "no driver call, no agent session, the record `failed`". The phrase wraps over two comment lines.
- Change `const continued =await f.job({}, 'pause');` to `const continued = await f.job({}, 'pause');`.
- In these titles, replace "engine session" with "agent session" and change nothing else:
  - `a driver that hands off next: done works inside one interval, though no engine session opens`
  - `the driver stops on a park: no engine session, and the run is parked from the question on disk`
  - `the driver ${name}: no engine session, the run is failed, and the log names the exit and quotes no answer`
  - `every entry resolved and a check configured, no answered pair: the driver is launched, and its next: done completes the run with no engine session`
  - `a round handed off at next: done launches no engine session`
  - `a round with R5 open, whose driver closes it and hands off next: done: completed with no engine session`
  - `a docs run whose driver exits 2: no engine session, the run is failed, and the log names the exit`

Leave `cli/test/doctor-flow-host.test.mjs` and the run-analytics suites as they are: the first asserts the text is absent, and the others mean recorded engine sessions.
