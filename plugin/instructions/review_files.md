# Review files

## Resolved values

This file declares no token: every `<…>` name here is defined by its own text at its use site, or bound by the citing flow.

## The saving rule

A review that ran saves its review file at the path its dispatch names, creating the folder itself, whether it passed or failed and whether or not it found anything.

A reviewer that could not review saves none: it returned an `outcome` of `blocker`, it is an interactive test that returned `blocked`, or its phase is off.

## The verdict

| Review | Fails on |
|---|---|
| Task plan, user-review fix plan, UI-test plan, test fix plan, and the meta-review of a code or skeptic review | `${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The verdict`: a Must Fix only |
| Per-unit layer review | A Must Fix only |
| Business-parity, architecture and skeptic review of the implemented branch | Any finding: Must Fix, Should Fix or Nice to Have |
| Interactive test | Any finding |
| Documentation review | What its own definition states; it has no grades |
| Branch review | Returns no verdict; every finding is fixed |

In a review that fails on any finding, a `FAIL` whose findings are all Should Fix or Nice to Have carries a `must_fix_count` of `0`, and every finding goes through that phase's fix loop.

In a review that fails on a Must Fix only, a review whose findings are all Should Fix or Nice to Have is a `PASS`, and they stay in the saved file.

## A file with no finding

- **A flat findings file** is its usual heading, any header lines its own format requires, then the one line `No findings.`, with no `## Must Fix`, `## Should Fix` or `## Nice to Have` heading.
- **A split index** is its `## Context` paragraph, then `## Phase 2 Readiness — Ordered Fix List` holding the one line `No findings.` and no entry, with no severity section and no `finding_<N>.md`.
- **A plan round's file** keeps the shape `${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The round file` gives it.

A severity heading appears in any review file only when an item sits under it.

## Reading a saved review

A saved file alone never means there is something to fix, on a first pass and on a resume alike. A fix loop is opened by the verdict a reviewer returned, or on a resume by a `[ ]` entry in the readiness list of an index the ledger or the branch shows committed. An index with no `[ ]` entry has nothing to fix.

For a split review that fails on any finding, the readiness list settles a disagreement with the returned verdict:

- A `PASS` over an index listing an entry is read as `FAIL`.
- A `FAIL` over an index listing none is a return that fails `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return`.

An uncommitted review file an interrupted session left is never a result: the review runs again and replaces it.

## Who may cite this

These documents point at a section of this file:

- `${CLAUDE_PLUGIN_ROOT}/agents/architecture-reviewer.md`
- `${CLAUDE_PLUGIN_ROOT}/agents/branch-reviewer.md`
- `${CLAUDE_PLUGIN_ROOT}/agents/business-parity-reviewer.md`
- `${CLAUDE_PLUGIN_ROOT}/agents/layer-reviewer.md`
- `${CLAUDE_PLUGIN_ROOT}/agents/qa-tester.md`
- `${CLAUDE_PLUGIN_ROOT}/agents/review-plan-reviewer.md`
- `${CLAUDE_PLUGIN_ROOT}/agents/skeptic-reviewer.md`
- `${CLAUDE_PLUGIN_ROOT}/agents/ui-tests-plan-reviewer.md`
- `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md`
- `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md`
- `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md`
- `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md`
- `${CLAUDE_PLUGIN_ROOT}/instructions/qa_test_instructions.md`
- `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_core.md`
- `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md`
- `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_core.md`

A citer **points and never restates**, and no plugin asset beyond this list points at this file. A new citer joins this list. An edit that rewords or moves a heading updates every roster member in the same change. A document outside the plugin cites this file by its repo-relative path and is not a roster member.
