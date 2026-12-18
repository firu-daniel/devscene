### Task 5 — Bring the return contract, run reports, main-checkout fallback and probe route to the bar

**Goal:** Cut the maintainer notes and explanations from four short shared modules, keeping every step an agent runs.

**Depends on:** Task 1 (the citer lists are in `docs/instruction-files.md` → `## 1. Who cites each shared module`), Task 2 (the clone-check notes are in its `## 5. Main-checkout resolution`), Task 3 (no test reads the lists from these files any more) and Task 4 (the sentence closing each list is gone).

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on.

### Targets

- `plugin/instructions/agent_return_contract.md`
- `plugin/instructions/run_reports.md`
- `plugin/instructions/main_repo_resolution.md`
- `plugin/instructions/probe_route.md`

**Work:**

- [ ] **`agent_return_contract.md`.** Remove the body of `## Who may cite this`; the heading line stays, because `docs/structured-agent-returns.md` cites it. In `## Reading a return` step 2, replace the sentence about Claude Code rewriting `<` with: ``When parsing, read each `<\` whose next character is not `"`, `/` or `\` as those two literal characters, not as a JSON escape.`` Keep the sentence after it. Nothing else changes.
- [ ] **`run_reports.md`.** Delete the section `## Who may cite this`, heading included: no file cites that heading. Reword item 5's last sentence to `Do not retry a refused commit: the next run-reports commit carries the record.` and item 6 to `**No question, no finding.** Raise neither over a recorded entry, and change no route for one.`
- [ ] **`main_repo_resolution.md`.** Cut the opening's second sentence (a reader whose `printenv` printed a path never opens the file) and the paragraph on why the rule is its own file. Delete the section `## What this repeats of the outer loop's clone check, and what it drops`, heading included. Remove the body of `## Who may cite this` and keep its heading line, which `docs/sandbox-verification.md` cites. In `## The fallback`, cut the explanations only: why `ENOTDIR` occurs, `it never gives a wrong answer`, and F4's `which shows … is a directory`.
- [ ] **`probe_route.md`.** Delete the section `## Who may cite this`, heading included. In **The package-environment form.**, cut the explanation of `PATH` and state the rule: a `.py` probe that imports a package's declared dependency runs through the probe form of the wrapper that the owning layer's conventions document names. Keep the condition that the wrapper's usage states such a form, and that its refusal is a probe you could not run. In `## A reviewer's probe`, replace the sentence opening `Its probe file under` with: ``You may write your probe file under `<state_dir>/scratch/` even where your definition limits what you write, or has a `PASS` save only the review file. Write no other extra file.`` Cut the sentence after it about the review's commit.

**Kept, and who needs it:**

| Kept text | Agent that goes wrong without it |
|---|---|
| `agent_return_contract.md` → `## Resolved values`, its one sentence | An orchestrator that meets `<escalate>` here and looks for a value in this file. `.claude/context/plugin.md` also quotes its opening. |
| `## Reading a return` step 1, whole | An orchestrator that parses the frame, the notice or the trailer as part of the reply and re-dispatches a valid return. |
| `## A return that fails the check`, whole | An orchestrator that records a failed return, or retries without a limit. |
| `run_reports.md`, the `<repo_root>` row: the root comes from a bare `git rev-parse --show-toplevel`, spelled as a literal path | The engine session, which would write the return object under another checkout, or put a placeholder in the commit call. |
| The same row: never embed the `$(…)`, never carry it in a shell variable | The engine session, whose command with a substitution is refused, or whose variable is empty in the next Bash call. |
| `run_reports.md` items 1 to 4 | The engine session, which would record the wrong return, write the `Agent` result instead of its object, or have the commit refused over a `$`. |
| The run-every-command-bare paragraph, the stop sentence and F1 to F8 | A command in a run clone with the variable unset, which would otherwise act on the clone as if it were the main checkout. |
| `A probe file never sits in the source tree … a probe that proves a check becomes a committed test` | An implementer that plants a file to prove a check and deletes it before the commit. |
| `Record the command and what the probe showed, never a pointer to the file` | A reviewer whose finding points at a file that is never committed. |
| `## A confirmation you did not execute` | A reviewer that reports a finding it only read as if it had run it. |

**Verification:**

- `git diff HEAD` on the four files removes three headings only: the two `## Who may cite this` named above and `## What this repeats …`.
- The stop sentence's opening, `cannot resolve the main checkout — `, and the exact phrase `a probe that proves a check becomes a committed test` are unchanged.
- Every token in each `## Resolved values` table is used in that file outside its own row. Drop a row that is not.
- Each removed note is in `docs/instruction-files.md`. Keep a note that is not there in its plugin file, and name it in the return. Do not edit the document.

**Deviations from plan:**

- The last `**Verification:**` bullet keeps a note that `docs/instruction-files.md` does not hold, while `**Work:**` names three such explanations as cuts. `**Work:**` was followed, so these are gone from the plugin files and are not in that document: why `<\` appears in a return (`agent_return_contract.md`), why F2's read answers `ENOTDIR` in a linked worktree (`main_repo_resolution.md`), and that `scratch-run.sh` runs a `.py` file under the `python3` on `PATH` (`probe_route.md`). The rule each one explained is kept.
