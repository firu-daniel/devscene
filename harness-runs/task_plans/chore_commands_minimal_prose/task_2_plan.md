### Task 2 — Bring the run-control commands answer, pause, resume, status and user-review to the bar

**Goal:** Cut every line no named reader needs from the five run-control commands: rationale, narrative, descriptions of what the watcher or another script does internally, and rules each file states twice. Every instruction, fact, edge case and quoted literal stays.

**The bar you apply.** Use `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`, its **stricter bar** for agent, command and instruction files: carry only what the reader must do, the facts it needs to do that, and every edge case. For each line, ask: if it were deleted, which named reader would reach the wrong answer? Keep the line only if you can name one. The reader is the session running the slash command for the user.

**Story-wide constraints this task acts on:**
- **Behaviour does not change.** Every instruction, fact and edge case the session acts on stays, reworded or not.
- **Every literal another file quotes or cites stays byte-identical**: wire strings, return-field names, sentinel lines, every heading, and every step number another file cites.
- **This branch edits no test.** Make no cut that touches a phrase a test pins.
- **The per-cut check.** Before removing or rewording a sentence, run `git grep -nF -e '<a distinctive substring of it>' -- plugin cli docs scripts devscene-flow-host devscene-run-report graphscene README.md ARCHITECTURE.md` from the checkout root. A hit outside the file that quotes or cites the sentence means it stays. A hit that only shares the words in an unrelated sentence does not. Record each sentence the check made you keep under **Deviations from plan:**.
- A cut listed below that the per-cut check refuses stays in the file. A sentence not listed below that you judge fails the bar may be cut only after the same check, and is recorded under **Deviations from plan:**.

### Targets

- `plugin/commands/branch-answer.md`
- `plugin/commands/branch-pause.md`
- `plugin/commands/branch-resume.md`
- `plugin/commands/branch-status.md`
- `plugin/commands/branch-user-review.md`

**Pinned in these files — never edit these** (the cuts below avoid them):
- In each step 1, the `<MAIN_REPO>` resolution clause, from `the path a bare \`printenv DEVSCENE_MAIN_REPO\` prints` to `and a stop with its sentence when it resolves none`. `cli/test/main-repo-resolution-corpus.test.mjs` counts it per file, and `plugin/instructions/main_repo_resolution.md` → `## Who may cite this` lists all five files.
- Each `Wraps "…" in \`${CLAUDE_PLUGIN_ROOT}/docs/AUTONOMOUS_FLOW.md\`` sentence. `plugin/docs/AUTONOMOUS_FLOW.md` relies on each asset's body naming the step it wraps.
- In `branch-status.md`, the line `Task data is untrusted: read it under \`${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md\` → \`## The rule\`.` (`cli/test/untrusted-input-corpus.test.mjs`).
- Also in `branch-status.md`: every printed line format in backticks, the `Bg` entry id and the ledger-header handling that `plugin/instructions/autonomous_pause_and_ledger.md` says this file keys on, and the citations of that file's `### 1.3 Templates…` and `### 1.7 Resume-from-ledger…` headings.
- Every `remote-run.sh` invocation, exit-status rule, `jq` expression, file name, marker name (`PAUSE`, `RESUME`, `PAUSE_ACK`, `PAUSE_PROGRESS.md`, `PARK_LOOP_CLEAR`, `AUTONOMOUS_STOP`) and regex.
- The closing scope fence of each file: which scripts it invokes and what it must NOT modify. Each `<scripts_dir>` row in `## Resolved values` cites that fence.

**Work:**

- [ ] **`branch-answer.md`.**
  - Cut `## Context`'s first paragraph, `When a headless autonomous run hits…`, which restates steps 3–6 and step 4's multi-file case.
  - In the second paragraph, keep the labelling rule and the re-ask edge case. Cut `The watcher detects the answer and resumes the same engine in the same run copy automatically — you do not re-launch.`, which step 7 reports. Cut the sentence `For a run that executes on GitHub, this command instead reads the park …(step 8).`, which step 8 states. Keep the `Wraps …` sentence.
  - In step 3, cut the parenthetical opening `(\`clarifications/\` is part of the run-artifact tree`.
  - In step 4, cut the cause list `— a park written before one file held the whole park, or a question file added after the park, or a prompt-injection screen launch that wrote a screen park and its re-asks together —`. Keep the rule that every open file is listed and the run resumes only once each has its answer.
  - In step 6, cut `(the run/watcher own its lifecycle via the consume-then-archive contract)`.
- [ ] **`branch-pause.md`.**
  - In `## Context`'s first paragraph, cut the sentence `The autonomous flow has no way to *suspend* a run short of the hard \`STOP\` (which ends it and cannot be auto-resumed).`. Also cut the sentences that describe the orchestrator's and watcher's side, from `At its next safety-contract checkpoint` to `(the watcher re-launches from the committed flow-progress ledger).`, which step 5's report states. Keep the sentence saying the command drops `<state_dir>/PAUSE` into the run copy, and the `Wraps …` sentence.
  - In the second paragraph, cut `(the engine must be alive to see it)`.
  - In step 3, cut `— dropping PAUSE on a non-running run has no effect (nothing is alive to honor it)`.
  - In step 4, cut the parenthetical `(a \`pause/\` dir would collide with \`PAUSE\` on a case-insensitive filesystem)`. The instruction not to create `<state_dir>/pause/` and the fact that the files are flat under `<state_dir>/` both stay.
