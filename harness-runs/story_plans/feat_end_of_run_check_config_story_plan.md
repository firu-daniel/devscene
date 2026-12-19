# Story: End-of-run check configuration

## Context

This branch adds an optional configuration key, `endOfRunChecks`, in which a repository lists its end-of-run checks, each with the fix to apply when the check fails. The generated unattended profile write-protects the main checkout's copy of every script a listed check or fix runs. This repository lists one check, the machine-paths check, with a new fix script. No run applies the checks yet: the branch `feat_end_of_run_checks` adds the step that does, and it will run the scripts from the main checkout, outside the sandbox, over the run's whole tree.

An entry names script paths rather than command lines. The profile can protect a path it is given, and cannot reliably derive one from a command line.

The machine-paths check is the existing gate 6a script, narrowed to the files git tracks or would add. Gate 6a therefore stops reporting ignored files and the generated permission profile, and stays report-only. The check and its fix share one matching module, so they cannot disagree about what a hit is.

Two limits are deliberate. A binary file that names the home directory is reported and never rewritten, because replacing bytes of a different length can corrupt it. Symbolic links are neither followed nor rewritten.

This branch does not run the fix over this repository, so paths already committed stay until the fix is first applied.

**Ship order.** The schema comes first although it belongs to the catch-all layer, because the configuration contract starts there and the CLI mirrors it. The scripts precede the suites that drive them for the same reason.

**Top risks:** the fix could damage a path by matching a prefix, such as a sibling run copy whose name begins with the checkout's own name; Task 4 defines the boundary rule and Task 5 proves it. A script a check runs could stay writable because its entry does not name it; Task 3 protects everything the entry names and Task 7 documents the duty to name every helper. Narrowing the gate 6a script could hide a real hit, which Task 5 guards with tracked, untracked and ignored cases.

**Manual setup required:**

- Task 6: after this branch is merged and the main checkout is updated and built, a person regenerates the main checkout's permission profile with `HARNESS_SELF_ADOPT=1 node cli/dist/cli.js init --upgrade`. The profile is ignored by git and machine-local, so the protection does not reach it by merging.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** Entries are walked top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_end_of_run_check_config/task_<K>_plan.md`.

1. [x] **Task 1** — Declare `endOfRunChecks` in the configuration schema _(layer: general)_ _(points: 10)_
2. [x] **Task 2** — Mirror `endOfRunChecks` in the CLI model and refuse a malformed entry _(layer: cli)_ _(points: 15)_
3. [x] **Task 3** — Write-protect every script a configured check or fix runs _(layer: cli)_ _(points: 15)_
4. [x] **Task 4** — Narrow the machine-paths check to committable files and add its fix script _(layer: general)_ _(points: 20)_
5. [x] **Task 5** — Prove the machine-paths check and fix against throwaway repositories _(layer: cli)_ _(points: 15)_
6. [ ] **Task 6** — List the machine-paths check in this repository's configuration _(layer: general)_ _(points: 5)_
7. [ ] **Task 7** — Document the setting, the protected scripts and the narrowed gate 6a _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The setting's documentation says what a check and a fix must do, and that no run applies them yet."* The register also covers the existing text that this branch's changes to the protected set and to gate 6a make incomplete or false.

**Derivation entry A — text describing gate 6a or its script (command):** `git grep -lE "check-machine-paths|[Gg]ate 6a|\b6a\b" -- "*.md" ":!harness-runs" ":!examples"`

**Derivation entry B — text describing the write-protected set or the job surfaces (command):** `git grep -lE "protectedPaths|jobSurfacePaths|write-protected on both sides" -- "*.md" ":!harness-runs" ":!examples"`

**Derivation entry C — text listing the configuration keys or the negative fixtures (command):** `git grep -lE "tree-guard-without-covers|^. .treeGuards. [|]" -- "*.md" ":!harness-runs" ":!examples"`

`harness-runs/` holds records of past runs and `examples/` holds a frozen capture, so each command leaves both out.

**Closure invariant:** every site each derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `docs/development.md` → §5, the gate 6 text on 6a's exclusions, `grep` errors and the self-adoption conflict, and the later sentences saying 6a skips places by name | — | A | `change` | Task 7 |
| 2 | `docs/development.md` → Gate 12 rows RJ2, JS3N and SB3, and the prose above them | — | B | `no-change` | they name the profile and the configuration file as job surfaces, which stays true |
| 3 | `docs/cli.md` → §6, *"Everything that runs outside the sandbox is write-protected on both sides"* | — | B | `change` | Task 7 |
| 4 | `docs/remote-execution.md` → the sentence listing the paths of `jobSurfacePaths` | — | B | `change` | Task 7 |
| 5 | `docs/config.md` → §5 key reference | — | C | `change` | Task 7 |
| 6 | `schemas/negative/README.md` | — | C | `change` | Task 1 |
| 7 | `docs/sandbox-verification.md` → §5 F11 and F14, the run records, and the rows citing `protectedPaths` | — | A, B | `no-change` | dated records of what was measured and fixed at the time |
| 8 | `docs/sandbox-record.md` | — | B | `no-change` | cites the set in `docs/cli.md` without listing its members |
| 9 | `docs/flow-graph-walker.md` | — | B | `no-change` | states the protection of the graphs only, which is unchanged |
| 10 | `docs/watcher.md` | — | B | `no-change` | states the protection of one script only, which is unchanged |
| 11 | `docs/analyze.md` → decision (g) | — | A | `no-change` | says only that the exact case has its own gate, which stays true |
| 12 | `docs/work-report-research/README.md` | — | A | `no-change` | dated research record |
| 13 | `docs/work-report-research/architecture-reviewer.md` | — | A | `no-change` | dated research record |
| 14 | `docs/work-report-research/layer-implementer.md` | — | A | `no-change` | dated research record |
| 15 | `docs/work-report-research/test-fix-plan-writer.md` | — | A | `no-change` | dated research record |
| 16 | `docs/work-report-research/reviews/architecture-reviewer.md` | — | A | `no-change` | dated research record |
| 17 | `docs/work-report-research/reviews/layer-implementer.md` | — | A | `no-change` | dated research record |
| 18 | `docs/work-report-research/reviews/test-fix-plan-writer.md` | — | A | `no-change` | dated research record |
| 19 | `.claude/context/conventions.md` → *"Nothing in this tree names a location on the machine that wrote it"* | — | A | `no-change` | conventions document; the rule stays true |
