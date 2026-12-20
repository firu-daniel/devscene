### 2. Give the screening record line one owner

**Sites**

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py` → `_SCREENED_LINE: Final = re.compile(r"  - screened: .+ sha256=[0-9a-f]{64}")`
- `devscene-flow-host/src/devscene_flow_host/host/screen_record.py` → `SCREENED_LINE: Final = "  - screened: {path} sha256={sha}"`

**Problem**

The branch adds `read_screened_lines` to `records/ledger.py` with its own spelling of the ledger's screening record line. `host/screen_record.py` already owns that form as `SCREENED_LINE` and writes the line from it. The package now spells one ledger literal twice: the writer in `host`, the reader in `records`. `write_round_ledger` depends on the two agreeing, since it carries a replaced ledger's records over through the reader. `records` may not import `host`, so the shared form has to live in `records`.

**Rule:** `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: a record's in-record literals are `Final` constants in the module that reads or writes them, "and other modules import them from there". `## The internal layers` of the same document fixes the direction: imports point down only, `commands` over `host` over `records`.

**Why Should Fix:** the two spellings agree today, so every record is carried over.

**Fix**

- [ ] Move `SCREENED_LINE: Final = "  - screened: {path} sha256={sha}"` into `records/ledger.py`.
- [ ] Build the reader's pattern there from that constant instead of a second literal, for example `re.compile(re.escape(SCREENED_LINE).replace(re.escape("{path}"), ".+").replace(re.escape("{sha}"), "[0-9a-f]{64}"))`. It must match exactly what the present pattern matches.
- [ ] In `host/screen_record.py`, import `SCREENED_LINE` from `devscene_flow_host.records.ledger`, keep `_RECORD_PREFIX` derived from it, and correct the docstring's `SCREENED_LINE` bullet to name the new owner.
- [ ] In `devscene-flow-host/README.md` → `## The layers`, move `SCREENED_LINE` from the `host` row's `host/screen_record.py` group to the `records` row's `records/ledger.py` group.

The existing cases in `devscene-flow-host/tests/test_ledger.py` and `devscene-flow-host/tests/test_screen_record.py` hold the behaviour. Their expected lines stay literals.
