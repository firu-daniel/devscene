### 1. The graph-change gate reads a `Q1:`-labelled or decorated answer as neither `continue` nor `stop`, and re-parks

**File:** `devscene-flow-host/src/devscene_flow_host/host/graph_change.py` (`_answer_word`) — "return tokens[0].lower().removesuffix(\".\")"

`check_graphs` decides a graph-change park from `_answer_word(read_pair_text(worktree, change.answer))`: the first whitespace-delimited token of the answer's first non-blank line, lower-cased, with one trailing `.` removed. The park it answers is written by `write_park` with a `## Q1 — Continue on the new graphs, or stop the run?` section (`CHANGE_BODY`, `REASK_BODY`). The clarification channel lets a person address a question by its label: `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format` says *"Rulings address questions by `Q<k>`"*. `/devscene:branch-answer` and the GitHub route write the answer verbatim.

So the answers `Q1: continue`, `Q1 — stop`, `` `continue` `` (the body itself spells the word in backticks) and `**continue**` all reduce to `q1:`, `q1`, `` `continue` `` or `**continue**`. None of those is `CONTINUE_ANSWER` or `STOP_ANSWER`, so the gate consumes the pair and writes a new change park through `REASK_BODY`. The run stays parked until the person answers again with the bare word. Nothing is lost, because the re-ask is the designed path for an unrecognised word. But an answer written in the channel's own addressing form never takes effect, which costs one extra park round-trip on every such answer.

Confirmed by reading `_answer_word` and the channel-format section. No probe was executed.

**Fix:** let the word parser skip a leading `Q<k>` label and the decoration a person is likely to copy from the body, and leave every other rule unchanged. In `devscene-flow-host/src/devscene_flow_host/host/graph_change.py`, add `import re` and replace `_answer_word` with:

```python
_QUESTION_LABEL: Final = re.compile(r"q[0-9]+[:.)]?")
_WORD_DECORATION: Final = "`*_\"'"
_SEPARATORS: Final = frozenset({"-", "—", ":"})


def _answer_word(text: str) -> str:
    for line in text.split("\n"):
        tokens = [token.strip(_WORD_DECORATION).lower() for token in line.split()]
        tokens = [token for token in tokens if token and token not in _SEPARATORS]
        if tokens and _QUESTION_LABEL.fullmatch(tokens[0]):
            tokens = tokens[1:]
        if tokens:
            return tokens[0].removesuffix(".")
    return ""
```

Then make these edits:

- Update step 5 of the module docstring (*"the answer's word — the first whitespace-delimited token of its first non-blank line, lower-cased, one trailing `.` removed"*) so it also says that a leading `Q<k>` label (optionally followed by `:`, `.` or `)`), a lone `-`, `—` or `:`, and surrounding `` ` ``, `*`, `_`, `"` and `'` are skipped first.
- Update the matching sentence of `devscene-flow-host/README.md` → **The graph-change gate.**, *"the first word of that park's answer decides"*, in the same words.
- In `devscene-flow-host/tests/test_graph_change.py`, add one case per new clause. Each answers a planted change park and asserts the gate's `kind` (literal expected values): `Q1: continue` gives `accepted`; `Q1 — stop` gives `stop`; `` `continue` `` gives `accepted`; `**stop**` gives `stop`. Add `Q1: maybe` gives `parked`, so the re-ask still fires.

`devscene-flow-host/tests/test_graph_change.py` is the one test file this fix edits, so it is the only test file the fix runs.
