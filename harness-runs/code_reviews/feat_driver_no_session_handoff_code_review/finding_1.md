### 1. An answer to a generic failure park at `switched_off` skips the documents without the docs-phase question ever being asked

**File:** `devscene-flow-host/src/devscene_flow_host/host/docs_phase_off.py` (`DocsPhaseOff._settle`, `DocsPhaseOff._answers`) — "if answers <= self._used:"
**Class:** Wrong behaviour
**Failure:** If a person repairs an unreadable `devscene.config.json` with `phases.docs` `false` and answers the park "A call failed at switched_off", then the run driver marks the docs entry `[-]` and records `docs=false` although the question about the docs phase was never asked.

`_settle` counts every answered pair raised at `<flow> switched_off` as the answer to the docs-phase question. That node raises two other kinds of park, though: `error` and `landed_wrong`, both with the generic texts of `host/call_failures.py`. When `settle` fails before the entry is marked — `read_config` cannot read the configuration, or `_ask` cannot read the ledger's `- phases:` line — the park says only *"A call failed at switched_off (settle_docs_phase_off)"*. It names neither what the run recorded nor the two ways on. Its answer is then taken as the decision to finish without documents.

The task prompt requires the opposite: a docs phase found off *"parks the run with a question that says what the run recorded, what the configuration says now, and how to continue with the documents and without them"*. This also settles the lead in `harness-runs/task_plan_reviews/feat_driver_no_session_handoff/review_2.md` → `## Incidental findings (not gating)`.

Confirmed with a probe over a planted run copy, run as `bash scripts/python-service.sh --package devscene-run-report probe harness-runs/scratch/branch_review_probe.py`. With an unreadable configuration, `settle` returned `Failed('agent', …not valid JSON)`; the written question was titled `# A call failed at switched_off (settle_docs_phase_off)` and did not contain `phases.docs`. After an answer and `phases.docs` `false`, the next `settle` returned `Completed('skipped')`, and the ledger read `docs=false` and `- [-] Dd. Docs`.

**Fix:** tell the two questions apart by the question's first line, as `host/graph_change.py` → `_graph_pairs` does, and let only an answer to the docs-phase question skip the entry. With the phase on, any unused answer still goes on, since nothing is left to decide.

In `docs_phase_off.py`, import `PHASE_OFF_TITLE` from `devscene_flow_host.host.docs_phase_off_park` and `read_pair_text` from `devscene_flow_host.records.clarifications`, then:

```python
    async def _settle(self) -> Completed:
        answers, decided = await asyncio.to_thread(self._answers)
        if await asyncio.to_thread(self._entry_skipped):
            self._used |= answers
            await self._put_back()
            return await self._commit()
        config = await asyncio.to_thread(read_config, self._repo_root)
        live = config.phases[_DOCS_PHASE]
        if live is None:
            asked = await self._ask(live)
            self._used |= answers
            return asked
        if live:
            if answers <= self._used:
                return await self._ask(live)
            self._used |= answers
            return Completed(PHASE_ON_OUTCOME)
        if decided <= self._used:
            asked = await self._ask(live)
            self._used |= answers
            return asked
        await self._put_back()
        await asyncio.to_thread(
            skip_docs_phase, self._repo_root, self._state_dir, self._branch, self._entry
        )
        self._used |= answers
        return await self._commit()

    def _answers(self) -> tuple[set[int], set[int]]:
        """Every answered pair of the node, and those of them that answer the docs-phase question."""
        answers: set[int] = set()
        decided: set[int] = set()
        for pair in read_answered_pairs(self._repo_root, self._state_dir, self._branch):
            if not raised_at_switched_off(pair, self._flow):
                continue
            answers.add(pair.index)
            first = read_pair_text(self._repo_root, pair.question).split("\n", 1)[0]
            if first.removesuffix("\r") == f"# {PHASE_OFF_TITLE.format(node=SWITCHED_OFF_NODE)}":
                decided.add(pair.index)
        return answers, decided
```

Marking the failure park's pair as used when the question is asked is what lets `run_docs_row` report it as consumed, so the watcher archives it.

Update the module docstring to match:
- In the first bullet of *"The rule:"*, say that an answer to the docs-phase question is a pair whose question's first line is `# ` + `PHASE_OFF_TITLE`, and that a pair answering another park of the node never skips the entry.
- In step 3, `True` needs any unused answer of the node, `False` an unused answer to the docs-phase question.
- In the `used_answers` bullet, add that step 4 takes the node's pairs when it asks with the phase off.

Tests, in `devscene-flow-host/tests/test_docs_phase_off.py`:
- `_Run.answer` plants the title `# Q`. Give it a `title` keyword defaulting to `The docs phase was found off at switched_off`, so the existing cases answer the docs-phase question.
- Add a case for `Dd` and `R5d`: the only answered pair is titled `A call failed at switched_off (settle_docs_phase_off)` and `phases.docs` is `false`. `settle` returns `run.asks("true", "false")`, the ledger is unchanged, there is no wrapper call, and `used_answers` is `(1,)`.
- Add the same pair with `phases.docs` `true`: `settle` returns `Completed("phase_on")`.
- Add a case with that pair and a second one answering the docs-phase question, `phases.docs` `false`: `settle` returns `Completed("skipped")` and `used_answers` is `(1, 2)`.

`test_docs_survey_step.py` → `_answer_both_flows` also plants `# Q`, but its case has the phase on, so it needs no change.

Run `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_phase_off.py`.
