### 1. `check-eval-artifacts.sh`'s header still says 6a is red and its hits invisible, a rationale this branch rewrote everywhere else

**File:** `scripts/check-eval-artifacts.sh` (the `WHY 6a DOES NOT COVER IT.` header paragraph) — "red in a self-adopted checkout by design, so a new hit there is invisible to a \"no new failure\""

The header paragraph explaining why gate 6e exists ends with *"and 6a is red in a self-adopted checkout by design, so a new hit there is invisible to a "no new failure" reading."* This branch makes gate 6a report-only: a 6a hit no longer turns a round red, so "6a is red" is now false and "invisible to a no-new-failure reading" no longer describes what happens. The same sentence appears in two other places, and this branch rewrote both:

- `scripts/run-gates.sh` → the `6e)` arm comment now reads *"and 6a is report-only and prints in a self-adopted checkout by design, so a new hit there fails no round."*
- `docs/development.md` → "A fifth command holds the docs-retrieval eval's committed data to the same sentence" → **Why 6a does not already cover it:** now reads *"6a is report-only and prints in a self-adopted checkout by design (above), so a new hit there fails no round."*

The script's own header is the third copy of this rationale. The task prompt's lead (*"6e's comment in `run-gates.sh` reasons from 6a being red in a self-adopted checkout; check it still reads true"*) reached only the `run-gates.sh` copy. The story's scope register limits itself to `*.md` and says script header comments are handled by Tasks 1–3 *"in their own files"*, but no task owns this file. So the three statements of why 6e exists now disagree, and the stale one sits in the 6e check itself.

This is a code comment and nothing executes it, so it is a Should Fix and not a Must Fix (`finding_grades.md` → `## Never a Must Fix on its own`).

**Fix:** in `scripts/check-eval-artifacts.sh`, replace the last clause of the `WHY 6a DOES NOT COVER IT.` paragraph so that it matches the `run-gates.sh` `6e)` comment word for word:

```bash
# WHY 6a DOES NOT COVER IT. 6a greps for the running user's $HOME only, so a ref under /tmp,
# /private/var or another user's home, a `..`-climbing path, or a credential passes it; and 6a is
# report-only and prints in a self-adopted checkout by design, so a new hit there fails no round.
```

Change nothing else in the file: the `Output:` line (*"an error message is output too, so it fails the gate"*) describes 6e, which still runs under `gate_silent` and still fails on output, so it stays correct. The edit touches a comment only, so no test file needs editing and this fix runs no test. The full suite runs later, in the Run gates phase.
