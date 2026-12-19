### Task 8 — Bring the docs phase file to the bar

**Goal:** Leave the docs phase as a gate, a skip test and a loop. Cut the reasons and the second statement of the commit rules.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**.

**Literals that stay byte-identical:** every heading; the numbers of the loop's steps, because `docs-writer.md` and `docs-reviewer.md` cite steps 1 to 3; both `git diff` commands; the log line `docs phase: no product-code changes — skipped`; the sentence opening ``Where git reports `origin/<default_branch>` unknown``; the citation of `docs_orchestration_instructions_autonomous.md` → `## Commit mechanics (single source of truth)`; a citation of `agent_return_contract.md`.

### Targets

- `plugin/instructions/docs_phase_instructions.md`
- For the shared rows alone: `plugin/instructions/docs_orchestration_instructions_autonomous.md`, `plugin/commands/branch-start-docs-autonomous.md`, `plugin/instructions/improvement_observations_instructions.md`, `plugin/instructions/plan_orchestration_instructions_core.md`, `plugin/instructions/user_review_fixes_instructions_core.md`
- For one clause in each of two token rows: `plugin/agents/architecture-reviewer.md`, `plugin/agents/branch-reviewer.md`, `plugin/agents/business-parity-reviewer.md`, `plugin/agents/review-plan-reviewer.md`, `plugin/agents/skeptic-reviewer.md`

**Work:**

- [ ] **Shared rows, every copy.**
  - `<docs_root>`, in the docs phase file, the docs-catalog loop and its start command: end the row after ``Read **only** when `phases.docs` is `true`.``
  - `<default_branch>`, in the docs phase file, the observations file and the two cores: cut `the branch work starts from and merges back into` and the words that join it to what follows, so that the row opens `` `defaultBranch`. Its remote-tracking ref `origin/<default_branch>` is … ``. Keep each file's own statement of what the ref is the base of, its `**remote-tracking**` emphasis where it has one, `No step of this flow fetches for that ref.`, `Never a remembered branch name.` and the sentence on an unknown ref.
  - The five reviewer agents carry both cut clauses in their own wording. In `<default_branch>` cut `— the branch work starts from and merges into`, so that the row opens `` `defaultBranch`. `` or, in the two that go on with `the caller passes`, `` `defaultBranch`; the caller passes ``. In `<state_dir>` make the pathspec part ``In a git pathspec, strip any trailing slash first.`` Change nothing else in those files.
- [ ] **The other rows and the opening, docs phase file.** `<state_dir>`: make the pathspec part ``Inside a git pathspec, strip any trailing slash from it.`` `<scripts_dir>`: end it after `the generated wrapper scripts live in.` Replace the paragraph opening `A **terminal, best-effort phase**` with ``Write or update the affected docs under `<docs_root>` on this run's own branch, by dispatching `docs-writer` and `docs-reviewer`.``
- [ ] **`## Where it runs & the non-blocking rule` and `## Auto-skip`.** Keep: it runs after the reviews, at the start of Phase D, before the statistics; any failure is logged and the flow goes on; the ledger bullet, whole. Cut the quoted reason, the sentence on release gates and the bullet on protected branches. In the skip test cut the last sentence of the first paragraph. In the second paragraph keep the command, that both commands are **the scoped branch diff** which `diff_ref` names, and never running either without the exclusions.
- [ ] **`## Loop`.**
  - Step 1: keep the inputs, each outcome's route and the item fields. Cut the account of what the targets classify and the note.
  - Step 2, Review: ``**Resolve `<i>` to the next free index.** List `<state_dir>/docs_catalog/reviews/<slug>/`: `<i>` is one past the highest `review_<n>.md`, or `0` when the directory is absent or empty. Never write to an index that exists.`` Cut the comparisons, the example and the sentence on a note at the top of the findings file.
  - Step 2, the rest: keep every route, the cap of three, what goes into `needs_review.md`, and adding `missed_docs` to the targets.
  - Step 2, Commit + push: keep which paths are staged and the subject, then ``by `## Commit mechanics` below, with this phase's own paths and subject.``
  - Step 3: keep it, with ``If no INDEX exists, skip this step.``
