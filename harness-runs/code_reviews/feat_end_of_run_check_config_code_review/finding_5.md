### 5. `check-eval-artifacts.sh` still describes gate 6a as it was before this branch

**File:** `scripts/check-eval-artifacts.sh` (header, `WHY 6a DOES NOT COVER IT`) — "report-only and prints in a self-adopted checkout by design"

This branch makes gate 6a skip the permission profile and every ignored file, so it no longer prints in a self-adopted checkout by design, and it no longer runs `grep`. The branch corrected the same sentence in `scripts/run-gates.sh` (the `6e` arm) and in `docs/development.md` (the paragraph on the fifth command), and left this third copy.

**Fix:** replace the header paragraph with:

```bash
# WHY 6a DOES NOT COVER IT. 6a looks for the running user's $HOME only, so a ref under /tmp,
# /private/var or another user's home, a `..`-climbing path, or a credential passes it; and 6a is
# report-only, so a hit there fails no round.
```

Change only comment lines.
