### Task 1 — Read a remote run's ledger, reviews and statistics from origin in branch-status

**Goal:** Make the focused `/devscene:branch-status <branch>` view of a Remote record, and of a run with no local record, report its phase, its open and resolved review findings, its documented blocks and its statistics. Read them from what the run committed and pushed on `refs/remotes/origin/<branch>` in the main checkout, never from the empty mirror. Take the run's phase and its "has it reached review" answer from the committed flow-progress ledger for every run, local ones included. Keep the command read-only.

**Where this task stops.** This task edits `plugin/commands/branch-status.md` alone. Two other files describe this command's reads, and both are corrected by later tasks that restate the contract this task writes:

- `plugin/instructions/autonomous_pause_and_ledger.md`, in its §1.7 resume section, says *"The branch-status command never opens the ledger at all"*. That sentence becomes false here, and **Task 2** corrects it. Do not edit it here.
- `docs/remote-execution.md` describes this command as reading the synced `<branch>.remote.log`. **Task 3** corrects that. Do not edit it here.

**Story-wide constraints this task acts on:**

- **Read-only.** The command runs no `git fetch` and no `remote-run.sh sync`, writes no file, and runs no script beyond the `remote-run.sh list` / `status` calls it already makes. Every new read is `git -C <MAIN_REPO> …` with `log`, `ls-tree` or `show`, plus plain file reads under `<worktree>`.
- **State each rule once and cite it** (`harness-runs/lessons.md` → *"State a new behaviour once, in the section that decides it, and cite it from everywhere else"*; `.claude/context/plugin.md` → `## Writing agent prose`). The artifact-source rule and the ledger-reading rule are each stated in one place. Steps 4 and 5 cite them.
- **Use no adopter literal** (`.claude/context/plugin.md` → `## What this layer is`). Write `<state_dir>`, `<branch>`, `<MAIN_REPO>`, `<worktree>`, never `harness-runs`.
- **Do not paraphrase any wire literal you keep.** That covers `remote-run.sh` output lines, the run-analytics line formats, the `## The fallback` citation in step 1, and ledger entry ids. The ledger's entry ids and header forms are owned by `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md`, in the section whose heading begins `### 1.3 Templates`. Cite that section by its full heading text, copied byte-for-byte from the file, and do not copy the templates. Cite its first-`[ ]` scan the same way, by the full heading that begins `### 1.7 Resume-from-ledger`.
- **Invent no `feat_run_summary_file` artifact.** Step 5's text scan for `BLOCKED` / `deferred` / `assumption` stays as it is.

### Targets

- `plugin/commands/branch-status.md`

**Work:**

- [ ] **Add the artifact source in step 3, stated once.** Add a closing sub-bullet to step 3, **"Artifact source"**, that step 4 and step 5 cite as *step 3's artifact source*:
  - **Local record:** files under `<worktree>`.
  - **Remote record** and **No local record:** the branch on GitHub as the main checkout last fetched it, `refs/remotes/origin/<branch>`. Strip any trailing `/` from `<state_dir>` first, because git does not resolve a doubled `/` in a tree path. Move this sentence out of step 4's run-analytics arm into this bullet.
  - **The ref probe.** The first read is `git -C <MAIN_REPO> log -1 --format='%h %cI %s' refs/remotes/origin/<branch> --`, run once.
    - On exit 0, print `Branch on GitHub: <hash> <commit time> "<subject>" — as of this checkout's last fetch`, with the real values substituted. The line ends there and names no command.
    - After that line, introduce the refresh command the way step 6 introduces its `PARK_LOOP_CLEAR` clear action: with the real `<MAIN_REPO>` and `<branch>` substituted, for the operator to run — this command does not run it. Then print it in its own fenced `bash` block, one command on its own line, separate from the status line:

      ```bash
      git -C <MAIN_REPO> fetch origin <branch>
      ```
    - On a non-zero exit, print `Branch on GitHub: not available here (never fetched, or deleted after merge)`. Every later read from this source then prints nothing, and step 5 prints only its artifacts-unavailable note without evaluating its gate, the same way it handles a removed `worktree`.
  - **Reads from this source:** a list is `git -C <MAIN_REPO> ls-tree -r --name-only refs/remotes/origin/<branch> -- <paths>`, and a file is `git -C <MAIN_REPO> show refs/remotes/origin/<branch>:<path>`. Say that nothing step 5 lists depends on the state bundle. The watcher-side events (park loop, usage pause, stall restarts) and the job's `run.log` are covered by step 3's `remote-run.sh status` summary and the run page, which this source does not replace.
- [ ] **Step 4: read the phase from the ledger.** Add a sub-bullet, **"Phase from the flow-progress ledger"**. Make it apply to every record whose `engine` is not `docs`; a docs run keeps its checklist and prints no ledger line. It reads `<state_dir>/flow_progress/<branch>_progress.md` once from step 3's artifact source.
  - Print `Phase (ledger): <id>. <entry text>` for the first entry line marked `[ ]`, scanned the way that file's §1.7 section scans it (cited by its full heading, as above). That means `[x]` and `[-]` entries, the `## Run mode` block and indented screening lines never count as the phase. Prefix the line with the header's engine and round when the header is the user-review form.
  - A ledger with no `[ ]` entry names no phase. When the run is `running`, print `Phase (ledger): no open entry — the run is finishing its last step, or a new stage has not written its ledger yet`. For a local record, "running" means the record's `status`. Otherwise it means step 3's newest run from `remote-run.sh status`. In every other case print `Phase (ledger): every entry is ticked`.
  - An absent ledger prints `Phase (ledger): no ledger on <source>`, naming the source.
  - Keep the bounded log tail as it is. For a **Remote record**, replace *"say no remote log has been synced yet"* with a sentence that the phase line above comes from the branch, so an unsynced run still shows its phase.
