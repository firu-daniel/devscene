### Task 3 — Route `park_point_landed` through the unit loop's instruction cores

**Goal:** The prose unit loop closes a unit on `park_point_landed` in every row. It skips per-unit review, continues to the next layer or the commit, never parks or escalates, and flips the readiness entry. The cores that list which implementer returns do not escalate name the new outcome too.

**Depends on:** Task 2, which defines `park_point_landed` in `plugin/agents/layer-implementer.md` → `### Return fields`. That definition: the unit is a park point whose person-made change is on `HEAD`, and this layer changed no file. It carries a required one-line `` `layer-implementer.cause` `` naming the commit on `HEAD` that carries the change, or, for a deletion, that the path is absent at `HEAD`, plus the optional `flags`. This task routes that outcome and restates none of its admissibility test.

**Background this task acts on.**

- The prose loop's commit call passes no `--require-work`. The commit step lands an index-only commit with the body record `mark <unit token> done — <set>` (`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_body_record`), and the unit's detail file sits in that index-only set. So the close needs no commit argument. A `## Disposition` or `## Already passing` record in the detail file still wins that body line.
- `.claude/context/plugin.md` → `## Writing agent prose` and the lessons-ledger rule *"State a new behaviour once, in the section that decides it, and cite it from everywhere else"*:
  - The close is stated once, in `unit_loop_core.md` → `### The dispositioned outcome` → `#### The park-point close`.
  - The other two cores add the token to their existing enumerations and cite that section.
  - Every cited heading stays byte-identical.

**Where this layer stops.** Prose only. The graph edges are Task 1's. The host's commit and progress clause are Task 4's. Task 4 narrates the clause as `park point landed: <cause>`, and step 6 here must name that same clause.

### Targets

- `plugin/instructions/unit_loop_core.md`
- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/user_review_fixes_instructions_core.md`

**Work:**

- [ ] `unit_loop_core.md` → `## Mode contract — bindings this file uses`:
  - In the `<escalate>` row's parenthetical *"an `outcome` of `prohibited`, or of `already_passing` on row `G.4`, takes `### The dispositioned outcome` and never reaches this binding"*, add `park_point_landed`.
  - In the paragraph opening **The third unit outcome adds none either.**, its *"Its second outcome, `already_passing`, adds no binding either"* names both other outcomes, `already_passing` and `park_point_landed`.
- [ ] `unit_loop_core.md` → `## The unit loop` step 3:
  - In the sentence naming the fields the check reads, add `park_point_landed` to the outcomes `` `layer-implementer.cause` `` is read for.
  - After the `already_passing` routing bullet, add: *An `outcome` of `park_point_landed` → `### The dispositioned outcome`'s route, per its `#### The park-point close`, keeping each `` `layer-implementer.flags` `` item for step 6.* No row restriction.
- [ ] `unit_loop_core.md` → `### The dispositioned outcome`:
  - Its opening sentence names `park_point_landed` as a further way in, applying to every row.
  - After `#### The already-passing close`, add `#### The park-point close` in the same five-bullet shape:
    - **Shared with the dispositioned route:** the same list as the already-passing close.
    - **What it means:** the unit is a park point and the change a person makes by hand is already on `HEAD`, so this layer changed no file. Its admissibility test is `layer-implementer`'s.
    - **Its record:** none in the detail file.
    - **Its commit argument:** none. The commit step writes its `mark <unit token> done — <set>` line, and a `## Disposition` or `## Already passing` section wins over it.
    - **Its progress clause:** `park point landed: <cause>`.
- [ ] `unit_loop_core.md` → step 6: after the `already passing: ` sentence, add that a layer that took `#### The park-point close` adds the clause `park point landed: ` followed by its `` `layer-implementer.cause` ``, verbatim, in the same no-halt shape. It is added beside the one dispositioned or already-passing clause and never replaces it.
- [ ] The two other cores, each enumeration extended by `park_point_landed` alone:
  - `plan_orchestration_instructions_core.md`: the stop-condition bullet's **One exclusion:** (*"an `outcome` of `prohibited`, or on row `G.4` of `already_passing`"*).
  - `user_review_fixes_instructions_core.md`: the `<escalate>` row's parenthetical and the stop-condition bullet's **Not one kind:**.

**Verification:**

- `git grep -n park_point_landed -- plugin/instructions` shows every site above and no other file.
- `grep -n '^#### ' plugin/instructions/unit_loop_core.md` lists `#### The already-passing close` unchanged and the new `#### The park-point close` after it.
- `git diff -- plugin/instructions` changes no existing heading text. Every `→ ### …` / `→ #### …` citation in the three files still resolves.
- Read end to end, a unit on any row whose implementer returns `park_point_landed` reaches step 5 with review skipped. It reaches no `<escalate>`, and its step-6 line ends `; park point landed: <cause>`.
