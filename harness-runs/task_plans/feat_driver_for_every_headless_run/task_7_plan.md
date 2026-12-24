### Task 7 — Remove the setting's reader from the run library

**Goal:** `lib/harness-run-lib.sh` neither reads nor names `execution.scriptDrivenPlanning`, so a leftover value of any type cannot affect a script.

**Depends on:** Task 6, which removed the only call to `hr_script_driven_planning`, in `autonomous-watcher.sh`.

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh`
- `cli/test/plugin-runtime-root-lib.test.mjs`

**Work:**

- [ ] Delete `hr_script_driven_planning` and its comment block, and its mention in the library's opening header (*"answers whether a launch takes the script-driven planning pilot"*).
- [ ] `hr_config_load`: delete the `s("execution.scriptDrivenPlanning"; …)` line from the `jq` program, and drop the key and the function from the comment that lists the values emitted as `invalid`. The other keys stay as they are.
- [ ] `plugin-runtime-root-lib.test.mjs`: delete the `hr_script_driven_planning` case and take it out of the header, which then describes two readers. Add one case: `hr_config_load` succeeds, and `hr_keep_awake` still answers from its own key, over a configuration whose `execution.scriptDrivenPlanning` is `true`, `false`, `'yes'`, `1` or an object.

**Verification:**

- `npm test --workspace cli -- test/plugin-runtime-root-lib.test.mjs` passes.
- `git grep -n "hr_script_driven_planning\|scriptDrivenPlanning" -- cli/templates/scripts` prints nothing.
- `scripts/lib/harness-run-lib.sh`, this repository's own copy, is unchanged: it is re-rendered after the merge.
