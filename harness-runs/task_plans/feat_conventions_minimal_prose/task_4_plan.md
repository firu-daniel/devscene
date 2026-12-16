### Task 4 — Carry the entry in `conventions-reviewer` and grade documents by it: check (18) and corpus check `C7`

**Goal:** Give the conventions reviewer the same `## Minimal prose — every line carries a rule` entry that `plugin/agents/layer-implementer.md` carries, and make it a check. Non-rule prose in a conventions document draws a finding whose correction states the rule without the argument. This holds on the document pass, as check (18), and on the corpus pass, as `C7`.

**Depends on:**

- **Task 2**, which leaves the source section in `plugin/agents/layer-implementer.md`: the heading line `## Minimal prose — every line carries a rule` and every line after it up to, but not including, `## Read first`. Copy it byte-for-byte. **Task 6's** test compares the copy with the source and fails on any difference. That section defines non-rule prose as *"a sentence that is not itself a rule: the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it"*, allows *"the one sentence a reader needs to apply the rule correctly at the point of use"*, and closes with the exemption sentence *"The document contract's required parts are never non-rule prose: the `> **Read this when:**` banner, the example, each rule's provenance, the document-level provenance line with any closing clause naming a hand edit, the `## Not determined` entries, and the rule block kept from the shipped skeleton."* That section is where the exemptions are stated; check (18) points at it and lists none of its own beyond the sweep table.
- **Task 1**, after which the shared cross-layer skeleton carries a rule block and the generic-layer skeleton still carries none.
- **Task 3**, which already spells the corpus check-id range `` `C1`–`C7` `` in the writer's contract. This task's `C7` is the check that range names, and its title is exactly **Non-rule prose across the set**.

**Where this task stops.** This reviewer has no severity band and no verdict (`## What you do not do`, "No severity band and no verdict field"). It therefore carries **no** Must Fix grading phrase and **no** `finding_grades.md` citation, and `cli/test/must-fix-triggers-corpus.test.mjs` would fail on either. The grade other reviewers give is **Task 5's**. No conventions document is edited.

### Targets

- `plugin/agents/conventions-reviewer.md`
- `plugin/schemas/conventions-reviewer.return.json`

**Work:**

- [ ] **The entry.** Insert the copied section as a new `##` section directly before `## What to verify`. Keep the `## House rules` line `**Minimal prose.** State the rule, not the argument for it.` exactly as it is. It governs this reviewer's own returned findings, which the entry, binding durable files only, does not reach.
- [ ] **Check (18), document pass.** Append item `18.` after item `17.` in `## What to verify`, opening exactly `18. **Every line carries a rule.**`. That `18.` line itself carries the citation `` `## Minimal prose — every line carries a rule` `` — for example `18. **Every line carries a rule.** Apply `## Minimal prose — every line carries a rule` above to every sentence of the document: a sentence of non-rule prose, as that section defines it, is the finding.` — so the first content point below sits on the `18.` line, never in a sub-bullet under it. **Task 6's** test asserts the citation on that line. The remaining content may follow as sub-bullets. Its content:
  - apply `## Minimal prose — every line carries a rule` above to every sentence of the document: a sentence of non-rule prose, as that section defines it, is the finding (on the `18.` line, as stated above);
  - the text that section exempts is never this finding — the one sentence a reader needs at the point of use, and the document contract's required parts its exemption sentence names. Point at the section for them; do not list them again in (18). The one exemption (18) states itself is the reviewer-specific one: on `target: sweep`, the `## Sweep rows` table is never this finding;
  - a rule restated from the document that owns it is this finding, with `shared_document` as that owner where the restated rule is the shared document's;
  - **Concrete correction:** quote the sentence and give the rule it stands in for, stated as a direct instruction without the argument, or delete it where it stands in for no rule.

  In the same section:
  - change `**Checks (1)–(17) below are the document pass's**` to `**Checks (1)–(18) below are the document pass's**`;
  - in check (16)'s sweep run list, change `Run (1), (2), (3), (7), (8), (10), (11), (14) and (15):` to `Run (1), (2), (3), (7), (8), (10), (11), (14), (15) and (18):`, and add a sub-bullet stating that **(18)** reads every line outside `## Sweep rows`;
  - in check (2), change `(the shipped generic-layer and shared cross-layer skeletons carry none)` to `(the shipped generic-layer skeleton carries none)`.

  Keep item 17's line byte-identical. `cli/test/workflow-park-point-corpus.test.mjs` keys on `17. **The workflow-edit rule is where it is owed.**`.