- [ ] **`## Commit mechanics`.** ``Commit and push as `${CLAUDE_PLUGIN_ROOT}/instructions/docs_orchestration_instructions_autonomous.md` → `## Commit mechanics (single source of truth)` states: the commit call, then the push as its own call, whatever the commit returned.``

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| `Skip this phase unless …` | An orchestrator with docs off that dispatches the writer. |
| Lead-in and `<docs_root>` row | One that cannot place a name, or reads an unset key. |
| `<state_dir>` row, the pathspec sentence | One whose `devscene//…` pathspec matches nothing, so that every run artifact counts as a product change. |
| `<default_branch>` row, every copy: the ref | One that diffs against a stale local branch. |
| — the unknown ref | One in a repository with no `origin`, whose command fails. |
| — `No step of this flow fetches`, `Never a remembered branch name` (cores) | One that fetches in mid-run, or writes `main` from memory. |
| The ledger bullet | One that leaves the entry open after a failed docs phase, so that a resume runs it again. |
| Both `git diff` commands | One that hands the writer its own review files as a change. |
| An exhausted loop commits the doc as it is | One that retries for ever, or throws the document away. |

**Where the cut facts live.**

- That docs land on the same branch: `plugin/docs/AUTONOMOUS_FLOW.md`: *"The docs phase runs first where `phases.docs` is on, bringing `<docs_root>` back in step on the same branch."* Why they do: nobody needs it, because the orchestrator commits to this run's branch either way.
- That the phase is no release gate: nobody needs the sentence. The rule it argues for stays in this file: any failure is logged and the flow goes on.
- The rule on the index, with the example: `cli/templates/state-dir/docs_catalog/README.md`: *"`<i>` is the next free index **in that slug's directory** — a slug already carrying `review_0.md` and `review_1.md` starts at `2`"*. That writing to an occupied index destroys the earlier review: no file states it once it is cut, and nobody needs it, because ``Never write to an index that exists.`` is the whole instruction.
- What counts as a new document and what as an update: `plugin/agents/docs-writer.md` → `### Survey`: *"a net-new capability with no existing document → propose a new one"* and *"a change to an existing feature's behaviour/flow/payload → its document needs updating"*. The same section on ripples: *"a change to a shared service, stored-data set, or backend operation may touch several documents"*.
- That the push is not gated on the commit: the new `## Commit mechanics` here says it: ``whatever the commit returned``. Why a gate is refused: the header of `cli/templates/scripts/commit-on-branch.sh` → **WHAT IT NEVER DOES**: *"a compound the guards do not cover, which an unattended run refuses"*.
- Why a doubled slash in a pathspec matters: nobody needs it once the instruction says to strip the slash.
- The note at the top of a findings file: nobody can act on it here, because the reviewer writes that file, and nobody reads it.

**Verification:**

- `git grep -n -F -e 'which is the same gate that decides whether' -e 'the branch work starts from and merges' -e 'matches no path' -- plugin/instructions plugin/commands plugin/agents` prints nothing.
- `git grep -c -F 'say which base you used' -- plugin/instructions/docs_phase_instructions.md plugin/instructions/improvement_observations_instructions.md` finds it in both files.
- `git diff HEAD` changes one row in each of the five files named for shared rows, and two rows in each of the five agents.
- Each of these has one instruction: no product change; a writer that returns `targets_none`; a review that still fails after three fixes; a slug that already has reviews; a branch with no INDEX.

**Deviations from plan:**

- `plugin/docs/AUTONOMOUS_FLOW.md` carries the cut `<default_branch>` clause too and keeps it: the story index lists that file as `no-change`, a document for people.
- The reason beside the next-free-index rule in `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Per-entry loop`, step 2 is left for that file's own tasks: this task's verification allows one changed row there.
