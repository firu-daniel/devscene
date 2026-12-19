### Task 15 — Bring the observations file's trip-wires to the bar

**Goal:** One paragraph of some 700 words holds every rule for counting review rounds. Turn it into a list that loses none of them, and cut the reasons around the table.

**Depends on:** Task 14, which edited the first half of this file and removed `<per_unit_review>` from its opening. Task 16 owns `## Dispositioned units` and what follows.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file: the orchestrator of an unattended run, at Phase D. A sentence stays only if that agent would do something different without it.

**Literals that stay byte-identical:** the heading; the trip-wire names in the table, which two forks use; the words **round-suffixed folder**, in bold, which two forks point at; `mark ` and ` done — `; the citation of `review_files.md` → `## A file with no finding`.

### Targets

- `plugin/instructions/improvement_observations_instructions.md`, `## Optimization observations — trip-wires, not reflection` only

**Work:**

- [ ] **The opening and the table.** ``At Phase D, check the conditions below. Log each one that fires, and nothing else in this class.`` Change nothing in the table.
- [ ] **Notes (a) to (d).**
  - (a) Take the count from `<state_dir>/.dispatch_counter` and the cap from `MAX_TOTAL_DISPATCHES` in your flow's core `## Setup`; compare the count with 0.70 times the cap. The counter starts again at every entry into the session, so report ``N dispatches this session (post-resume), cap M`` and never as the run's total. Where the ledger shows that the run resumed, say so in `evidence:`. Cut the part on writing a cap into a file: it is a note for maintainers.
  - (b) The units and the review folders are the ones your fork's Override I names. Never use another flow's.
  - (c) Log nothing about a phase or reviewer that never ran, whatever switched it off: a fork, a `phases.*` flag or the execution environment.
  - (d) Take the index-only commits from the one `git log` output of `## Dispositioned units`, and run no second command. Match a **line** framed `mark ` … ` done — `, with that section's case rule, its way of reading the token, and its limit to this run's own units. Cut the sentences on why the two records never meet.
- [ ] **Counting rounds, as a list.** Every rule below must be in it:
  - list each review folder the Override names, and never assume that the numbers run without gaps;
  - the three shapes: a `review_<i>.md` series; an index file whose round is a suffix of its name; a **round-suffixed folder**, whose series is the sibling folders that hold a merged index;
  - a folder of per-test files with no merged index is a round that passed and is not counted;
  - an item folder of a unit with several layers is split by the layer each file's title names, and each part is its own list;
  - of the files a per-unit review, a meta-review or a plan gate outside a round saved, only one with a `## Must Fix` heading counts;
  - a suffixed index whose readiness list has no entry, ticked or not, does not count;
  - plan rounds follow the fork's rule: distinct round numbers, a failed one read from its `verdict:` line.
- [ ] **Comparing rounds, as a list.** Sort each folder's counted files and compare each with the one before it in the same list, never with another reviewer's. A finding heading in both is *re-raised*; one only in the later is *net-new*. Report the split per round, as counts. A unit's number of rounds is the total over every folder the Override gives it: one per counted round folder, and every counted file of an item folder split by layer. Reading titles and the `## Must Fix` heading falls under `## Reading review findings — the narrow Phase-D exception`.
- [ ] **The closing paragraphs.** Cut the one on weak evidence. Keep that these entries do not count towards the cap of 5, at most one per trip-wire.

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| The table, each row | An orchestrator that judges from memory what went badly. |
| (a), the counter starts again | One that reports the last session's count as the whole run's. |
| (c) | One that logs the parity review as yielding nothing in a project with parity off. |
| The gap rule | One that compares round 3 with a file that does not exist. |
| The passed-round and no-`## Must Fix` rules | One that counts passes, and reports churn on a unit that passed at once. |
| The split by layer | One that compares the `cli` review with the `plugin` review of the same item. |
| Never another reviewer's folder | One that reports two reviewers as one reviewer changing its mind. |

**Where the cut facts live.**

- That a cap is never written here: `docs/instruction-files.md` section 9, which Task 1 wrote: *"never write a dispatch cap, or a number worked out from one, into the module or an Override"*. That one run's trip-wire is weak evidence: the same section: *"one run's trip-wire is weak evidence, and the cause is decided at triage once several runs agree"*.
- Why the heading decides a pass: `plugin/instructions/review_files.md` → `## A file with no finding`: *"A severity heading appears in any review file only when an item sits under it."*
- Why the older folders have gaps: nobody needs it, because the rule not to assume a series covers them.
- Why the two commit records never meet, what the net-new split tells a reader, and that the counts can be checked later: nobody needs it to make the counts.

**Verification:**

- Put the old paragraph beside the two new lists and tick each clause off. Every instruction in it is in a list. Record any clause you could not place under **Deviations from plan:**.
- `git grep -n -F -e 'per_unit_review' -- plugin/instructions/improvement_observations_instructions.md` prints nothing.
- The table is unchanged in `git diff HEAD`.
- Override I of both forks still makes sense beside the new text: it names its folders, the **round-suffixed folder** text and the two thresholds' owners.
- Each of these gives one count: a task folder with files 0 and 2, where only 0 has a `## Must Fix`; a two-layer item with three files; QA folders for rounds 1 and 2, the second passed.
