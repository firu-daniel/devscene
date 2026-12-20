### Task 12 — Ask about a spent review limit by fix, layer and review file

**Goal:** Make the question a stopped fix raises say everything a person needs, and make the limit question readable by the next drive.

**Depends on:** Task 7, whose `review_limit_line(layer, file)` gives the line `Review limit: <layer> — <review file path>`. Task 11, whose `LoopOutcome.failed_review` is a `FailedReview(unit, layer, file)` or `None`. Task 9, whose row names a fix `Finding <K> of user-review round <n>` in a park.

`act_on_loop_exit` (`host/loop_exits.py`) already writes a park for every stop. It names the node, the reason and the unit, and quotes the implementer's or reviewer's blocker or the failure. The limit stop names neither the layer nor the review file. The next drive counts again from the number in the limit line, so the line must be there.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`
- `devscene-flow-host/src/devscene_flow_host/host/fix_item_row.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_templates/review_limit.md`, `fix_item_note.md` (new)
- `devscene-flow-host/tests/test_loop_exits.py`, `test_fix_item_row.py`

**Work:**

- [ ] A `Stop` with reason `cap` at the node `limit` or `review`, on an outcome with a `failed_review`, adds `review_limit.md` before the question: the limit line on its own line, then a sentence that the layer's reviews failed as often as the limit allows, that the file holds the latest one, and that an answer starts the limit again for this layer. A `cap` stop at `advance`, which is about too many layers, does not get it.
- [ ] `LoopRow` gets `park_note: str = ""`, the name of a template in `loop_templates/`. When set, every escalation park of that row carries its text before the question. `fix_item_row` sets `fix_item_note.md`: `The fix starts again from its first layer once this is answered, and its uncommitted edits are undone. Commit any change of your own, to the fix plan too, before you answer.`
- [ ] The park's first line stays the one `loop_templates/escalation_park.md` gives, since the answers are matched by it. With no `park_note` and no limit stop, every park stays byte for byte what it is today.
- [ ] Tests: the whole text of a limit park; an implementer blocker, a reviewer blocker and an agent failure, each with its reason; a limit park read back by `escalation_unit` and `parse_review_limit`; a task row's parks unchanged.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_exits.py`, and the same for `tests/test_fix_item_row.py`, pass.
- Both texts are template files, and neither is held as a string in code.

**Deviations from plan:**

- Two files outside the target list changed: `host/loop_templates/escalation_park.md` gains the `<limit><note>` slots on its second line, its first line unchanged, and `host/loop_prompts.py` holds the two new template names beside the others.
- **Assumption:** the fix note also goes on a `branch_gone` park at `push` or `close_push`, because the task says every escalation park of the row carries it. There the fix has already landed, so "starts again" does not describe it. Reversible: it is one condition in `host/loop_exits.py` → `_note_text`.
