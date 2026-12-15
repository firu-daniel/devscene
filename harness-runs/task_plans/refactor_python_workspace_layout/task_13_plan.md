### Task 13 — Document the workspace in docs/development.md and docs/cli.md

**Goal:** Make the developer documents `docs/development.md` and `docs/cli.md` describe the layout this branch shipped, and make `docs/watcher.md` give the new remedy for an incomplete workspace:

- the repository root's `pyproject.toml` and `uv.lock` are one uv workspace over `graphscene` and `devscene-flow-host`, with one lock, staged into `dist/python/` and copied to `<scriptsDir>/python/` beside the members;
- provisioning checks that lock and then syncs every member into `<scriptsDir>/python/.venv`;
- the re-lock command;
- the nightly audit's root-lock step.

**Depends on:**

- **Task 5.** The build stages `pyproject.toml` and `uv.lock` (`cli/src/flowHost/layout.ts` → `FLOW_HOST_WORKSPACE_FILES`) from the repository root, then `<pkg>/pyproject.toml` and `<pkg>/src/**` for each `FLOW_HOST_PACKAGES` name. Members ship no lock. `init` copies the staged tree, and `init --upgrade` replaces what differs, under the policies the members always had.
- **Task 6.** `bash <scriptsDir>/flow-host-provision.sh` refuses, naming `npx devscene init --upgrade`, a missing workspace `pyproject.toml`, `uv.lock` or member manifest. It then runs `uv lock --check --offline --project <scriptsDir>/python`. A failure is refused with a line naming `uv lock --project <scriptsDir>/python` as the re-lock, or `init --upgrade` to restore the shipped files. Finally it runs `uv sync --frozen --all-packages --no-dev --no-editable --project <scriptsDir>/python` into `<scriptsDir>/python/.venv`.
  - `lib/harness-run-lib.sh` → `hr_flow_host_missing` returns **`2`** when `<scriptsDir>/python/pyproject.toml` or `uv.lock` is absent, printing `no flow host workspace at <scriptsDir>/python (no <file>)`. Every other cause returns `1`. Each caller chooses its remedy by that status:
    - status `2`: `flow-walker.sh` prints `flow-walker: the flow host workspace is incomplete (<cause>): run npx devscene init --upgrade` and `run-summary.sh` the same line with `run-summary:`, each exiting `2`. The watcher's planning-driver off reason is `the flow host cannot run devscene-run-driver (<cause>): run npx devscene init --upgrade`;
    - status `1`: each keeps its line naming `bash <scriptsDir>/flow-host-provision.sh` outside the sandbox.
  - No line for a pre-workspace checkout names `flow-host-provision.sh`, because provisioning refuses that state.
- **Task 10.** `devscene-flow-host/tests/test_graphscene_dependency.py`, part of leg `13j`, fails when the root `uv.lock` does not record every member's declared dependencies. Its re-lock command is `bash scripts/python-service.sh --package devscene-flow-host lock`, which in the workspace rewrites the root `uv.lock`.
- **Task 12.** `.github/workflows/supply-chain.yml`'s `uv-audit` job audits `docs-retrieval-service/uv.lock` and, from the repository root, the root `uv.lock`.

**Where this layer stops.** Prose in three documents, and only the sentences named below. The conventions documents under `.claude/context/` are never targets: their stale rules are recorded as story-level corpus staleness. No command in this task is run, since each is a maintainer's or an adopter's. Every command an adopter or maintainer is meant to run sits in a fenced block of its own, one command per line (`harness-runs/lessons.md` → `## Adopter-facing documentation`, the first rule).

### Targets

- `docs/development.md` — **Gate 13**'s `devscene-flow-host` row sentence and its re-lock block; `## 8. The nightly supply-chain audit`'s `uv-audit` table row and, where it lists them, the `uv-audit` commands.
- `docs/cli.md` — the generator-order paragraph naming the shipped Python packages; **Building the flow walker's environment is a post-plan step too**; the re-run-contract table's shipped-packages row.
- `docs/watcher.md` — the `run-summary.sh` row of the scripts table, and the paragraph giving the planning driver's off reasons.

