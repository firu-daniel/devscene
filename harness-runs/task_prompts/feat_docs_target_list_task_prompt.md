## Goal

Make the docs phase record its documentation targets as a committed list on the branch, tick each target in the same commit as its document, and continue from that list when a run resumes.

Today the survey's targets exist only in the session that ran it. A run that pauses or dies during the phase surveys the diff again and writes every document again, and nothing on the branch says which targets were written, which were skipped and why.

## Decided

- 2026-12-18: the docs phase on the run driver is split in two. This branch changes the docs phase the engine session runs today, in both the task run and the user-review fix run. A later branch, `feat_docs_phase_driver`, makes the driver walk the same list.
- 2026-12-18: a target that could not be written is closed in the list with its cause and is not tried again on a resume.
- 2026-12-13: the docs phase stays best-effort. No failure in it ever blocks or parks the run.

## Not this branch's work

- Running the docs phase on the run driver: a task run with docs on still hands off at the docs entry.
- The docs catalog run (`/devscene:branch-start-docs-autonomous`), its checklist and its commits.
- Giving the user-review engine's ledger a docs entry.

## Done when

- After the survey, the target list is committed on the branch before the first document is written.
- Each written document is committed together with its target's tick, so no commit holds one without the other.
- A run resumed partway through the phase starts at the first open target, without a second survey and without rewriting a finished document.
- A target whose writer fails is closed with its cause in the list, and the next target is still written.
- A document another document's review reports as missed joins the list and is written in the same phase.
- A user-review round's docs phase surveys every change made since the branch's last docs survey, commits made by hand included, or the whole branch when there was none, whatever list an earlier run left on the branch.
- The run summary's docs line tells apart documents written, targets skipped with their causes, and a survey that found nothing to write.
- With the docs phase off, a run commits no target list and behaves as it does today.
