### Task 14 — Bring the observations file's opening and logging rules to the bar

**Goal:** Leave when the step runs, what to note during the run, and what may be logged. Cut the arguments for each rule.

**Depends on:** Task 8, which edited the `<default_branch>` row, and Task 1, which put the maintainer notes into `docs/instruction-files.md` section 9. Task 15 owns `## Optimization observations — trip-wires, not reflection`, Task 16 the sections from `## Dispositioned units` to `## The entry format`, Task 17 the rest.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file: the orchestrator of an unattended run. A sentence stays only if that agent would do something different without it.

**Two passages are also read on their own.** Two start commands have the orchestrator read, at session start, only the bullet **Retained during the run, written at the end.** and the section `## What the orchestrator may log — rules`. Each must make sense to a reader who has read nothing else in this file.

**Literals that stay byte-identical:** every heading; the label **Retained during the run, written at the end.**; the rule numbers 1 to 8, because a fork names rule 3; the labels `# Run driver — <UTC ISO-8601 time>` and `# Task run (Phase D)`, which the run driver writes; the category name `silent-failure`; the citation of `plan_orchestration_instructions_core.md` → `### D.2 Done summary`.

### Targets

- `plugin/instructions/improvement_observations_instructions.md`, from the top to the end of `## What the orchestrator may log — rules`

**Work:**

- [ ] **The table and the opening.**
  - `<parity_vocabulary>` / `<reference_impl>`: cut the last sentence. Change no other row.
  - Replace the paragraph opening `A **terminal, best-effort intake step**` with ``At the end of the run, record the harness, workflow and architecture problems you **met during this run** in the branch's intake file.``
  - In the paragraph on your fork's Override and in **Placeholder resolution.** cut the mentions of `<per_unit_review>`. Task 15 removes its one other use. Keep the sentence on `<fix_round>`.
  - Delete the paragraph opening `**Worked examples are kept and generalized`.
- [ ] **`## Where it runs & the non-blocking rule`.**
  - Place: after the branch statistics and before the Done summary, where the Override says.
  - One write per run, with the pointer for the run driver. Cut the reason.
  - **Retained during the run, written at the end.**: ``Note each problem in this session when it happens, with its evidence as it stands then: the exact command and its failure, the dispatch that was redone, the phase that skipped, the file. Write nothing yet. Never rebuild evidence from memory at Phase D. The trip-wire entries need no notes: they are worked out at Phase D from files on disk.``
  - Delete the bullet opening `**These two passages arrive before the run`. The two commands say it.
  - Skipping: no observation and no tracked intake file means no file, no commit and no bullet. With a tracked file, enter the step and append only what this session observed; what the call then does is `## Commit mechanics`.
  - Best-effort: log any failure and go on to the Done summary, after the duties `## Commit mechanics` names.
- [ ] **`## The script-driven path — what the run driver writes`.** Keep everything.
- [ ] **`## What the orchestrator may log — rules`.** Cut the opening paragraph. Keep the eight rules, each as its instruction:
  - 1: never fix the harness, edit an agent or change a permission during the run; log and go on.
  - 2: only what happened in this run, with the evidence the text lists; no speculation and no opinion on architecture.
  - 3: at most 5 freely observed problems. Trip-wire entries do not count.
  - 4: never a gate, with the pointer.
  - 5: do not search the triage ledger for duplicates.
  - 6: take observations from the returns you already receive, the two named fields included; never ask a sub-agent to write this file.
  - 7: an optimization observation is a count or a comparison over this run's own dispatches, backed by files on disk; otherwise do not log it.
  - 8: never propose a structural change; say what happened; at most one line of hypothesis, labelled as one.
- [ ] **The paragraph on a gate run stopped, re-launched or lost.** Keep the three events and their pointer, noting them when they happen with the evidence listed, that a resumed session's first run form is no re-launch, one entry per event with its category and cost, and that these do not count towards rule 3. Cut the reason.

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| `<state_dir>` row | An orchestrator that meets a missing or wrong `stateDir`. |
| `<scripts_dir>` row: under `<MAIN_REPO>`, never repo-relative | One that calls the run copy's wrapper, which cannot commit. |
| `<MAIN_REPO>` row, each sentence | One that guesses a path when none resolves, or spells it through a variable. |
| `<repo_root>` row | One that writes `$REPO_ROOT` in the commit command. |
| **Placeholder resolution.**, both sentences | One that takes `<branch>` from the file that sent it here, or stops instead of reading its `## Setup`. |
| `## The script-driven path`, the driver creates the file, adds to it and commits it when each drive ends | One that finds a committed file it never wrote, and writes it anew or takes its entries for those of an earlier session of its own. |
| — how the driver's sections are headed, and the closing label after the last of them | One that cannot tell the driver's entries from its own, or appends between two driver sections. |
| — adding no entry for an occurrence a driver section already reports | One that logs the same stalled dispatch a second time, so that triage counts it twice. |
| — the two arms of `Do` | One that writes a second set of entries after the driver closed the step, or skips a step it owes. |
| — leaving the driver's sections alone, and the closing label | One that edits the driver's text or adds a label the driver's reader does not expect. |
| — ignoring `Do` in the user-review flow | One that skips its step because an earlier run's ledger closed `Do`. |

**Where the cut facts live.**

- Why the orchestrator notes problems at once, and that nobody else sees the whole run: `plugin/docs/AUTONOMOUS_FLOW.md`, the paragraph opening **The behaviour rules reach the orchestrator at session start**: *"The orchestrator is the only participant that sees a whole run end to end, and what it saw is on disk nowhere — an observation not noted **when it happened** cannot be reconstructed at the write."*
- That the two passages are read before the run: the same paragraph: *"Each unattended entry point therefore has its orchestrator read the retention duty and the may-log rules before its first phase runs"*.
- That a person folds the files into the ledger, and why repeats are useful there: the same file, **The shared half is a human's.**: *"a human on `<default_branch>` folds the intake files into it and closes entries there"* and *"Several runs independently reporting the same gap is priority signal, not noise."*
- Why the examples name real failures: `docs/instruction-files.md` section 9, which Task 1 wrote: *"because a category with no example is never assigned"*.
- Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'fluency is not evidence' -e 'Worked examples are kept' -e 'distracted orchestrator' -e 'These two passages arrive' -- plugin` prints nothing.
- Read the two passages alone: every rule in them can be followed without another section, apart from the pointers to Phase D duties.
- Each rule keeps its number.
- Each of these has one instruction: a run with nothing to note and no file; the same with a tracked file; a run with six problems; a problem that only a sub-agent's return shows.

**Deviations from plan:**

- The skip bullet also says to flip the ledger entry where the step owns one. The plan's wording names no file, no commit and no bullet only; without the flip, the task flow would leave `Do` open on a skipped step.
- Rule 8 keeps its four examples of a structural change, which the plan's wording omits: they tell a reader who has read only this section what the term covers.
