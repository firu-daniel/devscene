### 2. Make the started-round record's mapping read-only

**Site:** `devscene-flow-host/src/devscene_flow_host/host/started_round.py` → `class StartedRound`, *"changes: Mapping[str, str]"*.

**Problem.** `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` requires a record read to be a frozen dataclass with *"its mappings read-only"*. `StartedRound` is frozen, but `changes` is a plain `dict`: `_decode` passes the parsed JSON object through, and `recorded_start` passes the `dict` that `_changes_outside` built. The `Mapping` annotation stops a type-checked write only. `TaskFilesRecord` (`host/task_files.py`), `TerminalRecord` (`host/terminal_record.py`) and the record in `host/planning_files.py` wrap theirs in `MappingProxyType` in `__post_init__`. Nothing mutates `changes` today, so no wrong result follows.

**Fix.** In `started_round.py`:

- [ ] Import `MappingProxyType` from `types`.
- [ ] Give `StartedRound` a `__post_init__` that runs `object.__setattr__(self, "changes", MappingProxyType(dict(self.changes)))`, as `TaskFilesRecord` does for `users`.
- [ ] Leave `write`'s `dict(started.changes)` as it is, since `json.dumps` takes no `MappingProxyType`. The comparison in `verdict_stands` needs no change.
- [ ] In `devscene-flow-host/tests/test_started_round.py`, add a case that writes a record, reads it back, and asserts that assigning a key on its `changes` raises `TypeError`.

**Verification:** `bash scripts/python-service.sh --package devscene-flow-host test tests/test_started_round.py`, the file this finding edits.
