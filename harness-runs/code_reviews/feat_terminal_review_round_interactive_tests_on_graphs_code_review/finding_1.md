### 1. Take the ledger-flip steps out of the pause and ledger module

**File:** `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.6 How to flip / create — direct `commit-on-branch.sh`, never a bare `git commit``, at "**Edit the ledger file, then issue"

**Problem.** The task prompt's `## Done when` asks that the flow's instructions "no longer describe steps the graph owns". This branch moved the last flip a session made, `R4`, to the flow host, and §1.5 now says "A session flips none of them". §1.6 still opens by telling its reader to edit the ledger and issue `--artifact ledger-flip --entry <entry-id>`. It also keeps the flip's subject, its idempotency, "A refused flip has **not landed**" and `ledger_flipped: none`. §1.2 and `## 3.` speak of flips as the reader's work too.

The only session that still loads this file for a commit is that of a user-review round. Its fork, `plugin/instructions/user_review_fixes_instructions_autonomous.md`, sends it to §1.6 for how a commit call is spelled and what a `pushed:` value means. Those rules are correct and must stay. The flip steps around them belong to the flow host.

It is not a Must Fix: §1.5 forbids the flip outright, so no wrong commit follows.

`cli/test/commit-step-calls.test.mjs` case (b) requires the flip call in §1.6, so it changes with the text.

**Fix.**

1. In `plugin/instructions/autonomous_pause_and_ledger.md`, replace the whole of §1.6, its heading included, with:

   ````markdown
   ### 1.6 How to commit — direct `commit-on-branch.sh`, never a bare `git commit`
   Issue each commit as your fork's `<commit_call>` followed by that commit point's own arguments.

   Call each wrapper once, alone. **Once, alone** means
   its own Bash call holding that one command and nothing else — no `cd`, `;`, `&&`, `||`, pipe, `echo "exit $?"`,
   `$(…)` or shell variable before or after it. Name `<MAIN_REPO>`'s copy, never the run copy's own, which runs
   inside the sandbox and cannot move the branch.
   Spell the command literally — `<MAIN_REPO>`, `<repo_root>` and each argument as the text it resolves to, with no
   `$` anywhere in the command. A call carrying a shell expansion is refused.

   Read the call by its exit. A failing call prints `error: <line>`:
   - **0** — committed. An `index_sync: failed — …` line beside it is still a landed commit.
   - **1** — a refusal or a git failure.
   - **2** — protected branch.
   - **3** — nothing to commit.
   - **4** — the branch moved or its ref could not be locked: nothing committed, and the same call may be issued
     again.
   - **5** — `--require-work` found no work file: nothing committed.

   `--push` runs after exit 0 or exit 3 and never after a refusal. Its `pushed:` line never undoes the commit, and
   none of its values stops the flow:
   - `yes`, or `no` (no `--push`).
   - `failed` — transient and non-blocking.
   - `gone` — the remote deleted the branch, which no later push re-creates.
   - `refused` — the push guard refused the commits to send. It needs no action.

   **A landed commit is never repaired**, whatever is wrong with it —
   `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop` step 5 states the rule, which binds
   every commit that cites this section. Halt and hand off through the flow's
   `<escalate>` binding, naming the commit and what is wrong with it.
   ````

2. In the same file, `## Resolved values`: delete the whole `<scripts_dir>` row. The old §1.6 held the token's only use in the body. Keep the `<MAIN_REPO>` row, which the new §1.6 uses.
3. In the same file, §1.2: replace "Flip an entry `[x]` **only after** its phase reached an outcome the entry names, never merely because the phase ended:" with "An entry is `[x]` **only once** its phase reached an outcome the entry names, never merely because the phase ended:". Keep the bullets under it.
4. In the same file, `## 3.`: replace "Ledger flips are Bash calls and count against no fork's `MAX_TOTAL_DISPATCHES`." with "Commit calls are Bash calls and count against no fork's `MAX_TOTAL_DISPATCHES`."
5. Leave `### 1.3 Templates`, §1.5 and §1.7 as they are. The flow host's ledger templates are held to §1.3, and `plugin/commands/branch-status.md` cites the heading and the scan rule of §1.7.
6. In the two flow documents:
   - `plugin/docs/AUTONOMOUS_FLOW.md`, in the sentence that opens "The protocol is canonical in": replace "the flip contract" with "the rules of a commit call".
   - `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`, in the sentence that opens "The ledger's schema, its flip contract": replace "its flip contract" with "the rules of a commit call".
7. In `cli/test/commit-step-calls.test.mjs`, case (b): rename it to `(b) the ledger §1.6 states the once, alone rule for a session's commit call`, pass the new heading `### 1.6 How to commit — direct \`commit-on-branch.sh\`, never a bare \`git commit\`` to `section`, and replace the last assertion with its opposite, that `s16.text` does not include `ledger-flip`. Keep the other three assertions.
8. In `cli/test/flow-walker-resume.test.mjs`:
   - in the file's header, change the quoted §1.6 heading to the new one;
   - replace the comment "// §1.6 → **Idempotency**: the second commit finds nothing staged." with "// §1.6, exit **3** — "nothing to commit": the second commit finds nothing staged." Change no code under it.

**Verification:**

- `grep -rn "How to flip" plugin docs cli/test` finds nothing.
- `grep -n "ledger-flip" plugin/instructions/autonomous_pause_and_ledger.md` finds nothing.
- `grep -n "<scripts_dir>" plugin/instructions/autonomous_pause_and_ledger.md` finds nothing.
- `grep -rn "flip contract" plugin/docs` finds nothing.
- `grep -n "Idempotency" cli/test/flow-walker-resume.test.mjs` finds nothing.
- `cli/test/commit-step-calls.test.mjs` and `cli/test/flow-walker-resume.test.mjs`, the two test files this fix edits, pass.

**Deviations from plan:**

- `cli` layer: applied steps 7 and 8 only. Steps 1 to 6 are the `plugin` layer's, which the readiness tag lists after `cli`.
- Evidence downgrade, `cli` layer: "`cli/test/commit-step-calls.test.mjs` passes" is not met at the end of this layer. `npm test --workspace cli -- test/commit-step-calls.test.mjs` fails case (b) alone, with "plugin/instructions/autonomous_pause_and_ledger.md: heading not found: ### 1.6 How to commit — direct `commit-on-branch.sh`, never a bare `git commit`". Step 1 writes that heading. The `plugin` layer must rerun this file after its edits; it is also a tree guard over `plugin/**/*.md`.
- `plugin` layer: applied steps 1 to 6 as written. The downgrade above is closed: `npm test --workspace cli -- test/commit-step-calls.test.mjs` passes after step 1, case (b) included.
