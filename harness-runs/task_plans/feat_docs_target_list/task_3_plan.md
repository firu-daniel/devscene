### Task 3 — Point the autonomous forks, the ledger module and the flow document at the target list

**Goal:** Make every plugin file that says how the docs phase resumes or commits agree with the phase's new committed list.

**Depends on:** Task 2, which made `plugin/instructions/docs_phase_instructions.md` the owner of the list. What this task may rely on:

- The list is `<state_dir>/docs_catalog/<branch>_doc_targets.md`, one `## Survey — <run>` section per survey.
- Entering the phase again continues at the first `[ ]` entry of this run's section, with no second survey. A section with none open leaves only the INDEX step, if that is still owed.
- The list alone is committed with `<commit_call> --artifact docs-targets`, which pushes in the same call. Each document's commit carries the list, uses the free-form subject, and keeps its own push call.

Cite that file for the rules and do not restate them.

**Constraints that bind this task:** the user-review engine's ledger gains no docs entry, the `Dd` entry keeps its text and its flip-alone form, and the phase stays best-effort.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] `plan_orchestration_instructions_autonomous.md`: in `## Override H`, the **Ledger / resume** bullet says a pause before the `Dd` flip re-enters the phase, which continues from its target list; keep the rest of the bullet. In `## Autonomous-fork commit points — the clean-tree invariant (single source of truth)`, add the docs target list and the documents, in Phase D before the branch statistics, marked *both flows* and citing `docs_phase_instructions.md` → `## Loop`.
- [ ] `user_review_fixes_instructions_autonomous.md`: in `## Override H`, replace *"a resume before the `R5` flip runs it again"* with: a resume before the `R5` flip enters it again, and it continues from this round's section of the target list.
- [ ] Both forks, `### Override E`: the exception it names is the docs phase's document commits. Check that the sentence still reads correctly now that the list's own commits push through `--push`, and narrow it to the document commits.
- [ ] `autonomous_pause_and_ledger.md` → `### 1.2 Two levels — do not conflate`: add the docs phase's target list to the detail indexes the opening paragraph names. `### 1.7` then covers it unchanged. In `### 1.6`, the sentence on `Dd` stays true; leave it.
- [ ] `AUTONOMOUS_FLOW.md` → **6. The closing phase (Phase D).**: say that the docs phase commits its targets as a list before writing, commits each document with its tick, and resumes at the first open target in both flows; and that a user-review round covers what changed since the last docs survey. Two sentences at most, citing `docs_phase_instructions.md`.

**Verification:**

- `grep -rn "runs it again" plugin/instructions` shows no remaining claim that the docs phase starts over.
- No file but `docs_phase_instructions.md` states the list's entry format.
- The task-engine and user-review ledger templates in `### 1.3` are unchanged.
