# Architecture review — feat_driver_no_session_handoff

## Context

Branch `feat_driver_no_session_handoff`, reviewed 2026-12-24 against `origin/dev`: 99 changed files in `devscene-flow-host/`, `cli/templates/`, `plugin/docs/`, `docs/`, the root documents and `scripts/flows/`. 31 run-artifact files excluded from the reviewed diff. The layering holds: every new module sits in the flow host's `host` layer, imports point down only, `graphscene` is reached through its public surface, the park's prose is a template, and the self-adopted graphs match the shipped ones. Two Should Fix findings remain: one identity test written in two modules, and one park edge the agreement check does not hold. One departure was checked and is licensed: `host/gate_round.py` runs the run copy's `run-test-suite.sh`, against `.claude/context/devscene-flow-host.md` → `## Errors` ("scripts and trusted paths come from the main checkout, never the run copy"). The task prompt's decision of 2026-12-19 has the driver run the gates itself, unsandboxed, when the sandbox is off, the module docstring bounds the exception, and the rule's restatement is already recorded as a `stale-rule` entry in the branch's improvement observations.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Give the `switched_off` origin test one owner _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Hold `switched_off`'s `landed_wrong` park in check 14 _(layer: devscene-flow-host)_

## Should Fix

### 1. Give the `switched_off` origin test one owner

→ [finding_1.md](feat_driver_no_session_handoff_arch_review/finding_1.md)

### 2. Hold `switched_off`'s `landed_wrong` park in check 14

→ [finding_2.md](feat_driver_no_session_handoff_arch_review/finding_2.md)
