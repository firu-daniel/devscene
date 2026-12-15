### Task 6 — Build the shell side from HR_FLOW_HOST_PACKAGES and provision the whole workspace with a lock check

**Goal:** Make the shell mirror of the shipped layout a list, and run the whole flow host through the workspace root. Three changes:

- The library `cli/templates/scripts/lib/harness-run-lib.sh` spells the packages once, as `HR_FLOW_HOST_PACKAGES`, a mirror of `cli/src/flowHost/layout.ts` → `FLOW_HOST_PACKAGES`, and the workspace root's files once, as `HR_FLOW_HOST_WORKSPACE_FILES`, a mirror of `FLOW_HOST_WORKSPACE_FILES`. It no longer has `HR_FLOW_HOST_PROJECT` or `HR_FLOW_HOST_GRAPHSCENE`.
- Provisioning checks the workspace's lock against its members, then syncs every member into the one environment from the workspace root `<scriptsDir>/python`.
- `hr_flow_host_exec` builds `PYTHONPATH` from the list and runs with `--project <scriptsDir>/python`.

A checkout set up before this branch gets a message naming what is missing and the route forward, never an unexplained failure. Every caller derives that route from the same predicate that named the cause (`harness-runs/lessons.md` → `## Adopter-facing documentation`: *"A remedy never sends an adopter to a place the CLI refuses: derive the advice from the same predicate as the refusal."*). A missing workspace root file is answered `npx devscene init --upgrade`, the remedy provisioning itself gives in that state, and never `flow-host-provision.sh`, which refuses that state.

**Depends on:** Task 5. It ships the workspace root: in an adopting repository `<scriptsDir>/python/` now holds `pyproject.toml` and `uv.lock` (`cli/src/flowHost/layout.ts` → `FLOW_HOST_WORKSPACE_FILES`) beside `<pkg>/pyproject.toml` and `<pkg>/src/` for each name in `FLOW_HOST_PACKAGES` = `['graphscene', 'devscene-flow-host']`. Members carry no `uv.lock`. Task 5 also removed `FLOW_HOST_PROJECT` and `flowHostProjectDir` from `layout.ts`. Its `MIRRORS.` paragraph already names this task's shell lists `HR_FLOW_HOST_PACKAGES` (mirror of `FLOW_HOST_PACKAGES`) and `HR_FLOW_HOST_WORKSPACE_FILES` (mirror of `FLOW_HOST_WORKSPACE_FILES`), and the other mirror names: `HR_FLOW_HOST_DIRNAME`, `HR_FLOW_HOST_ENV_DIRNAME` and `HR_FLOW_HOST_SOURCE_DIRNAME`. `layout.ts` is not this task's file.

**Where this layer stops.** This task changes the library, its five direct callers' checks and headers, and the mirror suite.

- The suites that plant `<py>/devscene-flow-host/pyproject.toml` or assert the old sync argv are other tasks' files, and they fail from this commit until their owner moves them:
  - `setup-worktree-flow-host`, `init-provision-python`, `create-worktree`, `setup-worktree-checkout-sparse` and `setup-worktree-clone-target` are **Task 7's**;
  - `doctor-flow-host` and `flow-host-protection` are **Task 8's**.
- `cli/test/watcher-planning-driver.test.mjs` is **Task 7's**. It asserts the watcher's off reason for an incomplete workspace, which this task changes; this task proves the walker's and the run summary's lines in its own suite.
- The self-adopted copies under `scripts/` are **Task 11's**.

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh` — the mirror names, `THE FLOW HOST'S ENVIRONMENT` section and its three functions, and the header paragraphs naming them.
- `cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/run-summary.sh` — the mirror-name checks, the `hr_flow_host_missing` refusal, and their header text.
- `cli/templates/scripts/autonomous-watcher.sh` — `planning_driver_ready`'s `hr_flow_host_missing` call and off reason, and the header's READY sentence naming them.
- `cli/templates/scripts/flow-host-provision.sh` — the header, the exit map and `REPRO`.
- `cli/templates/scripts/setup-worktree.sh` — the header's step 6 text only.
- `cli/test/flow-host-provision.test.mjs` — the mirror test and the provisioning cases.

**Work:**

