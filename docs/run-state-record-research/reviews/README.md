# Review — README.md
verdict: FAIL

Checks run 2026-12-04: 34 `NN → §x` / `reviews/NN → …` citations checked against the revised forks and review files; 5 review files counted (MF/SF/NtH and check lines) and 5 `## Review response` sections read against the method table; 6 synthesis code checks re-run (`screen_functions.py:241`, `:258`; `refresh-branch.sh:2`; `git log --diff-filter=A` on `feat_setup_screen_progress.md`; `devscene.config.json:4`, `:10`; `git ls-files harness-runs/task_prompts/`); 2 issues read (`gh issue view 525`, `526`); 4 repository reads for §5.3 (`autonomous-watcher.sh:5610-5634`, `:5729-5772`, `:5925-5950`; `screen_functions.py:245-260` with `unit-commit-lib.sh:661-662`); 10 hard cases walked against §5.3's rule; word counts of all six files.

## Must Fix

**MF1. The three paste-ready blocks call open recommendations "Settled", and they contradict §5 and §8.**
Evidence: every block opens `**Settled (research branch …):**` (`README.md:50`, `:73`, `:100`). §5.2 says the writer is "the recommendation, held open (§8, Q1)" (`:118`), but §2's block states "**One writer.** `prompt-injection-screen.sh verdict` writes" (`:53`). The block also settles the docs engine (`:53`, open as Q2), the path (`:51`, open as Q3), and "a contract change, accepted" (`:53`), where fork 02 says only that the maintainer "should accept" it (`02 → §4.3`). §3's block states that the `rejected` push "parks the run" (`:76`), which Q5 leaves open (`:168`). §4's block fixes the trigger "on push to `defaultBranch`" (`:103`, open as Q8) and puts `docs_catalog/reviews/` in the kept set (`:102`, open as Q9). The method section's statement kinds (`:26`) give no kind called "Settled". Pasted as written, an issue would record maintainer decisions that nobody has made.
Change: open each block with `**Recommended (research branch …), pending §8:**`, or mark each open item in its bullet as "recommended; open (Q<n>)". Keep "settled" only for the brief's framing: no database as the store of record, prose stays Markdown, no backward compatibility, nothing in GraphScene.

**MF2. §5.3's corrected rule fails on the watcher's identical re-drop under merge commits. It also misfires on the supported "flagged prompt, edit, answer" path.**
Evidence, walked:
- **How the watcher places a prompt on a reused name.** It copies the inbox file over `<stateDir>/task_prompts/<branch>_task_prompt.md` in the fresh copy cut from the default branch (`autonomous-watcher.sh:5731-5736`). A blob equal to the committed one "commits nothing" (`:5752-5754`) and logs `already committed (identical re-drop) — skipping the commit` (`:5770`; remote arm `:5468`).
- **Identical re-drop, merge commits.** The prompt's last change stays the old branch's prompt commit, and the old ledger's last change comes after it. That ledger change is not an ancestor of the prompt change, so the rule reads the old ledger as **own**. The run resumes an all-`[x]` ledger: the exact hazard the rule exists to close. Fork 03 flagged this path (`03 → ## Open questions`). §7 only says "nobody has walked it" (`:154`).
- **Identical re-drop, squash.** The prompt and the ledger were both last changed by the squash commit. The rule says "inherited" only if a commit counts as its own ancestor (`git merge-base --is-ancestor S S` exits 0). The prose "written *before* the prompt" (`:126`) implies a strict order, which reads the old ledger as own here as well.
- **Prompt edited after a screen park.** `commit_rescreened` commits the edited prompt as `rescreened-input` with `--push` (`screen_functions.py:245-260`; `unit-commit-lib.sh:661-662`). That puts the prompt's last change after the ledger's (Ledger first) and after the record's `verdict` write. Any later drive before the next ledger commit, such as a park in planning, reads both files as inherited and rewrites them, so `P0` resets and the files are re-screened. #526 owes this exact path as a real-run check ("A flagged prompt … resumes after an edit and an answer"). §8 Q4 treats it as an edge case ("a prompt edited mid-run").
- **Cases that hold:** a reused name with new prompt bytes, under squash and under merge commits; a branch continuing after its merge, under both methods (with history simplification at the refresh merge); a fresh write after a different-bytes prompt.

