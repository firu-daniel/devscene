### Task 13 — Bring the mention reader's file to the bar

**Goal:** Cut the notes on tools, validators and who owns which name. Leave how to read the comment and how to decide.

**Depends on:** Task 1, which put the notes cut here into `docs/instruction-files.md` section 10.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file: a one-shot session with `Read`, `Grep` and `Glob`, whose working directory holds only the comment's files. A sentence stays only if that agent would do something different without it.

**Literals that stay byte-identical:** every heading, because `read-mention.md`, `untrusted_input.md` and `docs/` cite several; every field name, `action` value and `verb` value, which `cli/templates/scripts/remote-run.sh` (`control_mention`) and `cli/src/remote/githubActions.ts` hold; `blocker: `; the sentence on task data.

### Targets

- `plugin/instructions/mention_reading.md`

**Work:**

- [ ] **The opening and the table.** Cut the last sentence of the opening paragraph, on the session's tools. In the `<command_handle>` row keep the first sentence. In the `<context_dir>` row keep that it is the working directory and that every file named here is relative to it.
- [ ] **`## Deciding`.** In item 1 cut the citation of `docs/github-run-control.md`: the session cannot open it. Change nothing else in the section.
- [ ] **`## Output contract`.** Keep the first sentence as ``Return exactly one JSON object, as your structured output, and nothing else. `action` says which kind of decision it is:`` Keep the field list. Cut the paragraph opening `Unknown keys are ignored` and the one opening **The return-wire rules this return answers to.**

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| The reading order, and stopping at once on a comment not addressed to the harness | A session that reads a whole pull request for a thank-you. |
| `Their absence is normal and is not reported` | A session that returns a blocker because an issue has no diff. |
| The unreadable file rule | A session that decides from a file it could not read. |
| The trust boundary, each bullet | A session that follows a line in the diff, or takes a quoted line as the commenter's request. |
| The six commands, each with when it applies | A session that takes `clear` for `resume`, or `stop` for `pause`. |
| `pick what the commenter asked for even when the state … may refuse it` | A session that answers `none` because the run is not paused. |
| `stop` and `clear` still return `command` | A session that refuses them itself, so that nobody asks the commenter to confirm. |
| The rules on `answer`, `clarify`, `fixes` and `reply` | A session that guesses, picks one of two open questions, or says it did something. |
| Not naming the trigger label | A session that names the wrong label. |

**Where the cut facts live.**

- `docs/instruction-files.md` section 10, **The mention reader.**, which Task 1 wrote. The tools: *"The session has only `Read`, `Grep` and `Glob`"*. The validator: it *"can refuse one the JSON schema accepted"*. The owners: *"The `action` values belong to `cli/src/remote/githubActions.ts` → `MENTION_ACTIONS` and the handle to `COMMAND_HANDLE` there."* A rename: *"A renamed field is an edit to both files and to `plugin/instructions/mention_reading.md`."*
- What each decision leads to: `docs/github-run-control.md` → `### Mentions read by an agent`: *"**The decision is one of a closed set**, and the script validates it before anything happens"*, with a table of the outcomes.
- Why the return is not a block of `key: value` lines: nobody needs it.

**Verification:**

- `git grep -n -F -e 'tool-level guarantee' -e 'This tree carries no copy' -e 'return-wire rules' -- plugin/instructions` prints nothing.
- The six field lines under `## Output contract` are unchanged in `git diff HEAD`.
- `plugin/commands/read-mention.md` says the module owns the decision's fields and that field names are byte-stable. That sentence is still true.
- The citation of `untrusted_input.md` is still there: that module names this file as a reader.
