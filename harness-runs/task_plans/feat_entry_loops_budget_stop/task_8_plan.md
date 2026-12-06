### Task 8 — Read the readiness index and `layers[]` into records

**Goal:** Give the flow host two record readers the loop needs. One reads a readiness index's `## Phase 2 Readiness — Ordered Fix List` into plain entries — each entry's word, id, mark, title and layer tag — as the commit wrapper's library reads that section. The other reads `devscene.config.json` → `layers[]` into `HarnessConfig`, so the loop can turn a layer tag into the path and conventions document the implementer is dispatched with.

**Where this layer stops.** Both are `records` readers: they return values and decide nothing (`.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`). Which entry is a unit's, which layer runs next and what is dispatched are **Task 10's** and **Task 11's**, in `host`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/readiness.py` (new)
- `devscene-flow-host/tests/test_readiness.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/config.py`
- `devscene-flow-host/tests/test_config.py`

**Work:**

- [ ] `records/readiness.py` reads as `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_entry_find`, `ucl_open_besides` and `ucl_short_title` read an index, and its docstring names those three. The docstring opens on *"The rule:"*: the section runs from the line equal to `READINESS_HEADING` to the next line opening `## `, and an entry is a line of the shape given below. It then carries a *"Deliberately not checked"* list naming at least: no entry is chosen here (that is `host/entry_loop.py` → `first_open_unit`, Task 10); `ucl_normalise`'s character drops are not applied to `title`. Its `Final` constants are `READINESS_HEADING = "## Phase 2 Readiness — Ordered Fix List"` (the same literal as `UCL_READINESS_HEADING`), `ENTRY_WORDS = ("Task", "Finding", "Test")`, `LAYER_TAG = "_(layer:"` and `POINTS_TAG = "_(points:"`.
  - `@dataclass(frozen=True) class ReadinessEntry` holds `word: str`, `id: str`, `open: bool`, `title: str`, `layers: tuple[str, ...]` and `position: int`, its 1-based place among the section's entries.
  - `read_readiness(path: Path) -> tuple[ReadinessEntry, ...]`. The section starts at the line equal to the heading and ends at the next line opening `## `. An entry line is digits, then `. [ ] **<word> <id>** — ` or `. [x] **<word> <id>** — `, where `<word>` is in `ENTRY_WORDS` and `<id>` matches `[A-Za-z0-9.]+`; every other line is skipped.
  - `title` is the text after `** — ` with each `_(layer: …)_` and `_(points: …)_` tag removed and the result trimmed, as `ucl_strip_tag` removes them, without `ucl_normalise`'s character drops.
  - `layers` is the first `_(layer: …)_` tag's value split on `,` with each part trimmed, `()` when there is no tag.
- [ ] `read_readiness` errors: an absent file is a `RecordError` naming the repo-relative path; text that is not UTF-8 is a `RecordError`; a file with no readiness heading is a `RecordError` `"<path>: no '## Phase 2 Readiness — Ordered Fix List' section"`. The module exports no function that picks an entry: choosing the loop's unit is `host/entry_loop.py` → `first_open_unit` (Task 10), as the ledger's `first_open_entry` lives in `host/phases.py`.
- [ ] `records/config.py`: `HarnessConfig` gains `layers: tuple[LayerConfig, ...]`, with `@dataclass(frozen=True) class LayerConfig: name: str; path: str; conventions: str`, read from `layers[]` in order, the serialized keys kept as attribute names. An absent `layers` key is `()`, so every configuration this suite already plants still reads. An entry that is not an object with three string values `name`, `path` and `conventions` is a `RecordError` `"devscene.config.json: layers[<i>] is not a {name, path, conventions} object"`. The docstring says no bash reader of `layers[]` exists; the shape is `schemas/devscene.config.schema.json`'s.
- [ ] `tests/test_readiness.py` opens on its rule, and plants indexes under `tmp_path`.
  - Two `**Task K**` entries, one ticked, read with their marks, titles and single layers.
  - A `**Finding 3**` entry tagged `_(layer: devscene-flow-host, general)_` reads `layers == ("devscene-flow-host", "general")`.
  - `[ ]` lines outside the section, and sub-step `- [ ]` bullets, are ignored.
  - One case per `RecordError`, asserting its exact message.

  `tests/test_config.py`: a planted `layers` list reads into `LayerConfig` values in order, a missing key reads `()`, and a malformed entry raises the exact message above.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_readiness.py` and `… test tests/test_config.py` pass.
- `records/readiness.py` imports nothing from `graphscene` (`.claude/context/devscene-flow-host.md` → *"`records` never imports `graphscene`"*).

**Deviations from plan:**

- `read_readiness(path)` takes no repo root, so the absent-file `RecordError` (`the readiness index '<path>' does not exist`, worded as `records/ledger.py`'s absent-ledger message) names the path as the caller passed it; it is repo-relative only when the caller passes a repo-relative path.
- `title` is trimmed of spaces only, as `ucl_trim` trims, and a stripped tag leaves a space in its place as `ucl_strip_tag` does; with no `ucl_normalise`, runs of spaces inside a title are not collapsed.
- The plan gives no message for a `layers` value that is not an array; `read_config` raises `devscene.config.json: layers is not an array` for it, and reads a `null` `layers` as `()`, as a `null` `stateDir` reads as absent. Both `layers` messages name `devscene.config.json` literally, as the plan's message does, not the full path the file's other messages carry.
