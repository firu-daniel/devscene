### Task 13 — Write, commit and show the section at the end of an autonomous round

**Goal:** Make the engine session that ends an autonomous round write the round's section with the script, commit it together with `R5`, and close with that section, whether or not the run driver started the round.

**Depends on:** Task 9's two verbs of `bash <scripts_dir>/run-summary.sh`: `write-round <branch>`, which exits `0` printing `written: <path>` or `unchanged: <path>` and then the section, or non-zero with one `run-summary: <cause>` line on stderr; and `put-back <branch>`, which leaves the summary file neither modified nor staged.

**Where this task stops.** The ledger document, the engine command and the flow document are Task 14's. The core, `user_review_fixes_instructions_core.md`, is not edited: the semi-autonomous flow uses it too, and its bullets are the fallback here.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`

**Work:**

- [ ] Add `## Override M — the round's section of the run summary (autonomous fork only)` after Override L. It replaces the core's `### D.2 Done summary` bullet list, and runs once the completion check has passed and before `R5` is flipped:
  1. Run `bash <scripts_dir>/run-summary.sh write-round <branch>` as one plain foreground command.
  2. On exit `0`, issue `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact run-summary --flip R5 --push` once, alone. Exit 0 or 3: `R5` is ticked. Exit 4: issue the same call once more.
  3. On any other exit, or a second exit 4: log the `error:` line, run `bash <scripts_dir>/run-summary.sh put-back <branch>`, log it if it fails, then flip `R5` alone.
  4. When step 1 exits non-zero: flip `R5` alone and take the fallback arm.
- [ ] In the same override, the closing message. It is the section step 1 printed after its first line, verbatim, then only what this session alone knows: the gate runs it saw go uncollected, worded as the core's **Run gates** bullet words them; the dev server's teardown, and `liveness unverified` with its reason, where the QA run ran in this session; the cause of a blocked test, or of a statistics, observations or digest step that wrote or committed nothing, where this session holds it; an assumption this session made that the section does not list; and the commit outcome when step 2 did not land. Then `<next_step_note>`. **The fallback arm** is the core's `### D.2 Done summary` bullets with this fork's own rules for them, after one line naming the failure and quoting the `run-summary: <cause>` line.
- [ ] Limit the fork's existing Done-summary rules to that fallback arm, each in a few words at its own place: `## Per-run statistics / Done summary`, Override D's **The D.2 statistics bullet.**, Overrides I and J's **D.2 Done summary.**, Override K, and Override L's **The D.2 UI-test plan bullet.** Do not change what any of them says.
- [ ] Override G: `R5` joins the entries that ride on their step's own commit, and is flipped alone only where Override M says so; its bullet becomes the completion check, then Override M. Correct the orderings in Overrides G, I and J that name the `R5` flip as the step after the check, and the list of this fork's `--artifact` commits under `<commit_call>`.
- [ ] `## What this file does NOT redefine`: count and name Override M.

**Verification:**

- Read the file as a session entering at `R5` with every earlier entry resolved, then as one with the run driver off: both reach Override M once, and no path flips `R5` twice or never.
- No failure in Override M reaches `<escalate>`.
- Every commit call is written without `$`, and no sentence restates a rule Override M or a cited section already states.
