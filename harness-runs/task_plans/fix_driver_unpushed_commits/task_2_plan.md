### Task 2 — Add `--hold-workflows` and `pushed: held` to the commit wrapper

**Goal:** a caller of `commit-on-branch.sh --push` can ask for the hold, and learns from the wrapper's answer that the push was held.

**Depends on:** Task 1, which owns `push-branch.sh`. The contract used here: `push-branch.sh --hold-workflows <target>`, the flag first, exits 0 and, when a commit to send changes a workflow file, prints one line opening `push-branch.sh: holding the push: ` and one `push-branch.sh: held workflow path: <path>` line per file, pushing nothing and recording nothing.

**Where this task stops.** `--push` alone behaves as today, so the commit steps an agent runs keep the refusal. The one caller of the new flag is the flow host's `commit_artifact` (Task 5). The copy under `scripts/` is Task 13's.

### Targets

- `cli/templates/scripts/commit-on-branch.sh`
- `cli/test/commit-on-branch-exits.test.mjs`

**Work:**

- [ ] Parse `--hold-workflows` as a front-end flag with no value: given twice is the usage error `--hold-workflows is given twice`; without `--push` it is the usage error `--hold-workflows needs --push`. Accept it for every `--unit` and `--artifact` form that takes `--push`, and show `[--push [--hold-workflows]]` in `FE_USAGE` and in the header's usage lines.
- [ ] `fe_push`: with the flag, run `push-branch.sh --hold-workflows "$top"`. A child line opening `push-branch.sh: holding the push: ` sets `pushed=held`. The precedence is `failed`, `refused`, `held`, `gone`, `yes`.
- [ ] `fe_nothing_exit`: after `fe_push`, print `pushed: held` on stdout when the push was held, then exit 3. Any other value prints nothing there, as today, so no other exit-3 answer changes.
- [ ] Header, **THE PUSH.** and **THE RETURN**: state the flag, the sixth value `held` and the exit-3 line.
- [ ] Tests, using the suite's `plantPush` stub for the child's lines: `--push --hold-workflows` passes the flag first to the push script; a hold answers `pushed: held` with exit 0 after a commit, and `error: nothing to commit` then `pushed: held` with exit 3; `--push` alone passes no flag; the two usage errors commit nothing. One case runs the real push script over a commit adding `.github/workflows/x.yml` and asserts that the bare remote is unmoved and no record is written.

**Verification:**

- `npm test --workspace cli -- test/commit-on-branch-exits.test.mjs` passes.
- A refusal line naming `commits to send` still answers `pushed: refused` with the flag given.
