### Task 11 — Bring the autonomous planning fork's bindings and Overrides 2 and 5 to the bar

**Goal:** Cut the account of how the fork came to be built, the second statement of a value its own subsection gives in full, and the reasons behind resume rules. The reader is an unattended planning session, often a resumed one.

**Depends on:** Task 7, which edited this file's park, overload and Phase G passages. Leave those as they are. Task 12 owns Overrides 3, 4, 6 and 7 and everything after them.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host docs`, ignoring dated records under `docs/*-research/`. The known copies are under **Targets**; a further plugin copy gets the same edit here too, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

**Literals that stay byte-identical:** every heading; the case labels `(a)` to `(d)` and **Saved walk first.**; in case (a), each bold sentence saying which pairs are not appended, with its backticked origins and `is NOT appended to any writer dispatch`, and the sentence opening `Before Phase D, never open`; the citation of `untrusted_input.md` → `## The markers`; every wrapper call; the `PARKED:` and `PAUSED:` lines.

### Targets

- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- Copies, each for the named blocks alone: **OA** `plugin/instructions/plan_orchestration_instructions_autonomous.md`, **FA** `plugin/instructions/user_review_fixes_instructions_autonomous.md`, **WA** `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] **Opening and token table.** In all four autonomous forks, end the first paragraph at `the overrides that follow them.` and cut the paragraph opening `**This fork differs from the core only in`; every value it lists has its own row or override. In this file alone, cut the `<app_dir>` row: once that text is gone, no step of this file uses the token; confirm with a search of the file first.
- [ ] **Binding rows.**
  - `<escalate>`: keep the bold value, the pointer to the subsection, and that it reaches neither the STOP halts nor the cap halt. Cut the list of sites, which the core's own table gives. In WA, make the same cut, but keep that its own `MAX_TOTAL_DISPATCHES` cap hit is covered and a STOP halt is not.
  - `<ask>`, here and in WA: keep the bold value and the pointer.
  - `<existing_artifact_decision>`: ``A usable saved walk is continued first; otherwise take the cases of `## Override 2 — resumability` below. Never ask.``
  - `<reentry_command>`, here and in OA: the command alone. In FA: the command, and that it is the calling command the core's `## Setup (once per session)` step 2 names.
- [ ] **The two subsections.**
  - Reroute: keep what triggers each binding, that the ask-vs-assume policy is applied first to a blocker, and both entry-point bullets. Cut `The entry point determines which behavior applies; both are valid for this one engine.`, here and in OA. In the last paragraph keep only that neither binding reaches a STOP halt or the cap halt.
  - `### <terminal_handoff>`: cut the opening paragraph about the supervised value. In WA, replace it with `The core's steps 9–10 do not run in this flow:`, and change nothing else in that subsection. In the first bullet keep the convergence condition as a pointer to the core's `## Convergence`, and `proceed directly to implementation; do not pause or ask`. In the second, keep every item of the summary and the three literal `ui_test:` lines; cut the comments on why the fourth variant differs, keeping that it carries no writer's `reason`.
- [ ] **`## Override 2`.**
  - Opening: keep that it decides without asking, from which four inputs, the mapping of cases to outcomes, and the order `the saved walk, then (a), (b), (d), (c)`. Cut the comparison with the implement phase and with the core's step.
  - **Saved walk first.**: keep the three conditions, the fall-through, that the walk is never deleted or edited, and that every answered pair is appended to the writer's dispatch, including after a pause between `answered` and the dispatch. Cut the reasons.
  - Case (a): keep the trigger, what is appended, that answered questions are never re-asked, that an unaddressed one is parked again, and each exclusion with its test. Cut the account of when the watcher archives, which the channel section owns, from `Per the **consume-then-archive contract**` to `must not be re-processed.`, here and in WA's case (a).
  - Cases (b) and (d): cut `because Override 6 commits unconverged rounds`, and `, and Override 6 commits unconverged rounds` in WA's case (b), and the sentence on the walker's round numbering. Keep that `P1` alone, never a tracked file, means converged.
  - **The round cap's counter.**: keep that only a continued walk carries the counter over and that round files keep their numbers.
- [ ] **`## Override 5`.**
  - Ledger creation: keep when, from which template, the commit call, read-and-skip on a resume, and the `P0`, `phases:`, `remote-skipped:` and `[-]` content of that one write. Cut the comparisons with the user-review engine and the paragraph **What the idempotency rule then buys.**
  - Flip bullets: keep trigger, form and call for each entry, and never flipping a seeded `[-]`.
  - **Resume-from-ledger**: keep which entry skips which loop, `--entry` for each case, and that `[-]` is resolved. Cut the closing sentences on what Override 2 no longer infers.
  - **Honoring a PAUSE** and **Self-pause**: keep the steps, the path set, the kind, what `<n>` is, and the rules for a set.

**Not copies, so left alone in WA:** its `<existing_artifact_decision>` row and the rest of its `## Override 2` and `## Override 4`, which state that flow's own cases, round counters and per-round ledger.

**Verification:**

- `git grep -n -F -e 'This fork differs from the core only' -e 'both are valid for this one engine' -e 'commits unconverged rounds' -e 'is precisely the resume signal' -e "It is the command the core's STOP messages name" -- plugin` prints nothing.
- Every literal listed above is still present.
- Each of these still has one clear instruction: a resume with a usable walk, with a walk the ledger contradicts, with answers pending, with only excluded pairs pending, with `P1` done, with a draft and `P1` open, and with nothing on disk.

**Deviations from plan:**

- Kept in `## Override 2` and `## Override 5` because test comments quote them: "send the draft back through review — never rewrite it, never skip it" and "A `ledger:` line the walker prints again is re-applied" (`cli/test/flow-walker-resume.test.mjs`), and "on re-entry, if `P1` is `[x]` skip the task-plan loop" and "if all three `## Planning` entries are **resolved" (`cli/test/flow-walker-ui-and-reentry.test.mjs`).