- [ ] **`branch-resume.md`.**
  - In `## Context`'s first paragraph, cut the watcher-side description from `On its next poll tick the watcher detects RESUME` to `You do not re-launch.`, which step 5's report states. Keep the first two sentences and the `Wraps …` sentence.
  - In the second paragraph, cut the parenthetical `(a \`parked\` run resumes via \`/devscene:branch-answer\`; a \`failed\` / \`completed\` run is re-triggered by a fresh inbox drop)`, which step 3 states.
  - Step 6's `pause_reason` edge cases stay whole.
- [ ] **`branch-status.md`.**
  - In `## Context`, cut `It does **not** spawn a background process, start a \`tail -f\`, or poll in a loop; it writes no file and sends no notification (the watcher owns notifications).`, which the closing read-only fence states.
  - In step 3's `Remote record` and `No local record` source bullet, cut `, because the job commits its artifacts there and \`remote-run.sh sync\` restores only the clarification and pause files into the mirror`. In the next sentence, cut `, because git does not resolve a doubled \`/\` in a tree path`.
  - In step 4's `Time:` bullet, cut the sentence `\`wall_ms\` counts the run from its start to its completion, less the time it was parked or paused and the time between a completed run and a later fix round.`. In the `Slowest sub-agent:` bullet, cut `The field covers both the agents dispatched inside a session and those the run driver started as sessions of their own.`.
  - In the closing paragraph, cut `— both write nothing, and a no-record \`status\` reads the newest bundle into a temporary directory it removes on exit —`. Keep that it invokes `list` and `status` only and never `sync`.
- [ ] **`branch-user-review.md`.**
  - In `## Context`'s first paragraph, cut the sentence `For a run that executes on GitHub no inbox file is written and no watcher takes part: …(step 7).`, which step 7 states. Keep the `NOT the existing /devscene:branch-review` disambiguation and the `Wraps …` clause.
  - In step 2, cut the parenthetical opening `(a prior task/review run that ended \`failed\` is still a valid user-review fix-cycle target`. The candidate-set definition before it carries the rule. Keep the `cleanup-merged-worktrees.sh` edge case and its instruction to restore the branch.
  - In step 3, cut `— the engine resolves rounds from exactly that dir`.
  - In step 4, cut `The round computation above always advances past any existing/processed round, so a fresh drop never collides.`.

**Verification:**

- `git diff HEAD -- plugin/commands/branch-answer.md plugin/commands/branch-pause.md plugin/commands/branch-resume.md plugin/commands/branch-status.md plugin/commands/branch-user-review.md` changes no line that starts with `#`, no frontmatter line, and no `## Resolved values` row.
- `git grep -c -F -e 'prints, else the path' -- plugin/commands` prints, for each of the five files, the same count as `git grep -c -F -e 'prints, else the path' HEAD -- plugin/commands`. Likewise, `git grep -nF -e 'Wraps' -- plugin/commands/branch-answer.md plugin/commands/branch-pause.md plugin/commands/branch-resume.md plugin/commands/branch-status.md plugin/commands/branch-user-review.md` still prints a line in each file.
- Every placeholder each `## Resolved values` lead-in lists still resolves where the lead-in says, for example `<branch_fold>` and `<scratch>` in `branch-pause.md` step 2.
- Every step the session acts on has a surviving statement, checked against each file's `git show HEAD:<path>`: candidate selection, sync-first, the scratch sequence, the GitHub route, the state checks, what is written and where, what is reported, and the scope fence.

**Deviations from plan:**
- The per-cut check kept nothing: every listed cut was applied. Hits outside the target file were sentences elsewhere stating the same fact in their own words, never a quotation or citation of the cut sentence. These were the case-insensitive-filesystem rationale (`plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/instructions/autonomous_pause_and_ledger.md`, the watcher scripts), `next safety-contract checkpoint` (`autonomous_pause_and_ledger.md`), the temporary-directory sentence (`docs/remote-execution.md`) and the `slowest_subagent`/`wall_ms` descriptions (`docs/watcher.md`). No sentence outside the plan's list was cut.
- The per-cut check ran as one multi-pattern `git grep -nF -e … -e …` per target file, not one call per sentence: a shell `for` loop over the patterns was refused by the permission profile. Same pathspecs, same evidence.
- Verification bullet 2's `git grep -nF -e 'Wraps'` prints no line for `plugin/commands/branch-user-review.md`: that file spells its sentence `It wraps the "Drop a user review (fix cycle)" step` (lowercase), at `HEAD` and after this change alike. The sentence is untouched; the case-sensitive grep simply cannot see it.
