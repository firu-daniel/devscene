### 5. The self-adopted `scripts/restore-run-copy.sh` is committed `100644`, while `init` writes it `100755`

**File:** `scripts/restore-run-copy.sh` (the whole file's git mode)

`cli/src/generators/outerLoopScripts.ts` → `OUTER_LOOP_SCRIPTS` declares `restore-run-copy.sh` with `mode: 0o755`, and every other outer-loop script under the self-adopted `scripts/` is committed `100755` (`scripts/push-branch.sh`, `scripts/commit-on-branch.sh`, `scripts/create-worktree.sh` among them). The new self-adopted copy is committed `100644` (`git ls-files -s scripts/restore-run-copy.sh`). Every caller runs it as `bash <script>`, so nothing breaks at run time. But the next `init --force` over this checkout writes `100755` and reports a mode-only replacement. `docs/development.md` records exactly this class of drift for `scripts/create-worktree.sh` as something a maintainer has to review by hand.

**Fix:** give the self-adopted copy the executable bit, so its committed mode is `100755`:

```bash
chmod 755 scripts/restore-run-copy.sh
```

Commit that mode change. Leave the template `cli/templates/scripts/restore-run-copy.sh` at `100644` like its siblings: `init` sets the mode from `OUTER_LOOP_SCRIPTS`. No test runs for this change.
