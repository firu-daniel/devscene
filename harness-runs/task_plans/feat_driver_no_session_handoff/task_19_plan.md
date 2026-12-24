### Task 19 — Record the decisions in the walker's decision document

**Goal:** `docs/flow-graph-walker.md` holds the decisions that ended the driver's hand-offs, and a reader of an older section learns that it is superseded.

**Depends on:** Task 14.

This document is a dated record: an older decision keeps its text, and a new section names what it supersedes, as `### The end-of-run checks — a step after the phase table` does.

**The decisions, with their dates:**

- 2026-12-19: the sandbox stays a setting, on by default, that a repository can turn off with `sandbox.optOut`. With it off, the driver runs the gates itself, unsandboxed; with it on, nothing a run wrote runs unsandboxed in a headless run. The driver acts only on the main checkout's launcher answering `in-session`, and asks it again on every start (`host/gate_round.py`).
- 2026-12-24: a docs phase found off while the docs entry is open parks the run, since the run recorded the phase as on and the completion check would refuse to finish over that difference. The park is at a node of its own, `switched_off`, so its answer cannot be confused with another failure's, and the answered run records the phase as off or writes the documents (`host/docs_phase_off.py`).
- 2026-12-24: a committed target list that cannot be read never parks the run; the entry is closed with the cause recorded, since the docs phase is best-effort (`host/docs_survey_step.py`).
- 2026-12-24: a headless run skips the interactive tests also when its ledger has their entry open. The setup row does it, because it runs on every launch and already commits the ledger and parks on a refused commit (`host/ledger_skips.py`).
- An open entry no row owns fails the run and is named; the only hand-off is `next: done` (`host/engine_run.py`).
- No fallback or migration for a run under way, since the graphs are unreleased.

### Targets

- `docs/flow-graph-walker.md`

**Work:**

- [ ] Add a section after `### A docs catalog run's section of the run summary`, in the document's form: the branch `feat_driver_no_session_handoff`, each decision with its reason, a list of what it supersedes by section and bullet, and a **Not yet run.** paragraph saying no real run has walked these paths and naming the suites that hold them.
- [ ] Name among the superseded: **Who runs the gates.** (*"Gates never run unsandboxed"*), **Every route but `pass` hands off at `G`.** and **No row runs past an unowned open entry** in `### Phase G — the Run gates row`; the hand-off sentences of the Phase D sections; and the `R4`, `RG` and `R5d` hand-offs of the user-review sections. Add a one-line pointer to the new section at each of those bullets, leaving their text.

**Verification:**

- Every section `git grep -nE 'hands? off at|hand-off (is now|after|at)|in-session' -- docs/flow-graph-walker.md` reaches either is the new section, carries the pointer, or is named in its superseded list.
- Every file and symbol the new section names exists.

**Deviations from plan:**

- The document never names `R4`, so no bullet carries a pointer for it; the new section names it under the rule that would have handed off there, **No row runs past an unowned open entry**.
- The verification command also reaches `### Not yet measured, and the hand step that measures it`, only because "plain-session" contains "in-session"; that section is about no hand-off and is left as it is.
- Pointers were also added where the command does not reach but the text states a superseded hand-off: **What stays.** in `### Which runs when`, **The watcher launches the driver first.**, **Two steps per launch.** and the opening paragraphs of Phase A and Phases A1.5 and A2, among others.
