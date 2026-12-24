## Goal

Change the run driver so that it carries every task run and user-review round to its end itself, and never hands one over to an engine session.

Today it still hands a run over in three cases: the gate launcher answers `in-session` because the repository turned the sandbox off, the docs entry stays open because the docs phase was found off or the committed target list cannot be read, or the ledger has an open interactive-test entry. The engine session then finishes the run, without the end-of-run checks.

## Decided

- 2026-12-19: the sandbox stays a setting, on by default, that a repository can turn off with `sandbox.optOut`. With it off, the driver runs the gates itself, unsandboxed. With it on, nothing a run wrote executes unsandboxed in a headless run.
- 2026-12-24: a docs phase found off while the run's docs entry is open parks the run. The run recorded the phase as on, and the completion check already refuses to finish over that difference.
- 2026-12-24: a committed docs target list that cannot be read never parks the run. The docs phase is best-effort, so its entry is closed with the cause recorded, and the run goes on.
- 2026-12-24: a headless run skips the interactive tests, also when its ledger still has their entry open.
- These graphs are unreleased. No fallback or migration is needed for a run already under way.

## Not this branch's work

- What the run watcher does with a hand-off, and its engine session. A launch whose driver is not ready still goes to an engine session. A later branch removes both.
- A push that is held or does not land.
- Flows started from a terminal, and the instruction documents they follow.

## Done when

- With the sandbox turned off, a task run and a user-review round each run every gate round on the driver, through to the end of the run. This includes the test fix plan, the test fixes, the next gate round and the park at the round cap.
- An unsandboxed round behaves as a sandboxed one does today on STOP, the kill switch and PAUSE, on a resume with a round in flight or finished, and when the round cannot be started or gives no verdict.
- Only the main checkout's own permission profile, with its sandbox turned off, leads to an unsandboxed round. With the sandbox on, a launcher that refuses, or a host that cannot start the sandbox, parks the run as today and runs no gate.
- A docs phase found off while `Dd` or `R5d` is open, by the driver or by the docs survey's agent, parks the run with a question that says what the run recorded, what the configuration says now, and how to continue with the documents and without them. An answered park continues either way, and the run can then finish.
- A committed target list that cannot be read closes `Dd` or `R5d`. The list keeps its content, the cause is in the run log and the run's observations, and the run summary does not report the documents as written.
- A headless run whose ledger has `E` or `R4` open starts no dev server and no browser, goes on to the next entry and finishes. Its run summary says the interactive tests were not run.
- A ledger with any other open entry that the driver does not run ends as a failed run whose log names the entry.
- In each of these cases the end-of-run checks a repository configures are applied before the run is finished.
- The driver's only hand-off, for every engine, is `next: done`.
- A run that meets none of these cases behaves as it does today.
- The documentation says what the driver does in each case, and no longer says that it hands a run over to an engine session.
