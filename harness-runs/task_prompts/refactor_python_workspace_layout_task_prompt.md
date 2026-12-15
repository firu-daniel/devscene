## Goal

Change the shipped Python layout so that it is named as a list of packages and provisioned as one uv workspace with one lock, so that a later package joins it by being added to the list.

Today the layout is written for exactly two packages, `graphscene` and `devscene-flow-host`. Some of it already loops over a list, but the shell side spells both names, the environment is synced from the flow host's own project and lock, and each package keeps its own lock. The next item of the program *graphscene: every run phase on graphs, in build order* adds a third package, `devscene-run-report`. That item, `refactor_run_summary_package`, should then need only a list entry and a workspace member.

## Decided

- 2026-12-15: the shipped environment is one uv workspace with one shared lock, chosen over syncing from the top package and over a second environment. The TraceScene research (`docs: TraceScene research`, its §5 and §8 question 3) weighed the three.
- 2026-12-15: this branch serves the two packages shipped today. It adds no package.
- Expect manual setup. When the run needs something only the maintainer can do, such as running `uv` outside the sandbox, provisioning or re-locking an environment, creating a symlink or setting a file mode, park and name the exact command and where to run it. Do not work around a refused command. A resume restores uncommitted work, so the answer will say which commit carries the maintainer's change (`feat_run_summary_file` lost an operator's `chmod` this way).

## Leads

- A uv workspace is declared by a `[tool.uv.workspace]` table with a required `members` list of globs and an optional `exclude`. The workspace shares a single lockfile at its root, and the root is itself a member.
- One member depends on another through `[tool.uv.sources] <name> = { workspace = true }`. Dependencies between members are editable.
- `uv run --package <member>` runs in that member's context. `uv sync` accepts `--package <member>` and `--all-packages`.
- By default, `uv sync` installs every workspace member and their dependencies into the environment, as editable packages. `--no-editable` installs the project and the workspace members as non-editable, and `--no-install-workspace` installs none of them.
- A workspace enforces one `requires-python`, the intersection of its members' values, and has one environment.

## Constraints

- Never sync or provision the run copy's Python environment yourself. An unprovisioned environment leaves gate 13 `BLOCKED`, which an unattended run passes, and a sync turns that into a failure.
- An adopter checkout set up before this branch must get a clear message and a route forward from `doctor`, provisioning or the walker. It must not fail without saying why.

## Not this branch's work

- The `devscene-run-report` package, the move of the run summary's `write` verb into it, and the flow host's `report` script rename to `devscene-run-reports`. That is `refactor_run_summary_package`.
- The flow host's scope wording and its conventions documents.

## Done when

- The shipped packages are named in one list, and every place that stages, copies, write-protects, checks or provisions them reads that list. A test that adds a third fixture package to the list shows it staged, provisioned and importable with no other edit.
- The shell side's package names and `PYTHONPATH` are built from a mirror of that list, and the mirror test holds the two equal.
- An adopter's `<scriptsDir>/python/` carries one workspace with one lock, and provisioning syncs every member into the one environment.
- `devscene-flow-walker`, `devscene-run-driver` and `devscene-run-summary` all run through `hr_flow_host_exec` from a freshly provisioned fixture.
- A lock that no longer matches a member's dependencies fails provisioning with a message naming the re-lock command.
- A change to `graphscene`'s dependencies that the shipped lock does not follow fails a test, as the flow host's lock does today.


