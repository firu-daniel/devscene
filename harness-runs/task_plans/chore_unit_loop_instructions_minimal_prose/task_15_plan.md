### Task 15 — Bring the clarification digest to the bar, with its sibling modules' copies

**Goal:** Keep how a session writes, commits and reports the digest. Cut the activation notes, and cut the same notes from the two Phase D modules that carry them too.

**Depends on:** Task 2, which recorded the activation rule in `docs/instruction-files.md` → `## 6. The dispatch policy and the clarification digest`; Task 4, which already edited these files' token rows, their **Placeholder resolution.** notes and their activation sentences; and Task 11, which put the write-mechanics paragraph below into `dispatch_discipline_instructions.md`.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on.

**Fixed text.** Every heading, except the three `## Activation (wired via Override …)` sections deleted below. The digest's fenced entry format and its three `no answer file on disk — …` literals, which the flow host writes too. The two pointers to `untrusted_input.md`, which a test counts. Every command, subject and Done-summary line.

### Targets

- `plugin/instructions/clarification_digest_instructions.md`
- `plugin/instructions/improvement_observations_instructions.md` — the shared blocks named below only
- `plugin/instructions/docs_phase_instructions.md` — the shared block named below only

**Work:**

- [ ] **The activation blocks, all three files.** Delete `## Activation (wired via Override J — recorded here for reference)`, `… Override I …` and `… Override H …`. Each lists the two Overrides that already sent the reader here. In the observations file, the last paragraph of that section, on the read-only pointer two commands carry, goes too. Correct every `see ## Activation` left in the three files.
- [ ] **`**What the activating flow's Override … supplies.**`, two files.** Replace the block with: `Your fork's Override names where this step runs in Phase D and which ledger entry it owns, or the terminal entry it must precede.` In the observations file, add that it also names the unit, the review roots, the cap's `## Setup` and the `<per_unit_review>` value.
- [ ] **Opening, `## What is digested` and `## The script-driven path — …`** of the digest file. Opening: one sentence on what the step writes and where, and that the run driver may already have run it. Keep: the source set, top level and `answered/` both, resolved by the channel section; read files and never memory; a question with no answer file still takes an entry; open no reviewer findings file. Keep the two `Dc` arms, the user-review arm, and the shape of a driver block as far as a session must recognise it and leave it alone.
- [ ] **`## The entry format` of the digest file, and `## Where it is written` of the digest and observations files.**
  - **Entry format, digest.** Keep how to read a key, a quoted key included; skip a key already present; never rewrite a block; carry tables and lists verbatim, summarise prose, never paraphrase a ruling. Cut the explanation after each rule.
  - **Write mechanics, both files.** Replace the paragraph that opens with the label `**Write mechanics — absolute write, repo-relative commit` by the one Task 11 wrote in `dispatch_discipline_instructions.md`, changing only the path: ``**Write mechanics — absolute write, repo-relative commit.** Create or append with the file tool at the absolute path `$REPO_ROOT/<state_dir>/improvement_observations/<branch>.md`: a bare `<state_dir>/…` path resolves against the main checkout and puts the file on that checkout's branch. The commit wrapper stages the repo-relative path itself.`` In the digest file the folder is `clarification_digests`, its pointer to the observations file goes because the rule is now stated in place, and one sentence follows: `Create the directory first with a plain mkdir -p if it is absent.` Keep the label byte-identical: the observations file's `## The entry format` cites it.
  - **The conflict argument, observations file.** In the section's first paragraph, cut the sentence opening `This is the design decision the whole channel turns on` and the sentence opening `No two runs ever touch the same intake file`. Start the sentence between them at `**Intake is per-branch and automated`, dropping `So`. Keep the rest of the paragraph. In the digest file, reduce the first line to the path and `**one per branch**`. The argument stays recorded for people in `cli/templates/state-dir/improvement_observations/README.md`.
  - **The rest of the section, digest.** Keep append-only, no file when nothing parked, and best-effort. Cut the explanation after each rule.
- [ ] **`## Commit mechanics` to `## Surfacing it in the Done summary`** of the digest file. Keep the command, its literal spelling, the pointer for the exit codes and the revert and re-stage duties, the `--flip <entry>` rules with the uncommitted-digest case, no separate push, what a resolved entry means on resume, and what `<N>` counts. Say once that a re-entry with nothing to add is normal and, where the step owns no entry, exits 3. Apply the same cut to the observations file's paragraph **Where the step owns no entry**, keeping that no flip is added for it.

**Kept, and who needs it:**

| Kept text | Agent that goes wrong without it |
|---|---|
| Read the top level and `answered/` | A session that digests only the last park. |
| The key rule, with quoted text | A session that reads a heading inside a quoted answer as an existing block and skips a real one. |
| The exact no-answer literals | A session that explains how a run continued, where nobody recorded it. |
| Leave a driver block as it stands | A session that adds a line to a block the driver wrote. |
| The re-stage call carries no `--flip` | A session that commits the tick while undoing a refused write. |
| The absolute write path, with its reason | A session in a run copy that writes the file onto another branch. |
| Intake per branch, triage shared and human-only, in the observations file | A session that writes its observations into the triage ledger. |
| `<N>` counts this session's blocks | A resumed session that reports an earlier session's work as its own. |

**Verification:**

- `git diff HEAD` on the three files removes three headings, and in the observations and docs-phase files touches only the blocks named above.
- `git grep -n -F -e 'git-conflict generators' -- plugin/instructions` prints nothing. `git grep -n -F -e 'absolute write, repo-relative commit' -- plugin/instructions` prints the paragraph in the dispatch, observations and digest files, the same apart from the folder name, and the citation in the observations file's `## The entry format`.
- `git grep -n -F -e 'recorded here for reference' -e 'see `## Activation`' -- plugin` prints nothing.
- The fence, the literals, the command and both Done-summary lines are byte-identical.
- The two Override sections that send a reader to each module still find every rule they rely on.
