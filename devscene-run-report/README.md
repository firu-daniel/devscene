# devscene-run-report

**Who reads this:** a contributor changing this package. It owns what the package is, what it may depend on, its layers, and how its toolchain is run here.

## What it is

`devscene-run-report` is DevScene's reporting package, imported as `devscene_run_report`. It holds the run summary's `write` command, `devscene-run-summary`, with its renderer, its template and the readers only the summary uses. Recording an agent's report is the flow host's (`devscene-flow-host/README.md`).

It ships in the npm package under `dist/python/` beside the flow host and GraphScene, and `init` copies it under an adopter's `<scriptsDir>/python/`. Adopters never import it: they reach it only through `run-summary.sh`.

## What it may depend on

- **The package imports only the standard library, itself and `devscene_flow_host.records`** — never another part of the flow host, GraphScene or any other scene — and each module imports the defining module of what it needs.
- **The tests stay inside the same boundary, widened only by the `dev` dependency group and the suite's own support modules** — never another package's tests. Reading a tracked file of another layer as test input is not an import and stays allowed.

## The layers

| Layer | Path | Holds | May import |
|---|---|---|---|
| `commands` | `src/devscene_run_report/commands/` | The command line over the summary | `render`, `records`, `devscene_flow_host.records`, the standard library |
| `render` | `src/devscene_run_report/render/` | Rendering and writing the summary | `records`, `devscene_flow_host.records`, the standard library |
| `records` | `src/devscene_run_report/records/` | The readers only the summary uses | `records`, `devscene_flow_host.records`, the standard library |

Imports point down only, and nothing imports `graphscene`. The contracts `devscene-run-report-layers` and `devscene-run-report-no-graphscene` in `pyproject.toml` hold this. The package root exports nothing (`__all__ = []`), because adopters never import it.

## The command line

```
devscene-run-summary write <branch>
```

- `write` reads the task run's phases, its review facts and the run reports record, appends the task-run section to `<stateDir>/run_summaries/<branch>.md` once, and prints `written: <path>` or `unchanged: <path>`, the repo-relative summary path, then the section verbatim.

| Exit | Meaning |
|---|---|
| `0` | The output above |
| `1` | A usage refusal: any command line other than `write <branch>` |
| `2` | A fault: not inside a git repository, a `RecordError` from `read_config`, any other `OSError`, or `internal error: <type>: <message>` |

Every non-zero exit writes one `run-summary: <cause>` line on stderr and nothing on stdout.

Callers reach it through `run-summary.sh write <branch>`, which launches it with `hr_flow_host_exec`.

## Running the toolchain

Every command goes through `scripts/python-service.sh`, run from the repository root.

Lint:

```
bash scripts/python-service.sh --package devscene-run-report lint
```

Typecheck:

```
bash scripts/python-service.sh --package devscene-run-report typecheck
```

Test:

```
bash scripts/python-service.sh --package devscene-run-report test
```

`test` forwards paths to `pytest`, relative to `devscene-run-report/`:

```
bash scripts/python-service.sh --package devscene-run-report test tests/<file>.py
```

## Gating

The package is gated by gate 13's legs 13k–13m ([`docs/development.md`](../docs/development.md) → `## 5. Verifying a change`).
