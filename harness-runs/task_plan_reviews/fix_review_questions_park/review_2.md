# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **Story index `## Scope register`: no derivation entry reaches the `PASS`-arm ledger sites that `task_3_plan.md` now changes or relies on (disposition (ii)).** Round 2's change to `task_3_plan.md` → `## Override G` adds a `change` to one site that has no row. It also makes two sites depend on the qualifier "a `PASS` carrying no questions", and neither has a row that records it. None of entries 1–5 reaches the following sites:
   - `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G`, the `**Zero-finding rounds — on a run whose review phase actually ran.**` paragraph (*"flip the `*f` entry (`A1.5f` / `A2f` / `C2f`) **immediately**"*). Task 3 now changes this site, but it has no row.
   - `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3`, these ledger template lines:
     - `C2g.    Skeptic review resolved (index committed — or PASS with no net-new findings, no file written)`
     - `C2m.    Skeptic meta-review PASS — or not owed (C2.1 returned PASS, so C2.2 never ran)`
     - `C2f.    Skeptic findings fixed (… or no index, the review having passed clean)`

     Each still reads as if any `PASS` resolves it.
   - Row 28's `*g` definition (*"or the reviewer passed clean and wrote none"*) and the `C2m` gloss beside it (*"not owed because C2.1 passed clean"*). Task 5's added sentence names only the review committed before a park. Task 5's **Depends on** restates the contract as *"`C2g` after C2.3 or a clean `PASS`"*, which is consistent only under Task 3's new reading of "clean" as question-free. Neither file says so.

   Use this corrected, strictly wider entry 3, which reaches every site above:
   ```
   git grep -nE 'One halt sits outside|without consulting the (ask-vs-assume )?policy|Branch review generated|a review is committed|index is committed|index committed|passed clean|PASS with no net-new findings|C2\.1 returned PASS|Zero-finding rounds' -- plugin
   ```
   Give each newly reached site a row:
   - The Zero-finding rounds paragraph: `change`, owned by Task 3.
   - The C2 template lines and the `C2m` gloss: `change` or `no-change`, with a reason.
   - The A1.5 / A2 template lines and the `### D.2` "passed clean" bullets that the wider command also reaches: `no-change`, since those phases raise no review questions and the Done-summary wording is unaffected.

   Task 5's §1.3 sentence should name a skeptic `PASS` carrying questions beside the review committed before a park.
2. **Story index `## Scope register`: derivation entry 5 reaches lessons-ledger rules that have no row (disposition (i)).** This is repeated from rounds 0 and 1. Round 2's new **Verification:** walk in `task_3_plan.md` rests on §1.7's "first `[ ]` entry". That makes these rules directly relevant:
   - *"A resume decision checks the saved walk for a parked step before it reads the ledger as "all done" …"*
   - *"A failed deterministic step (a commit, a ledger flip) parks so that answering it re-runs that step alone …"*

   Add a `no-change` row for each, with the reason it is honoured.
