### 2. A ride-on `--flip` whose ledger line is already `[x]` in the tree but not at the tip commits the work without the tick

**File:** `cli/templates/scripts/commit-on-branch.sh` (the front end's path assembly after the `task | review_item` stage set) — `*) [ "$ledger_state" != open ] || paths+=("$ledger_rel") ;;`; the self-adopted copy `scripts/commit-on-branch.sh` carries the same line.

The task prompt's first decision is that "Work committed, ledger not ticked" must not be possible. The wrapper reads the `--flip` line from the **working tree** (`ucl_ledger_entry "$top/$ledger_rel"`). For every form but `task` / `review_item`, it then stages the ledger only when that line is `[ ]`. The `task` / `review_item` stage set does not have this gap: it lists every path that differs from `refs/heads/<branch>`, so it picks up an uncommitted ledger edit whatever the line reads.

The working tree can carry a ticked line that never landed. `ucl_ledger_tick` rewrites the ledger just before `hr_commit_paths_var` runs. A kill in that window leaves the ledger reading `- [x] <id>.` with no commit behind it, and a refusal is not the cause: refusals restore it through `fe_untick`. One way the kill happens is the planning driver's own cancellation: `commit_artifact` kills its child on `asyncio.CancelledError`. The restore at the next drive start leaves `<stateDir>/` alone by design (`restore-run-copy.sh` → WHY `<stateDir>/` IS LEFT ALONE), so the tick survives.

The re-run of that node's call, for example `--artifact plan-round --round <n> --flip P1`, then reads `done` and prints `ledger_flipped: already-[x]: …`. `landed_wrong_reason` accepts that. The call stages the plan-round paths without the ledger, so the branch tip carries the round's work with `P1` still `[ ]`. The tick lands only when a later flip happens to stage the whole ledger file, and it never lands if the copy is lost first.

_Confirmed by reading `commit-on-branch.sh` (the `--flip` block, the path assembly and `ucl_ledger_tick`'s position) and `commit_points.py` → `commit_artifact`'s cancellation branch. The kill window was not reproduced._

**Fix:** stage the `--flip` ledger whenever `--flip` resolved a line. A skipped line has already been refused, so `ledger_state` is then `open` or `done`. An unchanged ledger adds nothing to the commit, and exit 3 still follows when nothing else changed. In both `cli/templates/scripts/commit-on-branch.sh` and `scripts/commit-on-branch.sh`, change

```bash
  case "$opt_unit" in
    task | review_item) ;;
    *) [ "$ledger_state" != open ] || paths+=("$ledger_rel") ;;
  esac
```

to

```bash
  case "$opt_unit" in
    task | review_item) ;;
    *) [ -z "$ledger_state" ] || paths+=("$ledger_rel") ;;
  esac
```

In the header's THE TICK paragraph, replace "An `[x]` line is not edited, and with nothing else changed the call is exit 3." with "An `[x]` line is not edited, but the ledger is still staged, so a tick an interrupted call left uncommitted lands with this commit; with nothing changed the call is exit 3."

Add a case to `cli/test/commit-on-branch-flip.test.mjs`. Commit the ledger with `- [ ] P2. Plan`, then rewrite it in the worktree to `- [x] P2. Plan`, write `devscene/lessons.md`, and run `--artifact lessons --flip P2`. Assert exit 0, `ledger_flipped: already-[x]: - [x] P2. Plan — not flipped by this call`, and that `git show <commit_sha>:devscene/flow_progress/feat_w_progress.md` reads `- [x] P2. Plan`. Run that file on its own: `npm test --workspace cli -- test/commit-on-branch-flip.test.mjs`.
