### 1. `planning_driver_run`'s new stop arm copies the hand-off arm's archive-and-drop sequence instead of sharing it

**File:** `cli/templates/scripts/autonomous-watcher.sh` (`planning_driver_run`) — the `3:*)` arm's "for i in $consumed; do" block, and the hand-off tail's `if [ -n "$consumed" ]; then` block

`planning_driver_run` now has two copies of the same three-step sequence that turns the driver's `consumed:` indices into archived pairs:

1. the digits-and-spaces screen on the text after `consumed:` (`case "${…#consumed:}" in *[!0-9\ ]*) ;;`), followed by `consumed="$(indices_without "${…#consumed:}" "")"`;
2. `archive_answered_pair "$clar" "$i"` for each index;
3. `registry_set "$branch" resumed_for_index "$(indices_without "$(registry_get "$branch" resumed_for_index)" "$consumed")" launch_answered_set "$(indices_without "$(registry_get "$branch" launch_answered_set)" "$consumed")"`.

The hand-off arm (`"0:consumed:" | "0:consumed: "*)` plus the tail's `if [ -n "$consumed" ]; then … fi`) had them first. Task 1 added a second, byte-for-byte copy of steps 1–3 under `3:*)`. The two copies are the watcher's only route from a driver line to `mv`, and the story index's `Top risks:` entry *"A consumed index the watcher turns into a path"* depends on both copies screening the same way. `.claude/context/conventions.md` → `### Where a new responsibility goes` says *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it."* Today the copies agree, so nothing behaves wrongly yet. But the next edit to one of them, such as a new registry field to drop or a tightened screen, will silently miss the other.

**Fix:** add one helper beside `indices_without` and call it from both arms. Behaviour stays as it is.

```bash
# archive_driver_consumed <clar> <indices>
#
# Archive each answered pair the planning driver reported delivering, and drop
# those indices from the record's consumed set, so classify_run_exit never
# archives them a second time. <indices> is already screened to digits and
# spaces by the caller. Prints nothing; returns 0.
archive_driver_consumed() {
  local clar="$1" indices="$2" i
  [ -n "$indices" ] || return 0
  for i in $indices; do
    archive_answered_pair "$clar" "$i"
  done
  registry_set "$branch" \
    resumed_for_index "$(indices_without "$(registry_get "$branch" resumed_for_index)" "$indices")" \
    launch_answered_set "$(indices_without "$(registry_get "$branch" launch_answered_set)" "$indices")"
}
```

(`$branch` is read by dynamic scope, as the other helpers `planning_driver_run` calls already read it.)

- In the `3:*)` arm, replace the `if [ -n "$consumed" ]; then for i in $consumed; … registry_set …` block with `archive_driver_consumed "$clar" "$consumed"`. Keep its `log "planning driver stopped '$branch' after delivering answered pair(s) to a writer; archived: $consumed"` line, guarded by `[ -n "$consumed" ]` as now.
- In the hand-off tail, replace the `if [ -n "$consumed" ]; then … fi` block with `archive_driver_consumed "$clar" "$consumed"`.
- Leave the two digits-and-spaces `case` screens where they are. They parse different lines (`$pd_out` against `$consumed_line`), and each arm logs its own refusal.

No test changes: `cli/test/watcher-planning-driver.test.mjs` already pins both arms' archives and registry drops. This fix edits no test file, so it runs none of its own; `cli/test/watcher-planning-driver.test.mjs` is graded in the Run gates phase.
