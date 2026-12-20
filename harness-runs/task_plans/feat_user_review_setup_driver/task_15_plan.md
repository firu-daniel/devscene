### Task 15 — Update the setting's documentation, the graph validation and this repository's script copies

**Goal:** Say in the setting's own documentation what it does for a user-review round, validate the new graph with the others, and bring this repository's copies of the changed scripts up to date.

**Depends on:** Task 5 (the graph), Task 12 (the last change to the watcher and to `harness-run-lib.sh`).

**What the setting now does for a round.** The run driver does the start only: the review file check, the round's ledger, the prompt-injection screen, then the working tree check. An engine session does everything from fix planning on. The end-of-run checks still apply to task runs only.

### Targets

- `docs/config.md`
- `schemas/devscene.config.schema.json` and `schemas/README.md`
- `package.json` and `docs/development.md`
- `scripts/autonomous-watcher.sh`, `scripts/lib/harness-run-lib.sh` and `scripts/flows/user_review_setup.graph.json` (new)

**Work:**

- [ ] `docs/config.md` §5, the `execution.scriptDrivenPlanning` row: replace the statement that a user-review run is unchanged with what the driver does in one. The `scriptDrivenPlanning` description in the schema says the same, briefly.
- [ ] `package.json` → `validate:graphscene-schema`: add `-d cli/templates/scripts/flows/user_review_setup.graph.json` after the setup graph. Name the graph in the matching lists of `docs/development.md` (legs `3g` and `3h`) and `schemas/README.md`.
- [ ] Copy the three script files from `cli/templates/scripts/`, byte for byte. No other file under `scripts/` changes.

**Verification:**

- `cmp cli/templates/scripts/autonomous-watcher.sh scripts/autonomous-watcher.sh`, and the same for `lib/harness-run-lib.sh` and `flows/user_review_setup.graph.json`, each print nothing.
- `npm run validate:graphscene-schema` and `npm run validate:config` succeed.
