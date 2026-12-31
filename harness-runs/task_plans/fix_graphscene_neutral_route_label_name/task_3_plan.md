### Task 3 — Move the shipped graphs to format 7 and the `milestone` key

**Goal:** Every graph `init` writes into an adopting repository is in graph format 7, and the planning graph carries its labels under `milestone`, with every route as it was.

**Depends on:** Task 1, which set the schema's `formatVersion` to 7 and replaced the ordinary edge's optional key `ledger` with `milestone`, a string with the same `pattern`. The loader refuses format 6 and refuses `ledger` as an unknown key.

**Where this task stops.** This repository's own copies, `scripts/flows/` and `scripts/flow-walker.sh`, are Task 7's.

### Targets

- `cli/templates/scripts/flows/*.graph.json`
- `cli/templates/scripts/flow-walker.sh` (header comment only)

**Work:**

- [ ] In every `*.graph.json` in that directory, change `"formatVersion": 6` to `"formatVersion": 7`.
- [ ] In `task_plan_writing.graph.json`, rename the key `ledger` to `milestone` on the three edges that carry it: `plan_round`'s `PASS`, with the value `P1`, and the two edges with the value `P2`. The values stay, because they are DevScene's ledger entry ids, which the flow host reads from the label.
- [ ] Leave everything else in the graphs alone. In particular, `args` that name a ledger entry, such as `flip`, the function names and the descriptions belong to DevScene's own ledger.
- [ ] `flow-walker.sh`: the header sentence naming `formatVersion` 6 says 7. The header's description of the `ledger: <id>` output line stays, because that line does not change.

**Verification:**

- `git grep -n '"formatVersion": 6' -- cli/templates` and `git grep -n '"ledger":' -- cli/templates/scripts/flows` both print nothing.
- `git diff -- cli/templates/scripts/flows` shows only `formatVersion` lines and the three renamed keys.
- `git diff -- cli/templates/scripts/flow-walker.sh` shows only the one comment.
