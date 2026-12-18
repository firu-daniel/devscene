## Goal

Change the minimal-prose bar so that, in an agent, command or instruction file, only the agent that runs the file counts as the reader a sentence is kept for.

Today the bar keeps a sentence "if a reader you can name" would go wrong without it, and never says who may be named. A person who edits the harness fits that test, so notes written for maintainers pass it: who cites a section, what to update when something moves, which tools parse a file. Every agent that loads the file then reads them.

## Decided

- The reader of an agent, command or instruction file is the agent that runs it. A sentence stays only if that agent would do something different without it. A person who edits the harness, or who wants to learn how it works, is not that reader.
- A README in the plugin's directories is written for people, so this definition does not apply to it.
- A note for maintainers, or a description of how a feature works, goes in the project's documentation, never in one of these files. One that nobody needs is not written at all.
- A sentence that reads like documentation but changes what the agent does is kept, stated as a direct instruction.
- Every other kind of file the bar covers keeps its current test: conventions documents, code comments, the lessons ledger and the project's root instruction file. A person or an agent who edits the code is a reader those are written for.
- The reviewers that grade added prose apply the same definition of the reader as the agents that write it. The agents that write and review a task plan apply it too: a task that asks for a maintainer note is graded like a change that adds one. _(2026-12-18)_

## Constraints

- The bar stays one wording, identical in every file that carries a copy of it.

## Not this branch's work

- Applying the new definition to prose the plugin's files already hold.

## Done when

- Every copy of the bar names the agent that runs the file as the reader of an agent, command or instruction file, and says where a maintainer note and a feature description go.
- A change that adds a maintainer note to one of these files is a Must Fix for every reviewer that grades added prose, and naming a maintainer as its reader does not clear it.
- A task that asks for such a note is a Must Fix in the task-plan review.
- The bar asks the same of every other kind of file it covers as it did before this branch.
- The type check and the whole test suite pass.


