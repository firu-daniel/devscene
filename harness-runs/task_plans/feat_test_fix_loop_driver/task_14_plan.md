### Task 14 — Correct the hand-off text in the schema, `docs/config.md` and `docs/watcher.md`

**Goal:** Make the adopter-facing description of `execution.scriptDrivenPlanning`, and the watcher's account of the driver, true for Phase G after this branch.

**Depends on:** Task 1, which changed the matching doc comment in `cli/src/config/model.ts` and uses the phrase `Phase G's gate rounds, test fix plans and fix loop`; and Tasks 8 and 9, whose behaviour the watcher's text describes.

### Targets

- `schemas/devscene.config.schema.json` — the `scriptDrivenPlanning` `description` only.
- `docs/config.md` — the `execution.scriptDrivenPlanning` row.
- `docs/watcher.md` — the paragraph opening **The sequence: the driver, then the engine session, in one launch subshell.**

**Work:**

- [ ] **The schema.** Replace both statements of Phase G's part with Task 1's phrase. The parenthesis also names G.4's fixes, the next round's gates and the round-cap park. "Phase D after a passing gate round, and Phase G otherwise" becomes: Phase D after a passing gate round, and Phase G where the gate launcher answers `in-session`.
- [ ] **`docs/config.md`.** The same two changes. Replace the sentence listing what hands the engine session Phase G: only a launcher that answers `in-session` (the base profile's sandbox off) does; the driver fixes a committed plan's open findings itself, and a `fail` at the round cap parks the run.
- [ ] **`docs/watcher.md`.**
  - The Run gates row's sessions are its test fix plan writer (`write`, `revise`), its architecture gate (`arch`) and one implementer per finding (`implement`).
  - "at `G` after any other" becomes: at `G` only when the launcher answered `in-session`.
  - The answered escalations named on `consumed:` are delivered to a unit's implementer on any loop row **or to a finding's on the Run gates row**, not on the implementation row alone.

**Verification:**

- `git grep -nE "Phase G otherwise|and its test fix plan|hand the engine session Phase G|after any other" -- schemas docs/config.md docs/watcher.md` prints nothing.
- The schema stays valid JSON, and its diff touches one `description` string.
- The three descriptions and `model.ts`'s comment name the same Phase G scope.
