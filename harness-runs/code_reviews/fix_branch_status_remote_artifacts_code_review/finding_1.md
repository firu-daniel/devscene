### 1. Step 4's ledger phase read is scoped to "every record", so a run on GitHub with no local record gets no `Phase (ledger):` line

**File:** `plugin/commands/branch-status.md` (`## Steps` → step 4, the **Phase from the flow-progress ledger** bullet) — "for every record whose `engine` is not `docs`; a docs run keeps its checklist and prints no ledger line."
**Class:** Wrong behaviour
**Failure:** If the maintainer runs `/devscene:branch-status <branch>` for a run started on GitHub that has no registry record, then the agent following step 4 literally finds no record whose `engine` it can test, prints no `Phase (ledger):` line, and the digest shows no phase. This happens even though `docs/remote-execution.md` (the `/devscene:branch-status` row: "For a remote record, and for a branch with no local record, it then reads the run's committed artifacts … The phase line comes from the committed flow-progress ledger's first open entry") promises one, and step 3 makes the branch on GitHub that arm's artifact source.

The branch makes the committed ledger the phase source for every run that executes on GitHub, including the **No local record** arm. Three places in the file say so:

- step 3's **Artifact source** bullet names "**Remote record** and **No local record**" together;
- step 4's own "running" clause reads "the record's `status` for a local record, otherwise step 3's newest run from `remote-run.sh status`";
- the run-analytics bullet says "for all three arms".

But the bullet that gates the ledger read is worded over *records*: "for every record whose `engine` is not `docs`". Step 2 defines the **No local record** arm as exactly "a branch argument the registry does not hold". Read as written, the gate leaves that arm out.

The bullet also gives that arm nowhere to read an engine from for the `docs` test. With no record there is no `engine` field. The arm's `remote-run.sh status` call does print one (`cli/templates/scripts/remote-run.sh` → `status_from_github`, the `printf '  engine: %s\n'` line), and that value can be empty.

This finding was confirmed by reading the command text and `remote-run.sh`'s `status_from_github`. The command itself was not run.

**Fix:** in `plugin/commands/branch-status.md`, step 4, replace the bullet's opening

> **Phase from the flow-progress ledger** — for every record whose `engine` is not `docs`; a docs run keeps its checklist and prints no ledger line.

with

> **Phase from the flow-progress ledger** — for every run whose engine is not `docs`: a local or **Remote record**'s `engine` (absent → `task`), or, in the **No local record** arm, the `engine:` line its step 2 `remote-run.sh status` call printed, an empty one counting as not `docs`. A docs run keeps its checklist and prints no ledger line.

Leave the rest of the bullet as it is. This file has no test of its own and the fix edits none, so the fix runs no test.
