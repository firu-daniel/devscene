"""DevScene's run reports: the run summary's `write` command, its renderer, its template and the
readers only the summary uses.

The rule: this package imports only the standard library, itself and `devscene_flow_host.records`
— never another part of the flow host, GraphScene or any other scene — and each module imports
the defining module of what it needs.

The package is three layers, `commands` over `render` over `records`, and an import only ever
points downward. The contracts in `pyproject.toml` hold the layers and keep `graphscene` out. The
package root exports nothing, because adopters never import this package: they reach it only
through `run-summary.sh`.
"""

__all__: list[str] = []
