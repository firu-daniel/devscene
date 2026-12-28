### Task 19 — Cut the observations module to what a session notes

**Goal:** `improvement_observations_instructions.md` holds only the rules by which a session notes what went wrong in the interactive tests. The clarification digest's module states its own commit duties, which it borrowed from there.

**Depends on:**

- Tasks 17 and 18, after which no session writes, commits or flips anything for the observations. Both autonomous forks' `## Override I` use the module for a notes file alone.
- Task 16, which lets `docs/instruction-files.md` list the module as resolving the main checkout while it no longer does. Task 23 corrects that list, so do not edit it here.

**What the two forks still take from the module**, by heading or label, each of which stays byte for byte:

- `## What the orchestrator may log — rules`, with its rule 3
- `## The entry format`, with its categories
- `## Optimization observations — trip-wires, not reflection`, with **Counting rounds.** and **Comparing rounds**
- `## Dispositioned units — an entry per unit closed without a fix`, with **The match's one case rule.**, which a conventions document cites
- `## Reading review findings — the narrow Phase-D exception`

The closing summary of a round reads `## Dispositioned units …` too.

### Targets

- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/instructions/clarification_digest_instructions.md`

**Work:**

- [ ] Remove from the module: `## Where it runs & the non-blocking rule`, `## The script-driven path — what the run driver writes`, `## Where it is written`, `## Commit mechanics`, `## Push`, `## Ledger / resume` and `## Surfacing it in the Done summary`. Keep, in the opening, that a session writes to the notes file its fork's Override names and that a failure to note is logged and passed over.
- [ ] In what stays, drop what only a closing-phase writer needed: the pointers to the removed sections, the cap-pressure trip-wire and its evaluation, and the steps worded for Phase D where the notes are now added before the interactive tests' ledger entry is flipped. Keep the names of the sections above.
- [ ] `## Resolved values`: keep only the tokens the body still uses. The `<MAIN_REPO>`, `<scripts_dir>` and, where unused, `<repo_root>` rows go.
- [ ] `clarification_digest_instructions.md`, `## Commit mechanics`: state the wrapper's exits 0 to 4 and the duties after a refusal in place, for the digest file: an untracked file stays, a tracked one is put back with the file tool, and after exit 4 the same call goes out once more without `--flip`. No rule about the digest changes.

**Verification:**

- `git grep -n "improvement_observations_instructions.md" -- plugin`: every pointer names a heading or label that exists.
- `git grep -nE "MAIN_REPO|commit-on-branch|flow-walker" -- plugin/instructions/improvement_observations_instructions.md`: no hit.
- The module carries no clause on resolving the main checkout, the state Task 16's allowance admits.
- Every sentence left in the module changes what a session noting a problem does.

**Deviations from plan:**

- The first verification bullet is met but for one pointer: `plugin/docs/AUTONOMOUS_FLOW.md` → `## Improvement observations` still names the removed `## The script-driven path — what the run driver writes`. That file is Task 21's target, so it is left as it is here.
- **Assumption:** beyond the cap-pressure trip-wire, the **Rework after resume** trip-wire and the counting rules for plan rounds and suffixed index files are gone too, because neither fork's `## Override I` names a condition that uses them. Reversible: text only.
- **Assumption:** the "never a gate" rule moved from the numbered rules to the opening, so the rules after rule 3 are renumbered. Reversible: no pointer found under `plugin/`, `docs/instruction-files.md`, `docs/development.md` or `cli/templates` names one of them by number.
- **Assumption:** in the digest's duties, the second call after exit 4 applies to a digest that was already tracked only, as the borrowed text had it; for an untracked one it would commit the file. No rule about the digest changes.