- [ ] **Library names.**
  - Replace `HR_FLOW_HOST_PROJECT='devscene-flow-host'` and `HR_FLOW_HOST_GRAPHSCENE='graphscene'` with `HR_FLOW_HOST_PACKAGES='graphscene devscene-flow-host'`, space-separated in `FLOW_HOST_PACKAGES` order, and add `HR_FLOW_HOST_WORKSPACE_FILES='pyproject.toml uv.lock'`, space-separated in `FLOW_HOST_WORKSPACE_FILES` order. Assign both at source time like their siblings, so an inherited value is overwritten rather than believed. `hr_flow_host_exec` runs unsandboxed for the planning driver, and an unsandboxed script takes every trust input's path from a record the session cannot write (`harness-runs/lessons.md` → `## Trust checks`).
  - Update the section's mirror table to six names: `HR_FLOW_HOST_DIRNAME`, `HR_FLOW_HOST_PACKAGES` mirroring `FLOW_HOST_PACKAGES`, `HR_FLOW_HOST_WORKSPACE_FILES` mirroring `FLOW_HOST_WORKSPACE_FILES`, `HR_FLOW_HOST_ENV_DIRNAME`, `HR_FLOW_HOST_SOURCE_DIRNAME` and `HR_FLOW_HOST_ENV_MARKER`, plus `HR_FLOW_HOST_DRIVER`.
  - Update the file-header `MIRROR OF cli/src/flowHost/layout.ts` paragraph and the `HR_FLOW_HOST_*` list paragraph to the same set. A package added to `FLOW_HOST_PACKAGES` is an edit to `HR_FLOW_HOST_PACKAGES`, and a root file added to `FLOW_HOST_WORKSPACE_FILES` is an edit to `HR_FLOW_HOST_WORKSPACE_FILES`, each held equal by `cli/test/flow-host-provision.test.mjs`. No other line of the library spells `pyproject.toml` or `uv.lock` as a workspace root file.
- [ ] **`hr_flow_host_provision <source_scripts_dir> <env_scripts_dir>`** — the workspace is `<ws>` = `<source>/python` and the environment is `<env>` = `<env_scripts_dir>/python/.venv`, both from the mirror names. Checked in this order, the first failure answering on stderr with return `1`:
  1. Either argument empty: the existing `needs two scripts directories` line.
  2. No `uv` on `PATH`: the existing line.
  3. For each `<file>` of `HR_FLOW_HOST_WORKSPACE_FILES`, in order, `<ws>/<file>` absent: `flow-host: provision: failed — no flow host workspace at <ws> (no <file>); run npx devscene init --upgrade`.
  4. For each `<pkg>` of `HR_FLOW_HOST_PACKAGES`, `<ws>/<pkg>/pyproject.toml` absent: `flow-host: provision: failed — no flow host package <pkg> at <ws>/<pkg>; run npx devscene init --upgrade`.
  5. `uv lock --check --offline --project <ws>`, its output sent to stderr, exits `<n>` ≠ 0: `flow-host: provision: failed — the lock <ws>/uv.lock does not match its members' pyproject.toml (uv lock --check exit <n>); re-lock it with uv lock --project <ws> outside the sandbox, or restore the shipped files with npx devscene init --upgrade`.
  6. `UV_PROJECT_ENVIRONMENT=<env> uv sync --frozen --all-packages --no-dev --no-editable --project <ws>`, its stdout sent to stderr, fails: the existing `failed (exit <n>)` line.
  7. Otherwise stdout `flow-host: provisioned <env>`, return `0`.

  Rewrite the function's comment block to this table. `--offline` keeps the check from reaching the network for a lock that is current. `--all-packages` is what makes every member, a future one included, land in the one environment.
- [ ] **`hr_flow_host_missing` and `hr_flow_host_exec`.**
  - In `hr_flow_host_missing`, add one check between `uv` and the marker, looping over `$HR_FLOW_HOST_WORKSPACE_FILES` in order: the first `<scripts_dir>/python/<file>` absent prints `no flow host workspace at <scripts_dir>/python (no <file>)` on stdout, carrying no remedy, and returns **`2`**. That is the case of a checkout whose scripts are new but whose `<scriptsDir>/python/` predates this branch. Its remedy is `npx devscene init --upgrade`, and the distinct status is how each caller knows it. Every other cause keeps return `1`, whose remedy stays `flow-host-provision.sh`.
  - Rewrite the function's comment table with the new row between `uv` and the marker, and with the return column reading `2` for it. Add one sentence: return `2` means a shipped file is missing and the caller's remedy is `npx devscene init --upgrade`; return `1` means the environment, and the remedy is `flow-host-provision.sh`. A caller chooses its remedy by the status, never by the text.
  - In `hr_flow_host_exec`, build `PYTHONPATH` by looping over `$HR_FLOW_HOST_PACKAGES` into `<py>/<pkg>/src`, joined by `:` in list order, with a function-local variable and no subshell. Pass `--project "$py"`.
  - Rewrite the function's comment, including the example line, to `PYTHONPATH=<py>/<pkg>/src:… for each pkg of HR_FLOW_HOST_PACKAGES` and `--project <py>`. Everything else in the function is unchanged.
