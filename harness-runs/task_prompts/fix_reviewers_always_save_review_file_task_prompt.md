## Goal

Make every reviewer that runs save its review file, including when it finds nothing, and change the end-of-branch reviewers so that any finding, whatever its grade, fails the review and gets fixed.

Today the architecture and business-parity reviewers, when they review the implemented branch, must return `PASS` and write no file unless they have a Must Fix. A Should Fix or Nice to Have they find is dropped, while the same finding from the branch reviewer or the skeptic reviewer is fixed. Whether a clean review leaves a file also differs from one reviewer to the next.

## Decided

- **One saving rule for every reviewer:** a review that ran saves its file, whether it passed or failed and whether or not it found anything. A reviewer that could not review, or whose phase is off, saves none. An interactive test that was blocked counts as one that could not review.
- **What makes each review fail:**

  | Review | Fails on |
  |---|---|
  | Task plan, user-review fix plan, UI-test plan, test fix plan | A Must Fix only |
  | Meta-review of a code or skeptic review | A Must Fix only: it reviews something close to a plan, so it follows the plan reviews' rule |
  | Per-unit layer review | A Must Fix only |
  | Business-parity, architecture and skeptic review of the implemented branch | Any finding: Must Fix, Should Fix or Nice to Have |
  | Interactive test | Any finding |
  | Documentation review | What fails it today; it has no grades |
  | Branch review | Returns no verdict, as today; all its findings are fixed |

- A plan review or meta-review with no Must Fix passes, and its Should Fix and Nice to Have findings stay in the saved file as a record that no loop acts on.
- Every finding of a failed end-of-branch review goes through that phase's fix loop.
- **A saved file alone never means there is something to fix.** That holds for the run driver and for the engine session alike, on a first pass and on a resume.
- In the `feat_test_fix_loop_driver` run on 2026-12-13, the architecture reviewer found a single Should Fix and wrote its files. It then had to return `PASS` and could not delete them, and the driver parked the run over the leftover index.
- The graph-driven run phases are not released to any adopter. A run paused or parked before this change and resumed after it needs no fallback or migration.

## Not this branch's work

- How a finding is graded.
- Moving a review that the run driver does not run today onto the driver.

## Done when

Shown by tests on this branch that drive the run driver with stubbed agents:

- An architecture or business-parity review of the branch whose only findings are Should Fix or Nice to Have is accepted as a `FAIL` with no Must Fix. Its review is committed, each finding is fixed in its own commit, and the phase closes.
- An architecture, business-parity or skeptic review of the branch that finds nothing passes. Its file is committed, no implementer is dispatched, and the run goes on to the next phase without parking.
- A drive stopped after a clean review's file is committed resumes at the next unfinished step, without reviewing again or opening a fix loop.
- A drive killed after a reviewer wrote its file but before it was committed reviews again on resume, and never takes the leftover file as that review's result.
- A drive stopped in the middle of a fix loop resumes at the first open finding, without reviewing again.
- A skeptic review that finds nothing but has questions still parks. After the answers, it passes if they add no finding, and its findings are fixed if they add one.
- A meta-review with no Must Fix passes, whether it found nothing or only Should Fix and Nice to Have. Its file is committed with the review it graded, and the review's author is not dispatched again.
- A task plan or test fix plan review with no Must Fix passes with its file saved, whether it found nothing or only Should Fix and Nice to Have. One with a Must Fix fails as it does today.

Holding in the instructions the agents and the engine session follow:

- For every reviewer in the table, the agent's instructions, its return schema and the instructions that read its return state the same verdict and saving rule, with the case of only Should Fix and Nice to Have findings spelled out.
- A Should Fix or Nice to Have from a unit's earlier layer review that is still unfixed reaches the branch review, even when a later review of that unit saved a file without it.
- A passing interactive test's file is committed, and a round whose tests all passed opens no fix loop and leaves nothing uncommitted.
