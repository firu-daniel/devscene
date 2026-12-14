### Task 16 — Record the decisions in `docs/flow-graph-walker.md`

**Goal:** Add the dated record of this branch's decisions, so a reader of the older sections finds where the driver now stops.

**Depends on:**

- Task 6, the watcher's ready test, which now also takes `Dc`: the list is `A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f G Ds Do Dc`, fourteen entries.
- Task 8, `scrub_absolute_paths`' `roots`.
- Task 9, the block's format and the key reader, `host/clarification_digest.py`.
- Task 10, the three functions, `host/clarification_digest_step.py`.
- Task 12, `CLARIFICATION_DIGEST_PHASE`: the flow `task_clarification_digest`, owning `Dc`, narrating `[digest-drive] `.
- Task 13, the suite `devscene-flow-host/tests/test_clarification_digest_drive.py`.
- Task 15, which brings the sequence paragraph of `docs/watcher.md` up to ten rows and leaves out the new heading's citation.

**Where this task stops.** Dated **Decision** and **Changed** paragraphs are records of their day: add new ones after them and edit none. Date the new ones with the day the task is done. Record no figure, neither time, cost nor count of tokens.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`

**Work:**

- [ ] **A new section, `### Phase D — the clarification digest row`,** after `### Phase D — the improvement observations row`, opening with a dated **Decision** for `feat_clarification_digest_driver`. Each point has its **Reason:**
  - the driver quotes both files whole and dispatches no agent, because a script can carry an exchange but cannot summarise it;
  - a block has no **carries beyond this branch** line, because that needs judgement and nothing reads it;
  - the heading is the bare key and the quoted text sits between markers inside a longer fence, with a numbered source where the text holds its own end marker, so no quoted line can hide a block or stand for one;
  - only this machine's paths are rewritten, and a route of the project is left alone unless its first segment is also a directory of this machine;
  - blocks already in the file are never rewritten;
  - a failed write or commit is logged and ticked, and only a refused tick parks; the question of such a park is raised after the digest, so it is not in it;
  - an engine session that finds `Dc` open writes today's format, so one file can hold both.
- [ ] **The hand-off and what has run.** State the hand-off, `D` after a `pass`, or `Dd` while the docs entry is open, and that it supersedes the one the observations section records. End with a **Not yet run.** paragraph: no real run has walked the row, and the flow host's suites hold the behaviour with the agent runner stubbed.
- [ ] **The two dated lists.** Add a **Changed** paragraph after the last one under **The phase table.** (ten rows), and after the last one of the ready test (`Dc` taken, with the new off reason quoted from `cli/templates/scripts/autonomous-watcher.sh` → `PLANNING_DRIVER_OFF_REASON`).
- [ ] **The watcher document's citation.** In `docs/watcher.md` → **The sequence: the driver, then the engine session, in one launch subshell.**, add `### Phase D — the clarification digest row` after the observations row's heading in the list of headings it cites.

**Verification:**

- `git diff docs/flow-graph-walker.md` shows added lines only.
- The off reason quoted matches the literal in `cli/templates/scripts/autonomous-watcher.sh`.
- Each module, constant and suite the section names exists: `git grep` finds it.
