### Task 18 — Name the round and the new verb in the shipped walker script

**Goal:** `flow-walker.sh` hands `--engine user_review` and the verb `observations` to the command, and its header tells a session what each prints for a user-review round.

**Depends on:**

- Task 9: `run` and `returned` with `--engine user_review`, ending at `action: done` with `next: <entry>`, or with `summary:` when the round is finished.
- Task 10: `observations --branch <branch> --main-repo <dir>`, which prints `observations: <n> added to <path>` or `observations: none`.

### Targets

- `cli/templates/scripts/flow-walker.sh`
- `cli/templates/scripts/README.md`
- `cli/test/flow-walker-hand-off.test.mjs`

**Work:**

- [ ] The script: `observations` gets the main checkout as `run` does, appended as `--main-repo`, and no `--flows`. It removes a leftover flat state file as the other verbs do. The refusals for a missing environment and for a main checkout that cannot be placed hold for it too.
- [ ] The header's `USAGE`: `--engine <docs|task|user_review>`; that a user-review round is driven up to its committed fix plan and handed to the session at its first open entry; and the third verb, called by the session of such a round at its observations step.
- [ ] `OUTPUT`: `next:` names any entry from `R3` on for `user_review`; `graph-change` is a reason there too; `unsafe` names each file to edit; the verb's two lines. `EXIT CODES` and `HAND-OFF` follow.
- [ ] `README.md`: who runs the script for which flow, the verb, and that `flows/user_review_setup.graph.json` and `flows/user_review_fix_planning.graph.json` are walked in a typed round too.
- [ ] `flow-walker-hand-off.test.mjs`: add the engine to `TERMINAL_ENGINES`, and cases for the verb: the arguments it is handed from a run copy, the refusal without an environment, and the one without a main checkout.

**Verification:**

- `cli/test/flow-walker-hand-off.test.mjs` passes, and its existing expectations are unchanged.
- No graph file changes. Their descriptions say that no session walks them, which stays true of the session and is recorded in Task 31, because an edit would change the digest every running round has recorded.
