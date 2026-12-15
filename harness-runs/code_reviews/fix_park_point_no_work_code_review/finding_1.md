### 1. The host narrates a `park point landed:` clause for every park-point layer, where the unit loop states one per unit

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` (`EntryLoopExecutor._note`) — "self._notes.add(PARK_POINT_LANDED_PREFIX + cause)"
**Class:** Wrong behaviour
**Failure:** If the run driver walks a readiness entry whose `_(layer: …)_` tag names two layers and both `layer-implementer` dispatches return `park_point_landed`, then the unit's progress line carries two `park point landed:` clauses, where `plugin/instructions/unit_loop_core.md` → `## The unit loop` step 6 states exactly one, the first park-point layer's.

`plugin/instructions/unit_loop_core.md` → `## The unit loop` step 6 (this branch's Task 3) says of the new clause: *"It is added beside the one dispositioned or already-passing clause, never in its place; one such clause, the first park-point layer's in the same tag order."* The host (Task 4) adds the clause on every `park_point_landed` return with no per-unit memory:

```python
if outcome == PARK_POINT_LANDED_OUTCOME and isinstance(cause, str):
    self._notes.add(PARK_POINT_LANDED_PREFIX + cause)
    return
```

`UnitNotes.add` (`host/entry_loop.py`) appends unconditionally, so every park-point layer of the unit adds its own clause to the narrated `committed:` line. The module docstring cites step 6's *"One clause, one cause"* as the source of its clause memory, and the `dispositioned:` / `already passing:` clauses keep that memory through `_clause_unit`. The park-point clause has none.

**Fix:**

1. In `EntryLoopExecutor.__init__`, beside `self._clause_unit` and `self._clause`, add:

   ```python
   self._park_clause_unit: tuple[str, str, int] | None = None
   ```

2. In `_note`, replace the park-point branch with:

   ```python
   if outcome == PARK_POINT_LANDED_OUTCOME and isinstance(cause, str):
       unit = (entry.word, entry.id, self._notes.generation)
       if self._park_clause_unit != unit:
           self._park_clause_unit = unit
           self._notes.add(PARK_POINT_LANDED_PREFIX + cause)
       return
   ```

   A redo of the unit advances `UnitNotes.generation`, so the redo gets its own first clause, the same way the `_clause_unit` memory works.

3. In the module docstring's bullet that ends *"A `park_point_landed` outcome adds `park point landed: <cause>` beside any such clause, never entering or replacing it."*, change that sentence to: *"A `park_point_landed` outcome adds `park point landed: <cause>` beside any such clause, never entering or replacing it, once per unit: the first park-point layer's."*

4. In `devscene-flow-host/tests/test_loop_prompts.py`, add a case beside `test_a_park_point_clause_lands_beside_a_disposition_and_never_replaces_it`:

   ```python
   def test_only_the_first_park_point_layer_adds_its_clause(tmp_path: Path) -> None:
       root = _plant(tmp_path, _FINDING_INDEX)
       notes = UnitNotes()
       returns: dict[str, Mapping[str, object]] = {}
       inner = _Inner(Completed("park_point_landed"), Completed("park_point_landed"))
       executor = _executor(inner, root, notes=notes, documents=returns)

       returns["implement"] = {"outcome": "park_point_landed", "cause": "abc1234 chore: x"}
       asyncio.run(executor.run(_dispatch("layer-implementer")))
       returns["implement"] = {"outcome": "park_point_landed", "cause": "def5678 chore: y"}
       asyncio.run(executor.run(_dispatch("layer-implementer", layer=1)))

       assert notes.drain() == ("park point landed: abc1234 chore: x",)
   ```

   Then add *"only the first park-point layer of a unit adds it,"* to the file's header sentence that begins *"A `park_point_landed` return adds `park point landed: <cause>` beside that clause"*.

Verification: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_prompts.py`. The full suite runs in the Run gates phase.

- **Deviations from plan:** Step 2's local is named `park_unit_key` rather than `unit`, so it does not shadow the `unit` the dispositioned branch assigns below it in `_note` nor read as the module's imported `park_unit`; behaviour as specified. Adding step 4's header phrase pushed the test module docstring past ruff's 100-column limit, so its sentences from *"clause, never replacing it"* to the end were reflowed; wording otherwise unchanged.
