### Task 16 — Bring the observations file's dispositions, findings exception and entry format to the bar

**Goal:** Leave how to find each dispositioned unit, when findings may be read, and what an entry looks like. Cut the arguments for each limit.

**Depends on:** Task 15, which edited the section before these and points at the `git log` output and the case rule here, and Tasks 6, 7 and 8, which edited other parts of the two cores. Task 17 owns `## Commit mechanics` and what follows.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file: the orchestrator of an unattended run, at Phase D. A sentence stays only if that agent would do something different without it.

**Literals that stay byte-identical:** every heading; the `git log` command; `record disposition of `; the label **The match's one case rule.**, which a conventions document cites; the fenced entry shape; the seven category names; the labels **Write mechanics — absolute write, repo-relative commit.** and **Every path in an entry is repo-relative.**; `# User-review fix round <fix_round> — <what this round fixed>` and the two labels of the run driver.

### Targets

- `plugin/instructions/improvement_observations_instructions.md`, from `## Dispositioned units — an entry per unit closed without a fix` to the end of `## The entry format`
- `plugin/instructions/plan_orchestration_instructions_core.md` and `plugin/instructions/user_review_fixes_instructions_core.md`, one clause in `### D.2 Done summary`, the **Branch delivery** bullet
- `plugin/agents/statistics-plan-writer.md`, one clause in the `<default_branch>` row

**Work:**

- [ ] **`## Dispositioned units`.** Keep the four parts, as rules:
  - (a) one entry for every unit **this run** dispositioned, also when another layer of it landed code; these do not count towards rule 3's cap;
  - (b) read committed history, never memory: run the command with `<default_branch>` already filled in; take each commit with the substring on **any line** of its message; one entry per commit, keyed by its short SHA; the token runs to the first ` — ` and the cause is the rest of that line; the detail file is the changed path under the folders the Override names, and where there is none, write the entry without it; **keep only tokens of this run's own readiness index**; open no findings file for this;
  - the reason that (b) loses for filling in `<default_branch>` first is also in the two cores and in `statistics-plan-writer.md`: in each, cut from `, so the string reaching the tool layer carries none of` to the end of that sentence. Keep the instruction before it, to resolve the name **before** the command is issued, and change nothing else in those files;
  - **The match's one case rule.**: only the leading word matches in any case; the rest matches exactly;
  - word `evidence:` as the cause recorded on the commit, because a unit with two layers can have a second one in its detail file;
  - (c) the category: a refusal the run could not lift is `tooling-gap`; a condition the unit's own text set is `agent-contract`; an unclear line is `agent-contract`, said so in `evidence:`, unless it names a refused command, a refused write or a permission surface, which is `tooling-gap`; then what `evidence:` and `cost this run:` hold;
  - (d) do not append an entry the file already carries.
- [ ] **`## Reading review findings — the narrow Phase-D exception`.** Keep the four limits: only at this one point; only for a unit or category that has already reached its threshold, or for **Reviewer overlap**, which has none; headings and titles only; only to make a count. Keep where the counts come from (paths, readiness indices, returns), that the `## Must Fix` heading test is made only on a unit with at least three saved rounds, where overlap titles come from, and logging nothing when those sources do not settle it. Close with ``Everywhere else, your core's rule against reading findings files stands.`` Cut how the forks amend their own files.
- [ ] **`## Where it is written`.** Keep: one file per branch; **Write mechanics**, whole; a later round or a resumed session appends and never overwrites; the user-review flow's label on every write, with what `<fix_round>` is; the task flow adds no label; earlier blocks stay as they are, apart from the machine-path rewrite. A resumed session appends only what it observed itself, under the same round's block. A trip-wire block the file already carries is not added again, and where its count has changed, note the new figure inside that block. Cut the sentences on triage and its ledger's checkboxes.
- [ ] **`## The entry format`, the paths.** Keep the shape, that `evidence` holds only what files show and `hypothesis` only a labelled guess, and the path rules: each field and heading; a path in this checkout from its root; one in another checkout from that root, with its label; a place outside every checkout named by what it is; quoted output rewritten the same way, with the `gitdir:` example and the sentence saying its names are no tokens. Cut the reason and the last sentence.
- [ ] **`## The entry format`, the categories.** Keep one gloss and at least one example for each. Cut `(the case that prompted this channel)` and, under **optimization**, the closing `Never a structural proposal.`, which rule 8 says.

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| Any line of the message, and the case rule | An orchestrator that reads subjects only, or matches case, and finds no disposition on a branch with older commits. |
| Filling in `<default_branch>` before the command is issued, in all four files | One that puts a `$(…)` or a variable in the command, which is then refused. |
| Only this run's own units | A user-review run that reports the earlier task run's dispositions as its own. |
| **Write mechanics**: the absolute path | One whose relative path lands in the main checkout, on another branch. |
| — the wrapper stages the relative path itself | One that stages the file by hand first. |
| The label on every user-review write, the first included | One whose round cannot be told from the task run's block. |
| The four limits | One that reads a finding's body and uses it to judge the work. |
| The path rules and labels | One that commits a home directory into the default branch. |
| Each category's example | One that cannot choose between `silent-failure` and `tooling-gap`. |

**Where the cut facts live.**

- That a person does the triage, and where: `plugin/docs/AUTONOMOUS_FLOW.md`, **The shared half is a human's.**: *"a human on `<default_branch>` folds the intake files into it and closes entries there"*. The ledger's checkboxes: `cli/templates/state-dir/improvement_suggestions.md`: *"`[ ]` open, `[x]` done, `[~]` won't do"*.
- Why paths are relative: `cli/templates/state-dir/improvement_observations/README.md`, last paragraph: *"this file is committed and merged into the default branch, where a path from one machine means nothing to any other reader and discloses that machine's layout"*.
- The disposition of an earlier merged branch that can slip into the range: `docs/instruction-files.md` section 9, which Task 1 wrote: it *"can enter the range when `origin/<default_branch>` is behind, and the short SHA in the entry is what shows it"*.
- What the commit's record is: the header of `cli/templates/scripts/commit-on-branch.sh` → **THE SUBJECT AND ITS RECORD**: *"At most one body line, in this precedence: `record disposition of <token> — <cause>`"*.
- Which characters a command must not carry once `<default_branch>` is filled in: nobody needs it, because the instruction to fill the name in first is the whole rule.
- Nobody needs the rest.

**Verification:**

- `git grep -n -F 'the tool layer carries none of' -- plugin` prints nothing.
- `git diff HEAD` changes one clause in each of the two cores and in `statistics-plan-writer.md`.
- The `git log` command, the fenced shape and the seven names are unchanged in `git diff HEAD`.
- `git grep -n -F -e 'the case that prompted this channel' -e 'Neither core is edited to accommodate this' -- plugin` prints nothing.
- Override I of both forks sends its reader to `## Dispositioned units` and `## Reading review findings`, and each input it supplies is used there.
- Each of these has one instruction: a commit that carries the record twice; a disposition whose cause is `write refused`; a token from another run; a repeated trip-wire with a new count; a path in the main checkout.
