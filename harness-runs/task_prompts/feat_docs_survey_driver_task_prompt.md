## Goal

Make the run driver run the docs phase's survey and commit its target list, so that a task run with the docs phase on starts an engine session for this phase only when there are documents to write.

Today the driver hands off at the docs entry whenever the docs phase is on. The engine session then does the survey and every closing step after it, even for a branch that needs no documentation.

## Decided

- 2026-12-19: the docs phase on the driver is built in two branches. This one covers the survey and the list. A later branch, `feat_docs_phase_driver`, covers writing, reviewing and committing the documents. Until then the engine session writes them, continuing from the list the driver committed.
- 2026-12-18: the check that skips the survey becomes a fixed list of non-product paths, and a branch that changed any path not on it is surveyed. A needless survey costs one agent session, while a wrong skip loses the documentation silently.
- 2026-12-13: the docs phase stays best-effort. No failure of the survey or of the list's commit blocks or parks the run.

## Not this branch's work

- Writing, reviewing or committing a document on the driver, the documentation index included.
- Running the user-review fix run's docs phase on the driver.
- The docs catalog run (`/devscene:branch-start-docs-autonomous`).

## Done when

- With the docs phase on and a product change on the branch, the driver surveys the branch, commits the target list and hands off at the docs entry. The engine session then starts at the first open target, without a second survey.
- When the survey finds nothing to write, the committed list says so with the reason, the docs entry is ticked, and the driver goes on to finish the run with no engine session.
- When the branch changed only paths on the fixed list, the same happens and no survey agent is started.
- A branch that changed one path not on the fixed list is surveyed.
- The engine session's docs phase, in the task run and in the user-review fix run, skips its survey by the same fixed list.
- A survey that fails, or a list whose commit is refused, is logged, the docs entry is ticked, and the run goes on. A refused list is not left behind in the working copy.
- A run resumed after the list was committed does not survey again.
- A run stopped between writing the list and committing it ends, once resumed, with exactly one committed section for that run.
- The run summary's docs line reads a list the driver committed as it reads one the engine session committed.
- With the docs phase off, a run behaves as it does today.
