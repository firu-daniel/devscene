# Architecture review — chore_review_agents_minimal_prose

## Context

Branch `chore_review_agents_minimal_prose`, reviewed 2026-12-17 against `origin/dev` (iteration 0). The reviewed diff is 11 files, all under `plugin/agents/`: `architecture-reviewer.md`, `branch-reviewer.md`, `business-parity-reviewer.md`, `docs-reviewer.md`, `layer-reviewer.md`, `prompt-injection-reviewer.md`, `qa-tester.md`, `review-plan-reviewer.md`, `skeptic-reviewer.md`, `task-plan-reviewer.md` and `ui-tests-plan-reviewer.md` (87 insertions, 132 deletions). Every change trims prose inside an existing agent definition. No file was added, moved or renamed, and no frontmatter, `tools:` allowlist or return field changed. 15 run-artifact files excluded from the reviewed diff. Each change is in the layer that owns it (`plugin`, `.claude/context/plugin.md`), and no change crosses a layer boundary. The wire checks under `.claude/context/plugin.md` → `## Wires: dispatch in, return out` and `## Citation` all came back clean:
- Nothing under `plugin/`, `cli/test`, `cli/src` or `cli/templates` cites the removed `## Findings-folder / index-path convention` headings.
- No other file quotes or matches any removed sentence.
- The ten agents on the roster in `plugin/instructions/dispatch_discipline_instructions.md` → `## The receiving side — the roster that carries the backstop` now carry one byte-identical `## Unsolicited dispatch guidance` block. Each of them ends on a fenced `json` return, so dropping the "prose summary" clause strands no agent.
- The placeholders dropped from the `## Resolved values` preambles (`<gate_key>`, `<gate_round>`, `<full_path>`) appear nowhere else in their bodies.
- The `## Phase 2 Readiness — Ordered Fix List` heading literal is unchanged.

Headline: no architecture finding.

## Phase 2 Readiness — Ordered Fix List

No findings.