- [ ] **The callers.**
  - In `flow-walker.sh` and `run-summary.sh`, the mirror-name loops check `HR_FLOW_HOST_DIRNAME HR_FLOW_HOST_PACKAGES HR_FLOW_HOST_WORKSPACE_FILES HR_FLOW_HOST_ENV_DIRNAME HR_FLOW_HOST_SOURCE_DIRNAME HR_FLOW_HOST_ENV_MARKER`. A library from before this branch sets neither list and is refused by the existing `predates` line, which names its remedy.
  - The headers' count stays "six": the names change, not their number.
  - The `hr_flow_host_missing` refusal, in all three of its callers. Capture the cause and the status, for example `fw_status=0; fw_missing="$(hr_flow_host_missing "$fw_dir" devscene-flow-walker)" || fw_status=$?`, so the status is not lost under `if !`. Status `1` keeps each caller's existing line byte for byte. Status `2` prints instead, with `<cause>` the function's stdout:
    - `flow-walker.sh`, exit `2`: `flow-walker: the flow host workspace is incomplete (<cause>): run npx devscene init --upgrade`;
    - `run-summary.sh`, exit `2`: `run-summary: the flow host workspace is incomplete (<cause>): run npx devscene init --upgrade`;
    - `autonomous-watcher.sh` → `planning_driver_ready`, replacing `missing="$(…)" || :` with the same capture: `PLANNING_DRIVER_OFF_REASON="the flow host cannot run $HR_FLOW_HOST_DRIVER ($missing): run npx devscene init --upgrade"`, return `1`. The status-`1` reason stays the existing `…: run bash $SCRIPT_DIR/flow-host-provision.sh outside the sandbox` line.
    - Update the headers to match: `flow-walker.sh`'s exit-`2` list and HAND-OFF step 3, `run-summary.sh`'s exit-`2` list, and the watcher's READY sentence beside `hr_flow_host_missing`. Each says that an incomplete workspace is answered `npx devscene init --upgrade`, which is what provisioning and `doctor`'s `flow-host` check name in that state, and that every other cause is answered `flow-host-provision.sh`.
  - In `flow-host-provision.sh`, make the header, exit map and `REPRO` describe the workspace root, the two `uv` calls and the new `failed` lines. The `REPRO` fixture plants `scripts/python/pyproject.toml`, `scripts/python/uv.lock` and each member's `pyproject.toml`.
  - In `setup-worktree.sh`, step 6's header text says the workspace `<scriptsDir>/python` is synced. Change no code line there.
- [ ] **`flow-host-provision.test.mjs`.**
  - The fixture plants `<py>/pyproject.toml`, `<py>/uv.lock` and `<py>/<pkg>/pyproject.toml` for each `FLOW_HOST_PACKAGES` name. Make the stub `uv` append one line per call, and add an option for the exit status of `lock` separate from `sync`.
  - Assert the exact two argv lines and `UV_PROJECT_ENVIRONMENT` on the sync.
  - Add one case per new failure line, asserting the exact text, exit `1`, and that `sync` never ran: no workspace manifest, no workspace lock, a missing member, and a failed lock check.
  - Add the incomplete-workspace caller cases. In a temporary git repository, copy `flow-walker.sh`, `run-summary.sh` and `lib/harness-run-lib.sh` from `cli/templates/scripts/` into a scripts directory. Plant `<py>/uv.lock` and every member's `pyproject.toml` but no `<py>/pyproject.toml`, with the stub `uv` on `PATH`.
    - Sourcing the library, `hr_flow_host_missing <scripts> devscene-flow-walker` returns `2` and prints exactly `no flow host workspace at <scripts>/python (no pyproject.toml)`. In the callers' lines `<scripts>` is the directory as `cd … && pwd` resolves it, so compare against the `realpath` of the temporary directory: on macOS it sits under a linked `/var`.
    - `bash <scripts>/flow-walker.sh check-round-file --findings absent.md` and `bash <scripts>/run-summary.sh write feat_x` each exit `2`, print nothing on stdout, and print exactly the status-`2` line above on stderr. Neither line contains `flow-host-provision.sh`.
    - The same two runs with `<py>/pyproject.toml` present and no environment marker still print the existing `the flow host is not provisioned (…): run bash … outside the sandbox` lines.
    - The watcher's line is proved by Task 7's case in `watcher-planning-driver.test.mjs`, not here.
  - Rewrite the mirror test to the six names, with `HR_FLOW_HOST_PACKAGES` equal to `FLOW_HOST_PACKAGES.join(' ')` and `HR_FLOW_HOST_WORKSPACE_FILES` equal to `FLOW_HOST_WORKSPACE_FILES.join(' ')`, both imported from `../dist/flowHost/layout.js`. Drop the "exactly one other package" assertion.
  - Rewrite the header's rule to the workspace.

**Verification:**

- `npm test --workspace cli -- test/flow-host-provision.test.mjs` passes.
- The tree guards over `cli/templates/scripts/**` run as `## The test-run rule` point 7 requires.
- `git grep -n -E 'HR_FLOW_HOST_(PROJECT|GRAPHSCENE)' -- cli` has no hits.- `bash -n` passes on each edited `.sh`.

**Deviations from plan:**

- `bash -n` on the edited `.sh` files was refused by the tool layer (`Permission to use Bash has been denied because Claude Code is running in don't ask mode`), twice. The parse claim rests instead on `bash scripts/typecheck.sh`, whose shell-parse step reported `Check-shell-parse: 132 files checked with /bin/bash (bash 3.2.57(1)-release), 0 failed` and whose verdict was `PASS: typecheck`, and on `flow-host-provision.test.mjs` sourcing the library and running `flow-host-provision.sh`, `flow-walker.sh` and `run-summary.sh` (11/11 pass). `autonomous-watcher.sh` and `setup-worktree.sh` were parsed by that typecheck step alone.
