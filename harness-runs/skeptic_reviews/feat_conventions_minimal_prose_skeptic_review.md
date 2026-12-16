# Skeptic Review: feat_conventions_minimal_prose

## Context

**Branch:** `feat_conventions_minimal_prose`. **Date:** 2026-12-16. **Base:** `origin/dev` (`defaultBranch` is `dev`).

**What was reviewed.** The whole branch diff, 13 files, reviewed adversarially and by segment:
- the four copies of the `## Minimal prose — every line carries a rule` entry;
- check (18), `C7` and the schema `check_id` text in `conventions-reviewer`;
- the `finding_grades.md` rows and the three Prose-volume paragraphs;
- the shared skeleton's rule block and footer;
- `minimal-prose-corpus.test.mjs`, its four `treeGuards` entries, and the Gate 8 plant.

27 run-artifact files excluded from the reviewed diff.

**De-duplicated against:**
- `harness-runs/code_reviews/feat_conventions_minimal_prose_code_review.md`, Findings 1–4, all applied;
- `harness-runs/architecture_branch_reviews/feat_conventions_minimal_prose_arch_review.md`, no findings;
- `harness-runs/lessons.md`.

There is no parity review: `phases.parity` is `false`. The planning rounds carry no `## Incidental findings (not gating)` section, and no task file records an `**Assumption:**` line.

**Checks.**
- **Check 1 (wiring).** Every new pointer resolves:
  - check (18) and `C7` reach the entry;
  - `(4b)` applies the entry above it;
  - `prior_rule_block` and check (2) no longer claim the shared skeleton carries no block, and no stale "carries none" claim remains elsewhere;
  - the test holds every copy.
- **Non-rule prose outside the plugin.** The shipped skeleton's **One harness rule** block in `cli/templates/claude/context/conventions.md` and the `docs/development.md` Gate 8 `C7` plant were checked against the same non-rule-prose definition Finding 1 applies; nothing found.
- **Check 3 (citations).** The `finding_grades.md` → `## Calibration` pointer and the `shared_document` owner both resolve.
- **Check 2** is inert. **Checks 4–5** found nothing that applies.

**Headline:** one net-new Must Fix. The entry's closing sentence is an argument for the rule, not a rule. This branch copies it into two agent files and one command file, and the same entry forbids that kind of sentence.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Replace the entry's closing "stated here because it is harness doctrine" sentence with a direct instruction in all four copies _(layer: plugin)_

## Must Fix

### 1. The copied entry's closing "stated here because it is harness doctrine" sentence is an argument, added to three agent and command files
→ [finding_1.md](feat_conventions_minimal_prose_skeptic_review/finding_1.md)

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, and no divergence was marked intentional.
