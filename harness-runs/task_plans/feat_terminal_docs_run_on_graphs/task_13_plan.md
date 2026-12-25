### Task 13 — Bring the shipped graphs and READMEs in line

**Goal:** Make every file an adopter receives say how a docs catalog run typed in a terminal runs, and give the checklist's format a home an adopter reads.

**Depends on:** Task 12, whose `flow-walker.sh` takes `run` and `returned`: the session of a docs catalog run typed in a terminal calls them, and the flow host does every step that needs no agent.

### Targets

- `cli/templates/scripts/flows/docs_catalog_setup.graph.json`
- `cli/templates/scripts/flows/docs_catalog_documents.graph.json`
- `cli/templates/scripts/README.md`
- `cli/templates/scripts/run-summary.sh`
- `cli/templates/state-dir/docs_catalog/README.md`
- `cli/templates/state-dir/run_summaries/README.md`

**Work:**

- [ ] The two graphs, `description` only: replace "No session walks this graph; its only reader is the run driver devscene-run-driver." with a sentence naming both readers, the run driver on a headless run and `flow-walker.sh run` for a run typed in a terminal, each through the same flow host code. No node, edge, outcome or `promptSource` changes, so a headless run walks the graphs it walks today.
- [ ] `docs_catalog/README.md`: add `## Checklist entry format (parse contract)`, moved from `plugin/instructions/docs_orchestration_instructions_autonomous.md`, where Task 17 removes it. It holds the example entry; the box as the only iteration state; `title:` before `entry:`; the `existing:` token with its paths relative to `docs.root` and the bare-filename rule for a merge list; and the `INDEX` as the final entry. State it as `devscene-flow-host/src/devscene_flow_host/records/docs_checklist.py` reads it.
- [ ] `docs_catalog/README.md`, the prose: a run typed in a terminal takes the same steps as a headless one, from the same graphs, the end-of-run checks included. What a headless run parks on is asked in the terminal. An edit of the checklist is screened and committed at the next step; any other file the user changed is neither put back nor committed, and the run asks when it needs that file. An uncommitted tick is undone on both routes. Take out the sentences that say the session writes the documents, ticks the boxes and commits the section.
- [ ] `run-summary.sh`, header only, and `run_summaries/README.md`: `write-docs` is called by the flow host on both routes, and `put-back` by the session of a user-review round alone. The other flows' statements stay as they are.
- [ ] `cli/templates/scripts/README.md`: the walker's two new verbs, and both docs graphs' second reader.

**Verification:**

- `git diff` of the two graphs shows one changed line each, the `description`.
- `git grep -nE 'No session walks this graph' -- cli/templates/scripts/flows` has no hit in the two docs catalog graphs, and still has its hits in the graphs of the other flows.
- Each command an adopter may run sits in its own fenced block.

**Deviations from plan:**

- `docs_catalog_setup.graph.json`: the same `description` also opened with "the run driver walks it to take the run from …", which names one reader only. It now says "it takes the run from …". The description is still the one changed line.
- `cli/templates/scripts/README.md`: beyond the verbs and the second reader, its statements on who runs `write-docs`, `put-back` and `prompt-injection-screen.sh` in a docs catalog run were corrected too, because they named the session or the run driver alone.
- `docs_catalog/README.md`: the example entry carries no reference-implementation hint, since an adopter with `phases.parity` off has none. A bullet says when an entry may carry it.
