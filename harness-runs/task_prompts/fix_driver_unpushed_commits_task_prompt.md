## Goal

Fix headless runs whose commits change a file under `.github/workflows/`, so that a local run parks for a person to push those commits by hand and, once answered, continues to its end.

Today a push node of the run driver holds such a push and parks, but the run does not stay parked. A later plain push of the same run, such as the one that carries a report or a run record, is refused and recorded, and the watcher then marks the run `failed`. At the start of a row, a held push is only logged.

## Decided

- The guard stays as it is: no unattended push sends a change under `.github/workflows/`, and it is not softened. The run is what changes: it parks before its own pushes are refused, and asks for a hand push.
- 2026-12-24: a run in a GitHub Actions job is not parked for this. Nobody can push by hand from a job's checkout, and the commits are gone when the job ends. There the run ends as failed, as today, and its reason says which files caused it.
- A push refused because the commits carry a credential, or because they could not be checked for one, still fails the run at once.
- These graphs are unreleased. No fallback or migration is needed for a run already under way.

## Not this branch's work

- A push that fails for another reason, such as the network or a remote that moved. It stays non-fatal and is reported as today.
- The watcher's engine session, and the pushes an agent session makes itself. A later branch removes that session.
- Flows started from a terminal.

## Done when

- On each engine (task run, user-review round, docs catalog run), a local run whose unpushed commits change a workflow file parks wherever the driver meets it: at the start of a row, at a commit that carries its own push, and after the last entry, the end-of-run checks included.
- The park's question names the workflow files and says to push the commits by hand and then answer.
- The parked run stays `parked`. Nothing the driver or the watcher commits or pushes afterwards, the run's analytics included, marks it `failed` or leaves a push-refusal record for it.
- Answered after the hand push, the run continues where it stopped, repeats no finished work and reaches its end. This also holds when every ledger entry or checklist box was already closed at the park.
- Answered without the hand push, the run parks again and nothing is pushed.
- A run never ends as completed while the remote lacks its commits because their push was held.
- STOP, the kill switch and PAUSE behave as today for a run with a held push.
- In a job, the same change ends the run as failed, with the workflow files named in the reason.
- A run whose commits change no workflow file makes the same commits and pushes as today.
- The documentation says what a run does with such a change, locally and in a job.
