### Task 3 — Describe the driver's whole docs run in the shipped templates and the config model

**Goal:** Every description under `cli/` of a docs catalog run on the driver says that the driver runs it from start to end: every entry, the `INDEX` last, then the configured end-of-run checks, with no engine session.

**What the driver does, for the wording.** It takes the open entries in order. Once every other entry is ticked, it has the `INDEX` written by `docs-writer`, reviewed by `docs-reviewer`, revised at most three times and committed with its box ticked. The final entry must be the `INDEX`: another document there stays open, and the run ends as unfinished. An entry that cannot be written or committed, the `INDEX` included, keeps its box open and ends the run; the next launch tries it again. With every box ticked the driver runs the main checkout's `endOfRunChecks` and ends the run.

### Targets

- `cli/templates/scripts/flows/docs_catalog_documents.graph.json` — `description` only.
- `cli/src/config/model.ts` — the doc comments of `scriptDrivenPlanning`, `scriptDrivenPlanningEnabled` and `endOfRunChecks`.
- `cli/README.md` — the paragraph listing the flow graphs.
- `cli/templates/scripts/README.md` — the paragraph **The other family in this directory is not generated.**
- `cli/templates/state-dir/docs_catalog/README.md` — the sentences on the checklist and on who writes what.

**Work:**

- [ ] Graph `description`: every open entry is this graph's work, the final one, the `INDEX`, last and with prompts of its own from the same plugin document. Remove the sentences that leave the `INDEX` to an engine session. Change no node, edge or vocabulary: the `INDEX` takes the same nodes. Do not edit the copy under `scripts/flows/`; it is re-rendered after the merge.
- [ ] `model.ts`: in the two `scriptDrivenPlanning` comments, replace the clauses that leave the `INDEX` and the end of the run to the engine session. In `endOfRunChecks`' comment, change nothing if it already covers any run the driver finishes.
- [ ] The two READMEs that list the graphs: drop "but the `INDEX`" where they describe `docs_catalog_documents.graph.json`.
- [ ] The state directory's README: the driver also has the `INDEX` written, reviewed and committed and ends the run; the final entry must be the `INDEX`, at `INDEX.md` under the configured documentation root, or it stays open. Keep the sentence for a run with the driver off.

**Verification:**

- `git grep -nE "engine session.{0,80}INDEX|but the .INDEX|but the final one" -- cli ':!cli/test'` prints no line that describes a docs catalog run on the driver.
- `git diff` of the graph file shows one changed line, the description, and the file is still valid JSON.
- The typecheck passes: only comments changed in `model.ts`.