Change:
- Fix the identical-re-drop case. Either have the watcher always land a launch commit for a task-engine drop, or anchor the rule on a per-launch commit rather than on the prompt's last change.
- State whether "ancestor" includes the commit itself.
- Exclude `rescreened-input` commits from "last change to the task prompt" (for example, use the last commit whose subject is the watcher's prompt subject), or restate the rule.
- Move the rescreen path from §8 Q4 into §5.3's walk.

**MF3. §6's fourth bullet contradicts fork 02 on #526's gate path.**
Evidence: the synthesis says "nothing in this research needs that path kept" (`README.md:147`). Fork 02 §5 says the opposite: "Under D, a re-seeded ledger still needs that step until the user-review engine's ledger node writes the hash". The re-seed template drops the hash (`02 → §1`, `autonomous_pause_and_ledger.md:210-216`). The #526 lead says the path "may then go" (#526 → Leads → *The gate's place*). Read with §6, a #526 planner would delete the only hash writer a re-seeded user-review ledger has.
Change: rewrite the bullet. The no-compatibility framing removes the *legacy* reason for the path. The user-review re-seed still needs "No line recorded: record and commit" until that engine's ledger node writes the hash (`02 → §5`), so #526 must keep it or move it.

**MF4. §2's "one writer, no Python" conflicts with §3's block and §5.3's stale-record handling of the record.**
Evidence: §1 and §2 say "`prompt-injection-screen.sh` alone … No agent and no Python code writes it" (`:36`, `:53`). §3's block gives "`records/` owns the stale-record test" (`:78`) and puts it "in the ledger node" (`:77`). Fork 03's create path then "writes a fresh record over it" (`03 → §1.1`), which §5.3 adopts for "a fresh write over an inherited record" (`:124`, `:126`). That makes a Python node a second writer of `run_state/<branch>.json`, and a Python reader of its history, which fork 02 rules out ("No Python reader now", `02 → §4.3`). The two blocks cannot both be pasted.
Change: scope the stale-record test to the ledger only. The record's pairs are content-addressed (path plus sha256), so an inherited pair matches only bytes that were already screened SAFE (Inference; state it as one). Alternatively, give the record's reset to `verdict`/`plan`. Then make §2, §3 and §5.3 say the same thing.

## Should Fix

**SF1. §8 drops open questions that are still open after revision.**
- Fork 02's "Is D's gain over A … worth a new file?". Fork 02's verdict keeps A as fair ("Keeping one file (A) remains fair"). §1 presents "Two" as settled, and §9 never names A as the fallback.
- Fork 02's "A schema file now, or with the first second reader?". This also conflicts with fork 03 §7 guarantee 2 ("a JSON Schema under `schemas/`"), which no §5 entry resolves.
- Fork 01's "Does the UNSAFE record join the committed SAFE record?" (`01 → ## Open questions`; `01 → §3` item 1). Fork 02 makes the script own "both records" but commits only SAFE.
- Fork 01's "After #525, is the `phases` snapshot still needed?" and "How many ledger-touching commits does an unsquashed run make?".
- Fork 05's "Which token should the prune PR use?" and "refs/pull retention". The second is moot while (a) is not shipped. Say so.

Change: add the first three as questions, add a §5 entry resolving schema now versus later (fork 02 against fork 03 §7), and fold or explicitly close the rest.

**SF2. §6's second bullet closes fork 01's "screen first" question without reasoning, and it misdescribes #526.**
Evidence: "`record_screened` finds its ledger" is a consequence in #526 → Decided, not a reason for Ledger first. #526's reason for Ledger first is that "nothing taken from the task prompt is written before the screen". Its reasons against screen first are a record `plan` can read before the ledger, and "a node writing the results in afterwards". The new record removes both (`02 → §4.3` (c)). "answered no need" (`:145`) gives no argument.
Change: state that both reasons against screen first are gone with the record, and that Ledger first stands on its own reason (#526 → Decided). Otherwise list the question in §8.

**SF3. §6 misses #526's lead "`P0`'s mark".**
Evidence: the lead rests on "`record_screened` keeps an existing mark, so `P0` needs flipping". §2 deletes `record_screened` and moves `commit_screened` off `ledger-flip --entry P0` (`02 → §4.4`). Fork 02 hands "whether `P0`'s `[x]` rides on the screen's last record commit (`--artifact run-state --flip P0`) or flips alone" to #526 (`02 → §4.4`).
Change: add a §6 bullet with that hand-off.

**SF4. §2's prior-art sentence misstates fork 04's split.**
Evidence: the synthesis says "Prior art splits the same way: by writer and write pattern" (`:45`), right after choosing lifetime over writer. Fork 04's own inference splits off "records only scripts write and read (`screened:`, `graph-hash`)" (`04 → ## What transfers` → *One file or several*), which puts the hash in the record, as fork 02 rejects. Under D the ledger keeps a Python writer (`write_graph_hash`), so it is not split by writer.
Change: say that prior art supports a second file but splits by writer, and resolve that against fork 02's lifetime argument as a §5 entry.

**SF5. §3's block is not paste-ready.**
Evidence: "see §5.3 of the synthesis for the rule" (`:77`). An issue reader gets a pointer, not the rule, and the rule is open (Q4) and broken (MF2). §5.6 has #526 "take" the test, while the block says "with or after #526".
Change: inline the corrected rule, mark it open, and align the landing statement with §5.6.

**SF6. The method table under-reports fork 05's checks.**
Evidence: the table gives "1 search" (`:15`). `reviews/05-artifacts-off-default-branch.md:3` gives 1 web search plus 14 repository searches and 5 measurements re-run. The other rows count repository searches.
Change: write "1 web + 14 repository searches, 5 measurements".

## Nice to Have

**NtH1. Method claims that do not match the forks.**
- "Forks 01, 02 and 04 were edited once more for the compatibility framing" (`:7`). Only 01 and 04 have a separate follow-up line. 03 invokes the framing inside SF4, and 02's SF5 came from its review.
- "each says why in its Review response" (`:22`). Fork 05's response says nothing about length (4 524 words before it).

Change: correct both sentences.

**NtH2. "186 task prompts are tracked" (`:24`).** `git ls-files harness-runs/task_prompts/` gives 186 files, including `README.md` and one file without the `_task_prompt.md` suffix (`fix_remote_pause_state_and_gate12_record_action_runtimes.md`).
Change: write "185 files besides the README".

**NtH3. §5.1 says "Fork 01's first draft listed …" (`:114`).** The revised fork still lists identity, round, phases, `remote-skipped`, the graph hash and the pairs (`01 → §5`, `## Fork verdict`).
Change: write "Fork 01 lists".

**NtH4. §5.5 says "Fork 02 does not address it" (`:134`).** Fork 02 defers the push to fork 01 and states its cost (`02 → §4.4`).
Change: write "Fork 02 defers it to fork 01".

**NtH5. §4's table row (c) says "Moves the accumulation to the branch people work on" (`:94`).** Fork 05 says the accumulation *stays* on `dev` and the clean tree moves to a branch nobody develops on (`05 → §2`).
Change: write "Leaves the accumulation on the working trunk".

**NtH6. §4's prose limits the live-branch loss to merge commits (`:87`).** Fork 05 says the same loss follows under squash once a refresh has run (`05 → §3.1`, last paragraph).
Change: add "and under squash after a refresh".

**NtH7. §2's block lists "the two autonomous plan-writing forks' re-seed text" (`:57`).** `task_plan_writing_instructions_autonomous.md:160` is the creation text, not a re-seed (`02 → ## Proposed decision`).
Change: write "creation and re-seed text".

**NtH8. §4's block omits the repository setting "Allow GitHub Actions to create and approve pull requests".** Fork 05 lists it as a cost of (e1) (`05 → §3.6`, *Costs*).
Change: add it under "Costs accepted".

Verified as stated:
- The MF/SF/NtH counts for all five reviews.
- The check counts for forks 01–04.
- The final states in the table, against each Review response.
- The code checks: `push=False` at `screen_functions.py:241`; `push=True` at `:258`; `refresh-branch.sh:2`; `d9a6d914` adding `feat_setup_screen_progress.md` with one parent; `defaultBranch` `dev` at `devscene.config.json:4`; `stateDir` at `:10`; 180 ledgers plus the README.
- These citations: `02 → §1`, `§3 A`, `§3 C`, `§4.3`, `## Proposed decision`, `## Fork verdict`; `reviews/02 → MF1`, `SF2`, `SF5`; `01 → §3` item 5, `§4`, `§5`, `## Proposed decision`; `03 → §1.1` (rule and last bullet), `§3` (lost race, case 3, offline skip), `§5` (`remote-execution.md:215`), `§6`, `## Open questions`, `## Proposed decision` (after #525); `04 → §5`, `## What transfers` (DVC, Changesets, Gerrit, *When a database became worth it*); `05 → §1`, `§1.3`, `§3.2` (354 of 354), `§3.6`, `§4`, `## Proposed decision`, `## Dependencies`, `## Fork verdict` (35 / 5 717); `reviews/05 → MF1`, `SF4`.
- §7's drift note (fork 03 still says "one or more files").
- §5.3's claim that fork 03's original test loops after a fresh write. The write is a modification, so `--diff-filter=A` still returns the squash or old-branch commit, which `origin/<defaultBranch>` reaches, and every drive reads the record as stale again.
- §5.3's continue-after-merge break of fork 03's test under merge commits.
- §6's first and third bullets against #526 and #525 as written.
- The settled framing is respected: no database as store of record, prose stays Markdown, no migration, `graphscene: nothing` in every block.
