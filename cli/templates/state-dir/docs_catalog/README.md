# docs_catalog/

The documentation phase's own bookkeeping — the per-branch lists of documents to write, the gap and needs-review registers, and one review file per document round: written and read by that phase, and never the documents themselves, which live in the configured documentation root. There are two lists, one per kind of run. The docs catalog run's **checklist** is `<branch>_docs.md`, an ordered list whose `[ ]`/`[x]` box is that run's **only** iteration state; each entry names one document by slug, type, title, output path and a blob of research starting-point hints. Its format is `## Checklist entry format (parse contract)` below. A headless run and a run typed in a terminal take the same steps, from the same two graphs: the harness's flow host checks that the checklist is there and runs the prompt-injection screen over it, then has each open entry written and reviewed, ticks its box and commits it, the `INDEX` last; with every box ticked it adds the run's section, `## Docs catalog run`, to the branch's run summary, `run_summaries/<branch>.md` in the state directory, and commits it, a failure being logged, then runs the configured `endOfRunChecks` and ends the run itself. The final entry must be the `INDEX`, at `INDEX.md` under the directory `docs.root` names: another document there stays open, and the run ends as unfinished. An entry that could not be written or committed, the `INDEX` included, keeps its box open and ends the run there; the run log, or the terminal, names the cause, and the next launch tries that entry again. When the screen finds the checklist unsafe, a headless run parks and a run typed in a terminal ends, naming the file; a person's edit of the checklist is committed once it passes the screen. What is particular to a run typed in a terminal is `## A docs catalog run typed in a terminal` below. The **target list** is `<branch>_doc_targets.md`, written by the docs phase inside a delivery run or a hands-on-review round and never dropped by a person; on a headless delivery run or hands-on-review round, the run driver makes the survey, writes and commits its section, has each document written and reviewed, commits it, and updates the documentation index where one exists. In a delivery run or a hands-on-review round typed in a terminal, the flow host does this work, as `## The docs phase of a delivery run or a hands-on-review round typed in a terminal` below describes. When the driver, or the flow host in a run or round typed in a terminal, finds `phases.docs` off while the ledger's docs entry, `Dd` on a delivery run or `R5d` on a hands-on-review round, is open, it asks, a headless run parking on the question: answered with `phases.docs` set back to `true` and committed, the run writes the documents; answered with it left `false`, the run records the phase as off, marks the entry `[-]` and goes on without them. When either cannot read the committed list, it closes the docs entry and goes on: the list keeps its content, and the cause is in the run log and the run's improvement observations, or, in a delivery run or a hands-on-review round typed in a terminal, named in the terminal. The registers are `needs_review.md`, appended when a document's review still fails after its revisions, when a review or a revision could not be made, and when an agent reported an instruction it found in its input instead of following it, and — only while `phases.parity` is `true` in `devscene.config.json` — `parity_gaps.md`, appended when a document turns up a gap against the reference implementation; with that phase off the writer reports no gaps and the file is never created, so its absence is a configuration answer rather than a missing register. A review file is `reviews/<slug>/review_<i>.md`, and `<i>` is the next free index **in that slug's directory** — a slug already carrying `review_0.md` and `review_1.md` starts at `2`.

The target list has one `## Survey — <run>` section per survey, newest last, each naming the commit surveyed. An entry is `[ ]` open, `[x]` written and committed with its document, or `[-]` skipped with its cause on a `cause:` line; a skipped entry is not retried. A later run, headless or typed in a terminal, takes over every target an earlier section left open: the target moves into the later run's own section, and its entry stays in the earlier section as `[-]` with the cause `moved to <run>`. A resumed run continues at the first `[ ]` of its own section.

Everything here is written and read inside the phase, except the checklist, which is in place before its run starts: the flow host parses the list its run uses, flips its boxes and appends the registers; the document reviewer writes its own findings file; the document writer reads that findings file to revise. The documents this bookkeeping is about are **never** in this directory — they are written into the repository-relative directory `docs.root` names in `devscene.config.json`, and what stays here is only the record of which ones were written, checked or deferred.

On the unattended path of a docs catalog run the checklist is committed **before** the run launches, because it is a precondition of that run's first step; the target list is instead committed by the docs phase, after its survey and before its first document. Everything else accumulates entry by entry, each document, its box flip and any register or findings change landing in one commit. Nothing supersedes an earlier file — a later round is a higher `<i>` beside it — and the whole directory is committed with the branch, since no ignore rule reaches it. It exists only while `phases.docs` is `true` in `devscene.config.json`.

