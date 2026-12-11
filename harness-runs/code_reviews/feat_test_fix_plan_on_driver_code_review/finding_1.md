### 1. `FixPlanPromptBuilder` returns an earlier round's cached prompt to a later round's equal dispatch

**File:** `devscene-flow-host/src/devscene_flow_host/host/fix_plan_prompts.py` (`FixPlanPromptBuilder.__call__`) — "for built, text in self._built:"
**Class:** Wrong behaviour
**Failure:** If an answer-mode drive goes `answer` → `gate` (`FAIL`) → `revise` (returns `fixable` `0`) → `commit_plan` → `route` (`rerun`) → `resolve` → `gates` (`fail`) → `write` → `gate`, then the second `gate` dispatch sends `architecture-reviewer` round `j`'s `story_path`, `prompt_path`, `findings_folder` and `iteration` rather than round `j + 1`'s, so it reviews the committed round-`j` index and writes its review file into round `j`'s review folder.

`__call__` caches each prompt keyed only on the `Dispatch` and returns the cached text for any later equal `Dispatch`. A Run gates dispatch carries no round. Its `round_number` is `None`, its `passed` is `()`, and its `counters` hold only `iteration`. So two `gate` dispatches at `iteration` `0` in one drive are equal, whichever round each belongs to. `route`'s `rerun` edge resets `iteration` and returns to `resolve` inside the same drive, with the same builder instance (`host/run_gates_run.py` → `run_gates_row`, one `FixPlanPromptBuilder` per drive). Any gate dispatch at an `iteration` already used earlier in the drive therefore gets the previous round's text back. The same holds for a `write` or `revise` dispatch repeated across rounds within one drive. This also contradicts the module's own rule, *"Every dispatch derives the round anew"*. G.2 requires `<test_fix_review_index>` to be resolved *"immediately before **every** dispatch of this gate"* (`plugin/instructions/plan_orchestration_instructions_core.md` → `### G.2 Write and review the test fix plan`). The reused text can also point at a committed `review_<n>.md`, which the reviewer then overwrites.

Confirmed by a probe run through `bash scripts/python-service.sh --package devscene-flow-host probe <scratch file>`. The probe made one `FixPlanPromptBuilder`, built a `gate` dispatch at `iteration` `0` for round 1, committed round 1's index with a `Park answer consumed:` line so that `resolve_gate_round` named round 2, and built an equal dispatch again. Both calls printed `story_path: state/test_fix_plans/b_task_round_1.md` … `findings_folder: state/test_fix_plan_reviews/b_task_round_1/`. A fresh builder printed `b_task_round_2` paths. Whole-route reachability (`revise` returning `fixable` `0`, then the `rerun` edge) was established by reading the graph `cli/templates/scripts/flows/task_run_gates.graph.json` and `host/fix_plan_executor.py` → `_returned`. That route was not executed end to end.

**Fix:** key the cache on the round as well as the dispatch, so that only a retry of the same dispatch in the same round reuses its text. In `__call__`, resolve the round first and pass it into `_build`:

```python
def __call__(self, dispatch: Dispatch) -> str:
    gate_round = resolve_gate_round(
        self._repo_root, self._state_dir, self._branch, TASK_GATE_KEY
    )
    key = (dispatch, gate_round.number, self._memory.findings())
    for built, text in self._built:
        if built == key:
            return text
    text = self._build(dispatch, gate_round)
    self._built.append((key, text))
    return text
```

Type `self._built` as `list[tuple[tuple[Dispatch, int, str | None], str]]`. Make `_build` take `gate_round: GateRound`, imported from `devscene_flow_host.host.gate_rounds`, and use it instead of calling `resolve_gate_round` itself. Then amend the module docstring's sentence *"A dispatch equal to one built before returns its earlier text."* to *"A dispatch equal to one built before, in the same round with the same recorded findings file, returns its earlier text."*

Add one case to `devscene-flow-host/tests/test_fix_plan_prompts.py` that does what the probe did: one builder, a `gate` `Dispatch` at `iteration` `0` built for round 1, round 1's index then committed with a `Park answer consumed:` line, and the equal dispatch built again. Assert that the second prompt is the literal `story_path: state/test_fix_plans/b_task_round_2.md` block, written from G.2's dispatch block. Run only that file: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_prompts.py`. The full suite runs later, in the Run gates phase.

- **Deviations from plan:** The existing `test_a_repeated_dispatch_returns_its_earlier_text` recorded a different findings file between its two `revise` builds and expected the first text back. The fix puts the findings file in the cache key, so that test now asserted the opposite of the amended rule. I replaced it with `test_a_repeated_dispatch_in_the_same_round_returns_its_earlier_text`. That test builds a `gate` dispatch, plants `review_0.md` (which would move `next_review_index` to 1), and asserts that the second build returns the first text. The new round-2 case is `test_an_equal_dispatch_in_a_later_round_is_built_for_that_round`. It was not mutation-run against the old code. It rests on the finding's probe, which showed the old builder returning round 1's paths for the same sequence.
