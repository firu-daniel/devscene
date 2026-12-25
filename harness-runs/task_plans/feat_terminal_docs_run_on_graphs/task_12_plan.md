### Task 12 — Hand the two verbs off in `flow-walker.sh`

**Goal:** Make the shipped `flow-walker.sh` take `run` and `returned`, so that a terminal session reaches the flow host through the script it already uses, and is told how to build the environment when it is missing.

**Depends on:** Task 9, which gives `devscene-flow-walker` these command lines, every flag required:

```
run      --engine docs --branch <branch> --plugin-dir <dir> --main-repo <dir> --flows <dir>
returned --engine docs --branch <branch> --plugin-dir <dir> --main-repo <dir> --flows <dir> --step <token>
```

They print one action on stdout and exit `0`, `1` for a refusal or `2` for a fault, with one `flow-walker: <cause>` line on stderr.

### Targets

- `cli/templates/scripts/flow-walker.sh`
- `cli/templates/scripts/lib/harness-run-lib.sh`
- `cli/test/flow-walker-hand-off.test.mjs`

**Work:**

- [ ] `flow-walker.sh`: for the two verbs, append `--flows <this script's dir>/flows` as for `start`, and `--main-repo` with what `hr_wrapper_main_of "$fw_dir"` prints. The main checkout is taken from where the script stands and never from the caller. When it cannot be placed, exit `2` with one line. The caller runs the main checkout's copy from the root of the checkout the run is in. The flat-state deletion of `HAND-OFF` step 2 applies to the two verbs too.
- [ ] Add `hr_wrapper_main_of` to the functions whose absence means the library predates this walker.
- [ ] The header: the two verbs under `USAGE`, with who calls them; their four actions and keys under `OUTPUT`, in the form the flow host's `commands/terminal_run.py` prints; their refusals under `EXIT CODES`; the appended flag under `HAND-OFF`; and in `THE SAFETY CONTRACT IS DELIBERATELY NOT THE WALKER'S` that this holds for the step verbs, while `run` and `returned` check STOP, PAUSE and the kill switch and count each agent themselves. Add a `REPRO` line for a missing environment.
- [ ] `harness-run-lib.sh`, comments only: name `flow-walker.sh` among the callers of `hr_wrapper_main_of` in its own comment and under `JURISDICTION`, and point the `MIRROR OF` note on the checklist's entry form at `cli/templates/state-dir/docs_catalog/README.md` → `## Checklist entry format (parse contract)`, where Task 13 puts it.
- [ ] `flow-walker-hand-off.test.mjs`, against a throwaway fixture: `run` with no environment exits `2`, prints nothing on stdout and names `flow-host-provision.sh` of the script that was called; `run` in a provisioned fixture with no checklist exits `2` with the command's own cause, which shows the flags arrived; `run` called from a run copy through the main checkout's script gets the main checkout as `--main-repo`; and a library without the function is refused as too old.

**Verification:**

- `start`, `next`, `current` and `check-round-file` receive exactly the arguments they receive today.
- No agent is started in any case, and no fixture is made inside this checkout.
- The script still parses under Bash 3.2: no associative array, and every array expansion guarded as the existing one is.
