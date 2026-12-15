## Goal

Make the run driver write and commit a task run's clarification digest, with no agent, and resolve the run's clarification-digest ledger entry itself.

Today the driver hands off before this step, so every task run starts an engine session that rewrites each park's question and answer into the digest. A script can carry the same exchange without summarising it.

## Decided

- A script builds the whole digest on the driver path. No agent is dispatched for it.
- Each block carries the question file and the answer file verbatim, not summarised. The one change allowed to their text is the rewriting of this machine's own paths, as the improvement-observations file already does.
- The driver's digest has no **carries beyond this branch** line. That line needs judgement, and nothing reads it.
- The engine session keeps today's entry format where it still runs this step, and so does the user-review engine.
- The step stays best-effort: it never blocks or parks a run because a digest could not be written or committed, and a resume does not retry a failed one.
- Nothing needs to support a run already in progress when this merges.

## Not this branch's work

- The completion check, the final ledger entry and the Done summary.
- The user-review engine's closing phase.
- Rewriting digests already committed.

## Done when

Shown by tests on this branch, with stubbed agents:

- After the improvement observations are resolved, the same drive writes the digest, commits it with its ledger entry ticked, and hands off at the run's last entry.
- The digest holds one block per question file of the branch, in index order, whether its answer is still pending archiving or already archived.
- A question file holding several questions gives one block, with every question and the whole answer in it.
- A question with no answer file still gets a block, which says why there is no answer in the same cases the digest instructions distinguish today.
- A branch that never parked gets no digest file and no digest commit, and its entry is still ticked.
- Running the step again adds no duplicate block and leaves existing blocks unchanged, including blocks an engine session wrote in today's format.
- Question or answer text that itself contains headings, code fences or a line that looks like a block's heading neither hides a later block nor causes one to be skipped.
- Question and answer text stays marked as untrusted data in the committed file.
- No digest the driver commits contains a path from the machine that ran it.
- A failed write or commit is logged, the entry is still ticked, and the run goes on.

Holding in the instructions:

- An engine session that finds the digest entry resolved writes no digest, and one that finds it open runs the step as it does today.
- No text still says that the driver hands off at the clarification digest, or that only an orchestrator writes the digest.