**Work:**

- [ ] `docs/development.md` → **Gate 13**:
  - Replace *"Its environment reads `graphscene` from the same checkout through an editable path source (`devscene-flow-host/pyproject.toml` → `[tool.uv.sources]`), so a change to `graphscene/pyproject.toml` → `[project] dependencies` re-locks `devscene-flow-host` too"* with this: `graphscene` and `devscene-flow-host` are members of the uv workspace the repository-root `pyproject.toml` declares, locked together in the root `uv.lock`, so a change to either member's `[project] dependencies` re-locks the workspace.
  - Keep the fenced `bash scripts/python-service.sh --package devscene-flow-host lock` block and the *"`13j` fails until it is done."* sentence.
  - Add one sentence: `docs-retrieval-service` is excluded from the workspace and keeps its own lock.
- [ ] `docs/development.md` → `## 8.`: the `uv-audit` row reads *"Every package `docs-retrieval-service/uv.lock` or the root `uv.lock` pins, under uv 0.12.23"*. Where the section lists the job's commands, show the root step's command in its own fenced block, run from the repository root.
- [ ] `docs/cli.md`, generator-order paragraph: the shipped Python tree is the workspace root's `pyproject.toml` and `uv.lock`, copied into `<scriptsDir>/python/`, and `graphscene` and `devscene-flow-host`, copied into `<scriptsDir>/python/graphscene/` and `<scriptsDir>/python/devscene-flow-host/`.
- [ ] `docs/cli.md` → **Building the flow walker's environment is a post-plan step too**:
  - Replace *"runs `uv sync --frozen --no-dev --no-editable` against `<scriptsDir>/python/devscene-flow-host`"* with the lock check and the `--all-packages` sync against the workspace `<scriptsDir>/python`.
  - Add one sentence: a checkout whose `<scriptsDir>/python/` predates the workspace is answered `npx devscene init --upgrade`, never `flow-host-provision.sh`, by provisioning, the flow walker, the run summary and the watcher's planning-driver check alike, and `doctor`'s `flow-host` check lists the missing root files with the same remedy.
  - In the re-run-contract row, name the root `pyproject.toml` and `uv.lock` beside `graphscene/` and `devscene-flow-host/`, and say they are linked rather than copied in the harness's own repository.
- [ ] `docs/watcher.md`, against the status-`2` lines stated under **Depends on:**:
  - In the `run-summary.sh` row, *"exits `2` naming `flow-host-provision.sh` when the flow host is not provisioned"* also says it exits `2` naming `npx devscene init --upgrade` when the workspace root files are missing.
  - In the off-reasons paragraph after *"An environment that cannot run the driver gives the reason …"*, add the incomplete-workspace reason, `the flow host cannot run devscene-run-driver (no flow host workspace at <watcher dir>/python (no <file>)): run npx devscene init --upgrade`.

**Verification:**

- Re-run the story index's corpus derivation command:

  ```
  git grep -n -E 'graphscene/uv\.lock|devscene-flow-host/uv\.lock|lock follows|--package devscene-flow-host lock|python/devscene-flow-host|HR_FLOW_HOST_(PROJECT|GRAPHSCENE)|FLOW_HOST_PROJECT|path source|path dependency|own .pyproject\.toml. and .uv\.lock|own lock|graphscene/. and .devscene-flow-host/., skipped' -- 'docs/development.md' 'docs/cli.md'
  ```

  Each hit is either the kept re-lock block in **Gate 13**, or a sentence that now states the workspace. No hit still says a member keeps its own lock, or that the environment is synced from `<scriptsDir>/python/devscene-flow-host`.
- Every command this task adds or keeps in a changed paragraph sits alone on its line in a fenced block.
