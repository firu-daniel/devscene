# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **Story index — `Top risks:` is still seven sentences, against "2–3 sentences, never a list"** (`plugin/agents/task-plan-writer.md` → step 7 (a), the **story-level background only.** bullet). It also still carries Task 1's test-case mechanics ("Task 1 restores the mode in a `finally` and skips under uid 0"), which `task_1_plan.md` already holds. No consumer's step fails on this. Cut it to three sentences, one risk each, each naming the task that guards it. The Context body otherwise passes: the bullet's `awk` command counts 470 words (the limit is 500).
2. **Story index — `## Scope register` row 4 still locates its site by line coordinate alone** ("`docs/cli.md` lines 462 and 528 (the `SG6` / `SG1` citations …)"). Name the section heading, or quote a substring of each line.

## Nice to Have
1. **`task_2_plan.md` — the per-call messages are now observed, not only expected.** This round's reviewer ran the plan's reproduction command verbatim in scratch on this macOS host, with `<dir>` substituted. It printed `e-false`/`d-false` for both paths and `existsSync true`, and every call failed with `EPERM`, with these messages: `EPERM: operation not permitted, stat '<dir>/.ssh'` (statSync), `… lstat '<dir>/.ssh'` (lstatSync and realpathSync), and `… realpath '<dir>/.ssh'` (realpathSync.native). `.netrc` gave the same set. These match the "expected output" the row is told to state. The row could say that a later re-run of the reproduction matched them. It need not, because the provenance split it plans is accurate as written.
2. **`task_1_plan.md` — the file-header bullet cites `docs/sandbox-verification.md` §5 F18 before Task 2 creates it** (carried from round 0). This is harmless on one branch.

## Checks run (record)
- **Round-0 Must Fix resolved.** Both `task_1_plan.md` and `task_2_plan.md` now carry the complete reproduction command, with `<dir>` as the placeholder and no `…` inside it. Each says that the planning session's exact invocation was not kept. Each keeps the one message captured from a run (`lstat '<home>/.ssh'`) apart from the per-call messages, which they label as the reproduction's expected output. I re-ran the command, and its output matches every outcome and every expected message the plan states.
- **Structure and correspondence.**
  - The story index's headings are in order, and the readiness heading is byte-exact, placed immediately after Context. There is no `## Tasks` and no `## Rejected findings`.
  - The readiness list and the files correspond 1:1 (Task 1 ↔ `task_1_plan.md`, Task 2 ↔ `task_2_plan.md`). Headings and titles agree.
  - Each per-task file has Goal, `### Targets`, `**Work:**` and `**Verification:**`. Task 2 carries a `**Depends on:**` that restates Task 1's helper contract and the `(sb6)` title verbatim.
- **Architecture and granularity.**
  - Each task has a single layer tag, `cli` then `general`, with the catch-all last.
  - Points are 15 and 10, and Work bullet counts are 5 and 3, so both tasks are within budget.
  - No task targets a conventions document or a workflow file.
- **Task 1 against the tree.**
  - These quotes and claims hold: `expectedSeatbeltProfile`'s `if (!existsSync(q)) continue;` and `realpathSync(q)` lines, the `canonicalAnyway`/`isDir`/`present` bodies, the `accessSync`/`constants`/`chmod`/`symlink` imports, the fixture's `home/.ssh` and `home/.netrc`, `f.launch`'s env override, and `expectedSeatbeltProfile`'s `{ home }` option.
  - The launcher's credential loop is quoted correctly (`launch-sandboxed-gates.sh` lines 595–597), and so are `lsg_deny_write_var`'s two `|| continue` sites and `hr_canonical_path_nogit`'s three steps.
  - The `(sb6)` outcomes follow from that code: `link/.ssh` gets a literal rule only, because `cd -P` into a mode-000 directory fails; `.netrc` gets both rules.
  - The single-file test command matches `.claude/context/conventions.md` → `## The testing bar`. No forbidden run is planned, no tree guard is named, and no write-then-delete step is planned.
- **Task 2 against the tree.** These anchors resolve: §5 (`| # | Failure | Rows | Follow-up |`, F17 last, F18 free), **Since then.**'s "SG1–SG6, all owed." sentence, and §11's **Departure, as GS1's.** with `bash <target>/sbx_sg_test.sh`. No SG cell is edited.
- **Scope register.** I re-ran the command entry verbatim. Every hit (`docs/sandbox-verification.md` 17, 543, 546, 548, 1126, 1130–1135; `docs/cli.md` 462, 528; `docs/flow-graph-walker.md` 645, 647; `docs/sandbox-record.md` 32, 38, 283–288, 300, 304, 305; `docs/watcher.md` 271) is a row. I re-walked the procedure entry: hits only at `harness-runs/README.md:9` and `harness-runs/lessons.md:99`, both rows. There is no gap.
- **Lessons, laundering, parity.** No lessons-ledger entry is repeated, and no plan text fails the laundering check. `phases.parity` is `false`, so the parity group was skipped.
