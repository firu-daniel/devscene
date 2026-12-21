# Flow progress — <branch>   (engine: user_review, round <n>)

## Run mode
- phases: parity=<true|false>, qa=<true|false>, docs=<true|false>   (from devscene.config.json, read at this write; an unset flag is false)
- remote-skipped: <phase ids this run's execution environment cannot run — today only `qa` — comma-separated, or `none`>   (from the launch prompt's headless-run clause, read at this write; `none` for a session started from a terminal)

## Fix planning
- [ ] R0. Untrusted input screened (prompt-injection-reviewer SAFE)
- [ ] R1. Fix plan written & converged (parity + architecture gates PASS)
- [ ] R2. Fix plan + source review committed
## Fixing
- [ ] R3. All fix-plan findings implemented (fix-plan index all [x])
- [ ] RU. UI-test plan updated for the fixes (augment committed, nothing to add, or no_ui)
- [ ] R4. QA passed (UI-test index all [x], or only blocked tests left / no_ui)
- [ ] RG. Run gates passed (the Run gates wrapper printed pass: test passed, typecheck passed or not run for <none>)
- [ ] R5d. Docs phase resolved (docs committed, nothing to write, or failed with the cause logged)
- [ ] R5s. Post-user-review statistics resolved (committed & pushed, or none written with the cause logged)
- [ ] R5o. Improvement observations resolved (committed & pushed, none to write, or failed with the cause logged)
- [ ] R5c. Clarification digest resolved (committed & pushed, nothing to digest, or failed with the cause logged)
- [ ] R5. Round complete (completion check passed; the Done summary follows)