The mistake worth naming is hand-editing a box mid-run. The committed boxes are what a resume goes by: a docs catalog run re-reads its checklist on every re-entry and continues at the first `[ ]`, with no other record of which entries are done, and the docs phase goes by its own section of the target list. Ticking an entry skips a document that was never written; clearing one re-runs work that already landed. A docs catalog run, headless or typed in a terminal, undoes a tick in the checklist that no commit holds, before anything else commits the checklist. A delivery run or a hands-on-review round typed in a terminal asks about a tick you set in the target list, with the one exception its section below gives. A document and its tick are committed together, so a crash needs no repair by hand, and there is never a good reason to make one.

## A docs catalog run typed in a terminal

The session starts the agents the flow host asks for, hands back what they return, and puts the run's questions to you. The flow host does every other step, the end-of-run checks included.

- **Questions.** What a headless run parks on is asked in the terminal. An unsafe checklist is the exception: the run ends, and goes on once you have edited the file and typed the command again.
- **Your edit of the checklist** is screened and committed at the run's next step.
- **Any other file you changed** is neither put back nor committed. When the run needs that file, or an end-of-run fix is due while you have uncommitted changes, it asks you to commit them or move them away. The run cannot tell your edit from its own in a document an agent is writing at that moment, or in one an interrupted agent left half written, so do not edit those.

After a stop, delete or edit the file the session names, if it names one, then type the command again in the same checkout:

```
/devscene:branch-start-docs-autonomous
```

## The docs phase of a delivery run or a hands-on-review round typed in a terminal

The flow host makes the survey, writes the target list and the registers, has each document written and reviewed, commits and pushes them and closes the docs entry, `Dd` on a delivery run or `R5d` on a hands-on-review round. The session starts the agents the flow host asks for, hands back what they return, and puts the run's questions to you.

- **Questions.** What a headless run parks on is asked in the terminal.
- **A file you changed.** Before the run puts back or commits an uncommitted change of yours in the target list, a target's document, the `INDEX`, `needs_review.md` or a target's review folder, it names the file and asks you to commit the change or move it away. The run cannot tell your edit from its own in a document an agent is writing at that moment, or in one an interrupted agent left half written, so do not edit those.
- **A box you ticked in the target list** is asked about in the same way, except on the document the run has already had written and not yet committed. There the run takes the tick for its own and may commit the document without the review or revision still owed.
- **At the end of a hands-on-review round's docs phase** the run puts back only the uncommitted changes that are its own.

## Checklist entry format (parse contract)

Each entry is a block like this one, where `docs.root` is `docs`:

```
- [ ] `recent-searches-panel` · feature · docs/features/recent-searches-panel.md
      title: Recent Searches Panel
      entry: usecases: recentSearch, searchHistory ; screen: search/components/searchPanel/* + search/* ; stored_data: users/{id}/recent_searches, users/{id}/settings/search_history
```

- **The box line** is `- [ ] ` or `- [x] `, then the slug in backticks, the type and the output path, separated by ` · `. The type is `feature` or `concept`. The path is repo-relative and under `docs.root`.
- **The box is the only iteration state.** `[ ]` is open and `[x]` is done.
- **The block** runs to the next box line or the end of the file, so a heading or a note between two entries becomes part of the entry above it.
- **`title:`** opens a line of its own before the `entry:` line. Both are required, and neither may be empty.
- **`entry:`** is everything after that word to the end of the block. It reaches the writer unchanged, as starting points for its research. While `phases.parity` is `true` it may also name the reference implementation's path.
- **An `existing:` token** in the entry names the documents the new one refreshes or merges: `existing: architecture/ARCHITECTURE.md (refresh)`, or `existing: architecture/STATE_MANAGEMENT.md + guides/STATE_BEST_PRACTICES.md (merge + dedupe)`.
  - Each path is relative to `docs.root`. An absolute path or one with a `..` segment is refused.
  - In a merge list, joined by ` + `, a bare filename is relative to the directory of the path before it: in `architecture/NAVIGATION_PATTERN.md + NAVIGATION_LIFECYCLE.md` the second file is `architecture/NAVIGATION_LIFECYCLE.md`.
  - The token ends at a `;` followed by a blank, or at a line break with no `+` beside it. A note in parentheses after a path is dropped; any other text there is read as part of the path.
- **The final entry is the `INDEX`**, its path `INDEX.md` directly under `docs.root`. Only its box line is read. It is written once every other box is ticked.

An entry with a malformed box line, no title, no entry text or a refused path stays open and ends the run there.