- [ ] **`C7`, corpus pass.** In `## The corpus pass — what to verify`:
  - add after `C6.` a paragraph opening exactly `C7. **Non-rule prose across the set**`, written as **one line** that carries the literal `check (18)` (**Task 6's** test asserts it on that line), running check (18)'s test, with the exemptions check (18) applies and its correction, over every member of `corpus_documents`. That includes `role: context` members, which had no document pass this run, and the `target: project` member's two composed sections;
  - state in it that a rule restated from **another member** that owns it is `C3`, never `C7`, and that a finding fires under one id;
  - change `The ids below are `C1`–`C6`` to `` `C1`–`C7` ``;
  - in the **Disjointness** paragraph, add `C7` as a third named exception beside C2's actor-name clause and the `target: project` member;
  - in `### Return fields` → `check_id`, change `` `C1`–`C6` for a corpus check `` to `` `C1`–`C7` for a corpus check ``.
- [ ] **`## What you do not do`.** Change `**Checks (9) and (10) are not that.**` to `**Checks (9), (10) and (18), and `C6` and `C7`, are not that.**`, so the no-nitpick line does not suppress the new check. Keep the rest of the section.
- [ ] **Schema.** In `plugin/schemas/conventions-reviewer.return.json`, change the `check_id` description from `C1-C6 for a corpus check, …` to `C1-C7 for a corpus check, …`. Change only that string: no key, type or required set.

**Verification:**

- `grep -c '^## Minimal prose — every line carries a rule$' plugin/agents/conventions-reviewer.md` prints `1`. The section extracted with `awk '/^## Minimal prose — every line carries a rule$/{c=1} c&&/^## /&&!/Minimal prose/{exit} c'` is identical to the same extraction from `plugin/agents/layer-implementer.md`.
- `grep -n '^18\. \*\*Every line carries a rule\.\*\*\|^C7\. \*\*Non-rule prose across the set\*\*' plugin/agents/conventions-reviewer.md` shows both lines. `grep -n '^18\. \*\*Every line carries a rule\.\*\*.*## Minimal prose — every line carries a rule' plugin/agents/conventions-reviewer.md` shows exactly one line, and `grep -n '^C7\. \*\*Non-rule prose across the set\*\*.*check (18)' plugin/agents/conventions-reviewer.md` shows exactly one line. `grep -n 'C1`–`C6\|C1-C6' plugin/agents/conventions-reviewer.md plugin/schemas/conventions-reviewer.return.json` finds nothing.
- `grep -n 'Must Fix\|finding_grades' plugin/agents/conventions-reviewer.md` finds nothing.
- `grep -c 'Read this when:\*\*` banner' plugin/agents/conventions-reviewer.md` prints `1`: the banner is named as exempt only inside the copied entry, never again in check (18). Read through: a `## Not determined` entry, or a document-level provenance line ending `edited by hand after #<number>`, meets neither check (18)'s nor `C7`'s finding condition.
- Read through: a conventions-document sentence that argues for a rule, for example *"Errors go through `Reporter` because a test can then diff the output"*, meets check (18)'s finding condition on the document pass and `C7`'s on the corpus pass. Both corrections read *"Route every error through `Reporter`."*

- **Deviations from plan:**
  - **Assumption:** the corpus-pass intro's `a space disjoint from (1)–(17)` was changed to `(1)–(18)`, so the stated document-pass id space includes check (18). The plan did not list this edit; one token, reversible.
  - **Assumption:** the **Disjointness** paragraph's `**Two exceptions, both named where they are stated:**` was changed to `**Three exceptions, each named where it is stated:**`, with `C7` added third. It is added third so that the next paragraph's `The second of those exceptions is .claude/CLAUDE.md` stays correct. Reversible wording.
