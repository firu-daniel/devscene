### Task 15 — Bring the shipped scripts and texts in line

**Goal:** The scripts' headers and the state directory's READMEs an adopter receives say that the flow host finishes a user-review round typed in a terminal, and offer no call that only its session used.

**Depends on:** Tasks 4 and 5: `run` and `returned` drive such a round to its end. It is handed to the session once at most, at `R4`. `action: done` then has no `next:` and names the summary, and a round gets no end-of-run checks. Task 14: `devscene-run-summary` refuses `put-back`.

**The session's report file.** Task 19 has the session write what only it knows of the interactive tests to `<state_dir>/scratch/session_report/<branch>/user_review_<n>.md`. Git ignores it. The session that finishes the round shows it to the user, and nothing removes it.

### Targets

- `cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/run-summary.sh`, `cli/templates/scripts/prompt-injection-screen.sh`, `cli/templates/scripts/README.md`
- `cli/templates/state-dir/clarification_digests/README.md`, `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/run_summaries/README.md`, `cli/templates/state-dir/scratch/README.md`
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/run-summary-script.test.mjs`

**Work:**

- [ ] `flow-walker.sh`, header only: the round runs to its last entry, `R5`, with the one hand-over at `R4`; the `done` row has `next: R4` alone for `user_review`.
- [ ] `run-summary.sh`, header only: no `put-back`; the flow host calls all three `write` verbs on every route. `outerLoopScripts.ts`: the comment on that row says that the flow host alone runs it, that no session's instructions issue it, and that `agentInvocable` stays `true` so the generated permission profile does not change. The value does not change.
- [ ] `prompt-injection-screen.sh`, header only: `devscene-flow-host/src/devscene_flow_host/host/clarification_digest.py` reads the `Raised by:` line and the re-ask heading, in place of the instruction file it names.
- [ ] The READMEs. `clarification_digests`: one writer, the flow host, and one form of block, with no instruction file named as the policy. `flow_progress`: the session of a typed round flips `R4` alone. `run_summaries`: no caller but the flow host, and it takes a refused section back out on both routes. `scratch`: the report file above as a fourth named exception. `scripts/README.md`: the same facts where it names these scripts.
- [ ] `run-summary-script.test.mjs`: the case on the verbs passed through no longer names `put-back`.

**Verification:**

- `git grep -nE "put-back <branch>|clarification_digest_instructions|R5c, or R5|first open ledger entry after" -- cli/templates cli/src cli/test`: no hit but the two corpus suites Task 17 edits.
- `git diff` of the three scripts touches comment lines only.
- No text says that a typed round gets end-of-run checks.
