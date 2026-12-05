### 2. `records/config.py`'s rule still says it reads three keys

**Site:** `devscene-flow-host/src/devscene_flow_host/records/config.py` → module docstring, `"The rule: `read_config` reads three keys, `stateDir`, `scriptsDir` and `phases`"`.

**Problem.** This branch adds `layers` to `read_config` (`_layers`, `LayerConfig`, `HarnessConfig.layers`), and the docstring appends *"It also reads `layers` into `LayerConfig` values in order"*, but the opening sentence of the rule still counts three keys. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` makes a module's *"The rule:"* paragraph the statement of the rule it holds, and `.claude/context/cli.md`'s companion principle (*"a header a review reads as a guarantee is worth exactly what the code under it still does"*) applies in spirit. It is a stale count in a doc comment, so it gives no step that fails — wording only.

**Fix.** Rewrite the opening as *"`read_config` reads four keys, `stateDir`, `scriptsDir`, `phases` and `layers`, …"* and fold the existing *"It also reads `layers` …"* sentence into it, keeping the statement that no bash reader of `layers[]` exists and that its shape is `schemas/devscene.config.schema.json`'s.