- [ ] **Step 4: let the run-analytics arm cite the source.** Change the arm to read `run-analytics.json` from step 3's artifact source for all three arms. That covers **No local record** too, which today *"has no record to read"*. Remove its own `origin/<branch>` sentence, now moved to step 3, and the *"The **No local record** arm has no record to read"* clause. Keep every output line format, the schema check (`1`–`4`) and the *"absent file … prints nothing"* rule byte-for-byte.
- [ ] **Step 5: base the gate and the reads on the source.** Write step 5 in this order — the unavailable-source check first, then the gate, then the reads:
  - **Unavailable source — decided before the gate.** When step 3's artifact source is unavailable — the ref probe exited non-zero, or a local record's `worktree` is gone — step 5 prints only the one-line *"artifacts are unavailable"* note, not an error, and stops. The gate is not evaluated, so such a run never gets the *"no review artifacts yet — run still in <phase>"* skip line, whatever its record's `status`. This is the one outcome for an unavailable source; the step-3 probe bullet cites it.
  - **Gate — evaluated only on an available source.** Write it as one disjunction that applies whether or not the ledger exists. The run has reached review when **any** of these holds:
    - its ledger, read as in step 4, is the task-engine form with `Bg` at `[x]`, or is the user-review-engine form;
    - review artifacts exist in step 3's artifact source;
    - for a local record, `status` is `completed`/`failed`.

    On an available source, every run today's gate admits is still admitted: the second and third disjuncts are today's two triggers, read from step 3's artifact source, and the ledger only adds a way in. Do not condition any disjunct on the ledger's absence. A Remote record's last-synced `status` never decides the gate, and is never the reason step 5 is skipped.
  - **Reads.** Read the same directory list step 5 names today, plus `<state_dir>/story_plans/` and `<state_dir>/task_plans/<branch>/` for the assumptions/blocks scan, from step 3's artifact source.
    - For a remote source, list them with **one** `ls-tree -r` call naming every directory, then keep the paths carrying `<branch>`.
    - `show` each index file once. Read findings and markers from the index's Ordered-Fix-List checkboxes, as today, so per-finding files under a findings folder are not opened.
    - Replace *"under its `worktree` (the `worktree` field from step 3 — never main …)"* with a citation of step 3's artifact source. Keep *"never main"* for the local arm.
    - Move today's removed-`worktree` fallback sentence up into the unavailable-source check above; do not state it a second time after the reads.
- [ ] **Update the frontmatter `description:`, `## Context` and the closing read-only paragraph.**
  - Change "from the registry and a bounded log tail" so it also names the branch's committed artifacts.
  - Add to `## Context` that a run on GitHub is read from its pushed branch.
  - In the closing paragraph, add that the command's `git` reads are `log`, `ls-tree` and `show` only, that it never fetches, and that the fetch it prints is the operator's to run. Keep every existing clause about `remote-run.sh list` / `status` / never `sync` byte-for-byte.
  - Keep the frontmatter keys to `description` and `argument-hint` (`.claude/context/plugin.md` → `## Frontmatter`).

**Verification:**

- `grep -n 'origin/<branch>' plugin/commands/branch-status.md` shows the remote-tracking spelling in exactly one statement of the rule, the step-3 artifact-source bullet. Every other hit is a citation of it, or a command that bullet defines.
- `grep -nE 'no remote log has been synced|has no record to read' plugin/commands/branch-status.md` prints no hit.
- `grep -n 'fetch origin' plugin/commands/branch-status.md` hits only on the line inside the step-3 fenced `bash` block, never in a line of prose or in the `Branch on GitHub:` status line. Every other hit of `grep -n 'fetch' plugin/commands/branch-status.md` is a freshness clause ("last fetch", "last fetched") in the step-3 source bullet or the status line, the sentence introducing the fenced block, or the read-only paragraph saying the command never fetches.
- `grep -n 'main_repo_resolution.md' plugin/commands/branch-status.md` still shows step 1's citation of that file's `## The fallback` section, unchanged. `plugin/instructions/main_repo_resolution.md` lists this command on its citation roster, and that roster entry stays accurate only while the citation is kept.
- Read steps 3–5 against each of the three arms in turn: Local record, Remote record, and No local record. For each, every read names its source through the step-3 bullet, and each of these cases leads to a stated line, never silence or a guess:
  - an absent ref;
  - an absent ledger;
  - a fully ticked ledger;
  - a docs-engine record.
- Walk a dry example by hand: a Remote record whose synced `status` is `running`, and whose `origin/<branch>` carries a ledger with `Bg` `[x]` and a code-review index with one `[ ]` Must Fix. The text yields a `Phase (ledger):` line, enters step 5 despite the stale status, and lists that finding as STILL OPEN.
- Walk a second dry example: a Local record with `status` `failed`, a ledger with `A2g` `[x]` and `Bg` `[ ]`, and a committed `architecture_branch_reviews/<branch>` index with one `[ ]` Must Fix. The text enters step 5 (on both the `status` and the review-artifact disjunct), never prints the "no review artifacts yet" skip line, and lists that finding as STILL OPEN, as today's text does.
- Walk a third dry example: a Remote record whose synced `status` is `completed`, whose branch was deleted after merge, so the step-3 ref probe exits non-zero. The text prints `Branch on GitHub: not available here (never fetched, or deleted after merge)`, then in step 5 only the artifacts-unavailable note — the gate is never evaluated, and the "no review artifacts yet — run still in <phase>" skip line is never printed. The step-3 probe bullet and step 5's unavailable-source check state that same single outcome.
