# Architecture review — round 2

verdict: PASS
review_mode: converging

## Should Fix
- **`task_6_plan.md` puts the `run-summary.sh` incomplete-workspace case in `cli/test/flow-host-provision.test.mjs`. That suite owns provisioning, not the caller's refusal.** `cli/test/run-summary-script.test.mjs` already exists, and its header states the rule this change widens: *"an unprovisioned checkout is refused with exit 2, one stderr line naming the provisioning remedy and nothing on stdout"*. It also holds the matching case, *"an unprovisioned checkout is refused with the provisioning remedy, and nothing runs"*. `.claude/context/conventions.md` → `## The testing bar` says *"A test file opens with the rule it exists to enforce"*. As planned, the new run-summary case lands in a suite whose header only says *"Rewrite the header's rule to the workspace"*, and the owning suite's header keeps calling the provisioning remedy the only one. Fix either way:
  - add `cli/test/run-summary-script.test.mjs` to `task_6_plan.md`'s `### Targets`, with the status-`2` case and a header rule naming both remedies; or
  - keep the case where it is and have Task 6's header rewrite say that the suite also covers how each caller answers an incomplete workspace.

  This is not a Must Fix. The existing case still passes because the `init` fixture ships the workspace root files, and the stale text is a test header, so no step fails.

## Nice to Have
- `task_6_plan.md` spells the status-`2` remedy `npx devscene init --upgrade` separately in each of the three callers, while the library prints the cause with no remedy. That is consistent with how the status-`1` remedy is spelled today. One sentence in the rewritten `hr_flow_host_missing` comment, naming the three callers that carry the status-`2` line, would tell a later maintainer where the copies are.
