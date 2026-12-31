The completion check at `<node>` found the run not complete. Every entry but `<entry>` must be `[x]` or `[-]`, and the ledger's recorded `phases:` line must match the live `devscene.config.json`:

<detail>

For each id named above, you pick one disposition; the run never edits a marker to clear this check:

- The phase did not run and is owed: re-enter and run it.
- The phase was switched off before the run began but its marker was never seeded: correct the recorded block and the markers it seeded.
- A `phases.*` value was edited mid-branch: restore the recorded `phases:` line and its markers, or re-seed the ledger deliberately.
- The entry is stale, for a reason you name.
<commit_step>
## Q1 — Re-run the completion check?

Answering re-runs `<node>` once the ledger or the configuration is put right; with nothing changed it parks again. `<entry>` stays open, and no run summary is written, until it passes.
