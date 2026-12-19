### Task 10 — Bring the docs-catalog loop's pause, commit and closing sections to the bar

**Goal:** The commit section explains the sandbox and the guards at length. Leave the two calls, how to spell them and what each exit asks for.

**Depends on:** Task 9, which edited the first half of this file.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**.

**Literals that stay byte-identical:** every heading, `## Commit mechanics (single source of truth)` above all, which five files cite; both fenced calls; both `PAUSED:` lines; `commit-on-branch.sh: committed <short_sha> on <branch>, but `; the `📌 Dispatch additions: …` line.

**`## Commit mechanics` is read by two other flows.** `docs_phase_instructions.md` and `dispatch_discipline_instructions.md` send their orchestrators here for how to spell a call, so the rule on spelling must stand without the rest of this file.

### Targets

- `plugin/instructions/docs_orchestration_instructions_autonomous.md`, from `## Honoring a PAUSE` to the end

**Work:**

- [ ] **`## Honoring a PAUSE`.** Keep: the check right after the STOP check, by the cited §2.2; the pause falls between entries; the three things to write or print; ending the session; never deleting `PAUSE`; a resume goes on at the first `[ ]`. Cut the parentheses on why and the two sentences on the usage window. In **Self-pause on API overload.** keep everything but the sentence opening `Unlike the usage pause`.
- [ ] **`## Commit mechanics`, the calls.** Keep that the wrapper is the only way to commit, the two fenced calls, and that the push is its own Bash call. Replace the two paragraphs after the push call with these rules: spell `<MAIN_REPO>`, `<repo_root>` and `<branch>` as the text each resolves to, with no `$` anywhere in the command; name `<MAIN_REPO>`'s copy of each wrapper, never the run copy's own; make each call the only command in its Bash call; put no `$(…)`, backtick, `|`, `>` or `<` in any argument, the subject included, quoted or not. One clause may say that a call breaking any of these is refused, or runs where it cannot commit.
- [ ] **`## Commit mechanics`, the push and the exits.** Replace the quoted note with ``**Issue the push whatever the commit returned.** Never wrap it in `if …; then … fi`: that call is refused.`` Then give the exits as a list: 0, committed; 1, an error to report, with its two special cases, the branch that moved, which leaves the paths staged, and the landed commit whose line opens as quoted, which counts as committed, is never reverted, and takes the same call once more, expected to exit 3; 2, a protected branch, to report; 3, nothing to commit. Keep: the subject alone goes after `--`, with no trailer; a failed push does not stop the flow; a landed commit is never repaired, by the cited step.
- [ ] **`## Hard boundary`.** Keep the three prohibitions and pushing only the run's own branch. In **Done summary** keep its contents, the disclosure line with its `none` form, writing the dispatch record once before the summary by this file's commit rules, going on when that fails, and stopping. Cut the bracketed restatement of the commit rules and `which that section owns in full`.
- [ ] **`## What you must NOT do`.** Keep the four bullets. Cut the reason that ends each: `none apply to prose`, `the docs flow touches no runtime`, and in the last one everything after ``mark it as the writer's `⚠️ unverified` does``, worded as ``Do **not** park to ask a human: an unverifiable claim stays as the writer's `⚠️ unverified` marker.``

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| Self-pause: not a `FAIL`, two re-dispatches, what to write | An orchestrator that counts an outage as a failed review, or retries for ever. |
| — never a `Monitor`, a long sleep or an ended turn | One that ends its turn to wait, which ends the run. |
| Literal spelling, no `$`, alone in its call | One whose commit is refused, or runs in the sandbox and cannot move the branch. |
| Naming the main checkout's copy | One that calls the run copy's own script, the natural path from its checkout. |
| Exit 1 with a moved branch | One that reads staged paths as a commit. This is the plain form of the wrapper, where that case is exit 1. |
| Exit 1 with a landed commit | One that commits the same entry twice, or reverts it. |
| The three prohibitions | One that opens a pull request when the list is done. |

**Where the cut facts live.** Why the main checkout's copy is used: `docs/instruction-files.md` section 4 and `docs/cli.md` §6. Why a compound call is refused: the header of `cli/templates/scripts/commit-on-branch.sh` (**WHAT IT NEVER DOES**, **MESSAGE ARGUMENTS**). How the usage window pauses and resumes a run, and that an overload pause waits for a person: `docs/watcher.md` → `## 4. Pausing, parking and the usage gate` and `docs/instruction-files.md` section 4. Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'allow-safe-compounds' -e 'usage-gated' -e 'headless trap' -- plugin/instructions` prints nothing.
- Both fenced calls and both `PAUSED:` lines are unchanged in `git diff HEAD`.
- Compare the exits with the header of `cli/templates/scripts/commit-on-branch.sh` → **LOUD-FAILURE CONTRACT**: they agree.
- A reader sent here by `dispatch_discipline_instructions.md` finds how to spell a call without reading another section.
