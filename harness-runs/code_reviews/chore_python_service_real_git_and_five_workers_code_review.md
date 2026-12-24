# Code Review: chore_python_service_real_git_and_five_workers

## Context

**Branch:** `chore_python_service_real_git_and_five_workers`
**Date:** 2026-12-24
**Reviewed:** the whole branch diff against `origin/dev`: the split `git` lookup in `scripts/lib/gate-git-lib.sh`, its use in `scripts/python-service.sh`, gate 13j's 5 workers in `scripts/run-gates.sh`, the three `cli` suites that pin them, `devscene-flow-host/README.md` and `docs/development.md`. 15 run-artifact files excluded from the reviewed diff.

- **Behaviour.** One probe run through `python-service.sh --package graphscene probe` on this Mac, against Apple's real shim and the real `xcrun`, saw `git` resolve to the wrapper's link and on to Xcode's binary, saw `python3` still resolve to the package environment, returned the probe's own exit status `7` unchanged, and left no link directory behind. The directory was also gone after a `TERM`, an `INT` and a `HUP` sent to the wrapper.
- **Seen and not filed.** On a Mac with the shim, `probe` now runs as a child instead of through `exec`, so a `TERM` or `HUP` sent to the wrapper's process alone ends the wrapper while the probe runs on. The `test` and `run` sub-commands already start `uv` as a child in the same way, and no caller in this repository signals a `probe` wrapper alone. After a failed lookup, `check` repeats the lookup and its stderr line in each leg; the script's header says that a leg does its own lookup there.
- **Tests.** The cases the changed behaviour needs are present. This review ran no suite; whether they pass is for the Run gates phase.
- **Sweep.** The Pass 0 sweep exited `0` with no hits, so none became a finding. The two functions the change adds to the library, `gg_git_is_shim` and `gg_link_real_git`, are both called from `scripts/python-service.sh`.
- **Documentation evidence.** The test-function counts (3,746 and 4,084; 368 and 461), the unchanged runner files and the unchanged code behind gates 13c and 13g were re-run and match the text. The maintainer's four timings were taken while another harness run was active; the text says so, and uses them only to show that 5 workers is safe. The three findings below are what is left.
- **Per-unit findings.** No per-unit review folder exists for this branch, so nothing was carried over.

`devscene-flow-host`: no finding. The README's command and gating line match gate 13j's command, no other text in the tree still states 4 workers, and the package's source, tests and lock are untouched.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 3** — Restore the missing space in the `LIBRARY_SOURCE` declaration _(layer: cli)_
2. [ ] **Finding 1** — Stop calling the three cited gate 13j rounds successive _(layer: general)_
3. [ ] **Finding 2** — Stop claiming that one hand timing settles all four open points _(layer: general)_

---

## Should Fix

### 1. Gate 13 calls three rounds "successive" that are not
→ [finding_1.md](chore_python_service_real_git_and_five_workers_code_review/finding_1.md)

### 2. Gate 13 says a hand timing would settle four open points, and it cannot settle them all
→ [finding_2.md](chore_python_service_real_git_and_five_workers_code_review/finding_2.md)

---

## Nice to Have

### 3. `LIBRARY_SOURCE` lost the space after its `=`
→ [finding_3.md](chore_python_service_real_git_and_five_workers_code_review/finding_3.md)
