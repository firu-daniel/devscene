### 2. F18 says case `(sb6)` "runs outside any sandbox", but in a Seatbelt Run gates round it runs inside the round's sandbox

**File:** `docs/sandbox-verification.md` (`## 5. Failures and their follow-ups`, row `F18`, its Follow-up cell): "which runs outside any sandbox"

The Follow-up cell reads: "Covered by `cli/test/launch-sandboxed-gates.test.mjs` → `(sb6) …`, which runs outside any sandbox; the refused-path outcome itself needs a real Seatbelt profile, which no case applies." Case `(sb6)` is an ordinary case of the suite. It runs wherever the suite runs, and on macOS that includes inside the Run gates round's own Seatbelt profile, which is the situation F18 records. There, `(sb6)`'s call to `expectedSeatbeltProfile` walks the real home's refused credential paths exactly as `(sb1)` and `(sb5)` do.

What the sentence means is narrower: the case applies no real Seatbelt profile itself (the `sandbox-exec` stub only records the profile), so it does not need one in order to pass. That is the property the test file's header states ("No case applies a real Seatbelt profile"). As written, the row is a false statement in a document of record about where the case runs.

**Fix:** in row F18's Follow-up cell, replace

> which runs outside any sandbox; the refused-path outcome itself needs a real Seatbelt profile, which no case applies.

with

> which applies no real Seatbelt profile itself (the `sandbox-exec` stub records the profile and runs its command unconfined), so it passes with or without a sandbox around the suite; the refused-path outcome itself needs a real Seatbelt profile, which no case applies.

Change nothing else in the row. This edit runs no test.
