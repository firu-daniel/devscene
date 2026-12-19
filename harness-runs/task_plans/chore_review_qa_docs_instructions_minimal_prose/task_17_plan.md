### Task 17 — Bring the observations file's commit, resume and summary sections to the bar

**Goal:** The exit handling is one paragraph of some 600 words, and it names the wrong exit for one case. Leave the call, the path check and what each exit asks for.

**Depends on:** Task 16, which edited the sections before these and keeps the path rules the check applies.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file: the orchestrator of an unattended run, at Phase D. A sentence stays only if that agent would do something different without it.

**The wrong exit.** The text says that a branch which moved under the wrapper is exit 1. For every `--artifact` and `--unit` call it is exit 4: the header of `cli/templates/scripts/commit-on-branch.sh` → **THE RETURN** says *"4 the branch moved under this wrapper or its ref could not be locked, nothing committed"*, and its `error:` line says the given paths are left staged. `autonomous_pause_and_ledger.md` §1.6 and `dispatch_discipline_instructions.md` already say exit 4. Correct the number here and in the two forks that repeat the clause. The duties stay as they are.

**Literals that stay byte-identical:** every heading; the two fenced commands; the labels **Wrapper exit status (surface the error).**, which `clarification_digest_instructions.md` cites for the exits and duties, **Machine-path check — before every wrapper call.** and **Where the step owns a ledger entry.**; the `📋` bullet.

### Targets

- `plugin/instructions/improvement_observations_instructions.md`, from `## Commit mechanics` to the end
- `plugin/instructions/plan_orchestration_instructions_autonomous.md` and `plugin/instructions/user_review_fixes_instructions_autonomous.md`, the exit list in `### Override D` only

**Work:**

- [ ] **The call.** Open with ``Commit only through the main checkout's wrapper, never with a bare `git add` or `git commit`.`` Keep the fenced call, that it stages the intake file alone and names neither path nor subject, and that it is spelled literally with no `$`, issued once and alone, with the two pointers. Cut the two numbered reasons and the sentences on trailers and drift.
- [ ] **The machine-path check, as steps.** Before every wrapper call: take the needles, each from one bare command, from the three sources; drop one that is empty, is `/`, is a single path segment or holds a single quote, and log its source; run the fenced `grep` with every needle and the path in single quotes. `1` is clean. `0` is a hit: rewrite it by the entry format's path rule, earlier blocks included, and check again. `2`, a needle command that failed, no needle left, or a file path with a single quote: the check could not run, so log it and go on. With some needles, run with those and log the rest. A hit that cannot be cleared means **no commit**: treat the edit as after exit 2. Keep that the bracketed names are no tokens. Cut the reasons.
- [ ] **The exits.** Open with ``Surface every refusal rather than retrying or bypassing it.``, the words the two forks already use, and leave them there. Then, as a list: **0** committed, where an `index_sync:` line is reported and never reverted; **1** a refusal or a git failure; **2** a protected branch; **3** nothing to commit, normal when nothing was added, never retried; **4** the branch moved or its ref could not be locked, with the path left staged. Then the duties after 1, 2 or 4, which are logged and never stop the run:
  - the file was **not tracked before**: leave it in place, and after exit 4 report its path as left staged;
  - the file **was tracked**: put it back to its committed content with the file tool, never `git restore` or `git checkout`, which are refused. After exit 4 also issue the same call once more, without `--flip`, which returns exit 3 and clears the index; report any other status;
  - put the exit, its `error:` line, anything left staged and the observations you could not land in the Done summary.
  In the two forks, cut `, including a branch that moved under the wrapper` from exit 1 and add ``**exit 4** (the branch moved, or its ref could not be locked: nothing committed)``.
- [ ] **The ledger entry, the push and the resume.** **Where the step owns a ledger entry.**: change nothing. `## Push`: ``The call pushes after exit 0 or 3. Issue no separate push. Report a `pushed:` value other than `yes` and go on.`` `## Ledger / resume`: keep both arms, that a resolved entry is never retried, and for a step with no entry: add no flip, still issue the call on an existing file, and write **before** the flow's last ledger flip, the one the Override names. Cut the account of what each re-entry returns and why.
- [ ] **`## Surfacing it in the Done summary`.** Keep the bullet and these rules: `<N>` is what this session wrote and the file still holds; leave the bullet out when that is none, whatever the exit; never count an earlier session's blocks or a trip-wire not added again; a reverted write is reported by its exit and its lost observations, not by the bullet; a first write that did not land keeps the bullet, with the failed commit and any staged path beside it; a path check that could not run, or a hit that stayed, is reported beside it.

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| The needles' three sources, and dropping a short one | An orchestrator that misses a sibling checkout, or whose `/src` needle flags a correct path for ever. |
| Single quotes | One whose home directory holds a space, so that `grep` fails. |
| `Surface every refusal rather than retrying or bypassing it`, here and in the two forks | One that meets a refused call and repeats it, or commits with a bare `git commit` instead. |
| Tracked or not tracked | One that deletes a first write, or leaves the tree dirty, so that the next launch stops. |
| The second call after exit 4 | One that reverts the file and leaves the old text staged for the next commit. |
| No `--flip` on that call | One that commits the tick alone. |
| **Where the step owns a ledger entry.** | One that calls the wrapper on an unchanged file, or leaves its entry open. |
| Writing before the last flip | One whose resumed session skips Phase D and loses the write. |
| The forks' exit lists | One that gets exit 4 from Override D's call and finds no meaning for it. |

**Where the cut facts live.**

- Why the main checkout's wrapper is used: `docs/instruction-files.md` section 4: *"the unattended profile runs that copy outside the sandbox; the run copy's own scripts stay inside it, where a commit cannot move the main checkout's branch"*.
- Why a step with no entry runs before the last flip: the same document, section 6: *"A pause after that flip resumes into a Phase D that the resume skips, and the write would be lost."*
- That the digest does not borrow the path check: the same document, section 9, which Task 1 wrote: *"the machine-path check covers the intake file only"*.
- That the wrapper fixes the path and the subject: the sentence this task keeps, that the call names neither.
- That the push reaches only the run's own branch: the forks' own **Hard boundary** sections, which the same session has read: never *"push to a branch in `<protected_branches>`"*.
- Nobody needs the rest.

**Verification:**

- `git grep -n -F 'including a branch that moved under the wrapper' -- plugin` prints nothing.
- Both fenced commands and the paragraph on the ledger entry are unchanged in `git diff HEAD`.
- `clarification_digest_instructions.md` sends its reader to the exit list for *"the revert and re-stage duties each one carries"*. With that file's own path in mind, each duty can be followed.
- In the two forks, `git diff HEAD` changes the exit list and nothing else.
- Each of these has one instruction: exit 4 on a first write; exit 4 on a tracked file; exit 3 on a resume; exit 0 with an `index_sync:` line; a check with no needle left; a hit in an earlier block and nothing new to add.

**Deviations from plan:**

- **Assumption:** the second call after exit 4 runs without the machine-path check, which the plan does not say. The file then holds its committed content again, so a path already committed would be a hit, and rewriting it would undo the revert. Reversible: five words in one bullet.
