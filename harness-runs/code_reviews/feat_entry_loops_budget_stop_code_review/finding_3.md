### 3. The flow host's README never names `read_unit_heading`, the `records` reader this branch added for a loop unit's heading

**File:** `devscene-flow-host/README.md` → `## The layers`, the `records` row ("`read_config` and `LayerConfig` (`records/config.py`), `read_readiness` and `ReadinessEntry` (`records/readiness.py`)"), and the **Records.** paragraph after the table ("`read_readiness` (`records/readiness.py`) reads a readiness index's").

**Problem.** The architecture review's Finding 1 fix added `devscene-flow-host/src/devscene_flow_host/records/unit_heading.py` (`read_unit_heading`, `HEADING_PREFIX`). It is the `records` reader `host/loop_prompts.py` → `loop_unit` now uses for a unit's `### ` heading. The README's `records` row lists the layer's readers by name and module, and this branch added `read_readiness` and `LayerConfig` to that row. It does not list `read_unit_heading`. The **Records.** paragraph describes `read_readiness` and `HarnessConfig.layers` but not the heading read.

The reader who reaches the wrong answer is the implementer of a phase's own item, wiring its row through `LoopRow.heading_in_index` / `detail_file`. Looking up in the README which `records` reader turns a detail file or an index into the unit's heading, that implementer finds none listed. The likely outcome is a second heading read in `host`: the boundary the architecture review's Finding 1 just moved into `records`. It is a sentence that describes the project and is now incomplete, so Should Fix.

**Fix.** In `devscene-flow-host/README.md`:

1. In `## The layers`, the `records` row, directly after "`read_readiness` and `ReadinessEntry` (`records/readiness.py`), ", insert "`read_unit_heading` and `HEADING_PREFIX` (`records/unit_heading.py`), ".
2. In the **Records.** paragraph, directly after the sentence ending "as `unit-commit-lib.sh` → `ucl_entry_find` reads the section.", insert:

   ```
   `read_unit_heading` (`records/unit_heading.py`) returns a loop unit's heading — the first line of a detail file opening `### `, or of the index opening `### <id>. `, without its `### ` — as `plugin/instructions/unit_loop_core.md` → `## The unit loop` step 1 derives it; no bash reader of it exists, and an absent file, text that is not UTF-8 or no such line is a `RecordError`.
   ```

This is a README edit and needs no test run.
