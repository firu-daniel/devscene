# Run summary — refactor_python_workspace_layout

## Task run

**Outcome:** ready for review — 56 commit(s) on refactor_python_workspace_layout ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 13 of 13 done (155 of 155 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** passed clean (no findings)
- **Branch review:** converged on attempt 1
- **Review fixes:** passed clean (no findings)
- **Skeptic review:** passed clean (no findings)
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/refactor_python_workspace_layout/statistics.md
- **Improvement observations:** 18 observation(s) logged → harness-runs/improvement_observations/refactor_python_workspace_layout.md
- **Clarification digest:** 4 clarification(s) digested → harness-runs/clarification_digests/refactor_python_workspace_layout.md

### To check in your review

**Assumptions:**
- Task 5: `python-packages-staged.test.mjs` → `npm pack lists the staged Python files` asserted `dist/python/devscene-flow-host/uv.lock`, which this task stops staging; the plan's work list does not name that case. Its expected list now carries `dist/python/<file>` for each `FLOW_HOST_WORKSPACE_FILES` entry in place of the member lock. Reversible: one list in one test case.
- Task 8: "the rendered profile write-protects the link's resolved target" is asserted by applying `applyWriteProtection` to the profile `init` wrote, after the link is planted, rather than re-running `init` (which would rewrite `<scriptsDir>/python/` and replace the link). The case asserts the target in `sandbox.filesystem.denyWrite` and its file-form `Edit(/…)` rule in `permissions.deny`, plus a `kind: 'file'` `protectedPaths` entry. Reversible: the test alone changes.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:**
  - Task 3: the maintainer locks the workspace outside the sandbox and commits the root `uv.lock` on the branch.
  - Task 11: the maintainer creates the two `scripts/python/` links, if the run's profile refuses `ln`.
  - Task 12: the maintainer applies the `.github/workflows/supply-chain.yml` change and pushes it in a supervised session.
  - After the merge: the maintainer re-provisions this checkout, `bash scripts/flow-host-provision.sh` and `bash scripts/python-service.sh provision`, outside the sandbox.
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule — .claude/context/conventions.md: the rules that each Python layer has 'its own pyproject.toml and uv.lock' (## The stack), that 'devscene-flow-host's lock follows GraphScene's' (## The layers), that 'each package is its own distribution with its own lock' (## Shared code), that test_graphscene_dependency.py reads 'devscene-flow-host/uv.lock' (## The testing bar), and the 'A change to graphscene's runtime dependencies' row ('A re-lock of devscene-flow-host') are falsified: graphscene and devscene-flow-host are now members of the uv workspace the repository-root pyproject.toml declares, locked in the root uv.lock that is also the shipped lock; docs-retrieval-service is excluded and keeps its own. A restatement says so, and names the re-lock as `bash scripts/python-service.sh --package devscene-flow-host lock` (which rewrites the root uv.lock) for a change to either member's dependencies. .claude/review-sweep.md's 'a hand edit to devscene-flow-host/uv.lock' carries the same stale path. Route: a supervised /devscene:analyze re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md: '`graphscene` stays an editable path source on `../graphscene`', '`devscene-flow-host/uv.lock` moves only through a re-lock' and the 'A runtime dependency' row are falsified: graphscene is a `{ workspace = true }` source, this package keeps no lock of its own, and the root uv.lock moves only through the same re-lock command. Route: a supervised /devscene:analyze re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/graphscene.md: 'It owns its own toolchain configuration: graphscene/pyproject.toml … and graphscene/uv.lock' and 'graphscene/uv.lock pins them' are falsified: graphscene keeps no lock; its runtime and dev dependencies are pinned in the repository-root uv.lock it shares with devscene-flow-host. Route: a supervised /devscene:analyze re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/conventions.md: `## The stack…` (each Python layer has its own `uv.lock`), `## The layers` (devscene-flow-host's lock follows GraphScene's), `## Shared code, and where it lives` (each package has its own lock), `## The testing bar` (`_LOCK` reads `devscene-flow-host/uv.lock`) and `## What accompanies a new unit of each kind` (a `graphscene` dependency change re-locks `devscene-flow-host`) are all falsified. The restatement: `graphscene` and `devscene-flow-host` are members of one uv workspace rooted at the repository root, with one root `uv.lock`; `docs-retrieval-service` is excluded and keeps its own lock; a dependency change re-locks the workspace. The same edit covers `.claude/review-sweep.md`'s `devscene-flow-host/uv.lock` sentence. Route: a supervised `/devscene:analyze` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md: `## What it may depend on` (`graphscene` is an editable path source on `../graphscene`; `devscene-flow-host/uv.lock` moves only through a re-lock) and `## What accompanies a new unit here`, the runtime-dependency row (`--package devscene-flow-host lock`), are falsified. The restatement: `graphscene` is a `{ workspace = true }` source, and the root workspace `uv.lock` moves only through a workspace re-lock. Route: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/graphscene.md: `## What this layer owns…` and `## The stack…` name `graphscene/uv.lock`, which the branch deletes. The restatement: the repository-root workspace `uv.lock` pins graphscene's dependencies and dev group. Route: a supervised `/devscene:analyze graphscene` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/conventions.md: '## The stack…' (each Python package has its own pyproject.toml and uv.lock), '## The layers' (devscene-flow-host's lock follows GraphScene's), '## Shared code, and where it lives' (each package has its own lock), '## The testing bar' (_LOCK reads devscene-flow-host/uv.lock) and '## What accompanies a new unit of each kind' (a graphscene dependency change re-locks devscene-flow-host) are all falsified: graphscene and devscene-flow-host are now members of one uv workspace with one root uv.lock, and docs-retrieval-service is excluded with its own lock. The same supervised edit restates .claude/review-sweep.md's 'hand edit to devscene-flow-host/uv.lock' to the root uv.lock. Route: supervised /devscene:analyze .claude/context/conventions.md, or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md: '## What it may depend on' (graphscene is an editable path source on ../graphscene; devscene-flow-host/uv.lock moves only through a re-lock) and the 'A runtime dependency' row of '## What accompanies a new unit here' are falsified. The restatement: graphscene is sourced as { workspace = true }, and a re-lock rewrites the repository-root uv.lock. Route: supervised /devscene:analyze .claude/context/devscene-flow-host.md, or a hand edit.
  - plan writer: stale-rule — .claude/context/graphscene.md: '## What this layer owns…' and '## The stack…' (graphscene/uv.lock pins its dependencies) are falsified. The restatement: graphscene keeps no lock of its own, and the workspace's root uv.lock pins it. Route: supervised /devscene:analyze .claude/context/graphscene.md, or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/conventions.md — the branch makes graphscene and devscene-flow-host members of one uv workspace locked by the repository-root uv.lock, which falsifies '## The stack, in the words the rules below use' (each Python layer 'with its own pyproject.toml and uv.lock'), '## The layers' ('devscene-flow-host's lock follows GraphScene's', re-locking devscene-flow-host alone), '## Shared code, and where it lives' ('each package is its own distribution with its own lock'), '## The testing bar' (_LOCK reads 'devscene-flow-host/uv.lock'; it now reads the root uv.lock) and the '## What accompanies a new unit of each kind' row 'A change to graphscene's runtime dependencies' (now a re-lock of the workspace root lock). The same edit should cover .claude/review-sweep.md's no-row list entries 'a hand edit to devscene-flow-host/uv.lock rather than a re-lock' and 'without the devscene-flow-host re-lock'. Follow-up: /devscene:analyze .claude/context/conventions.md, or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/devscene-flow-host.md — '## What it may depend on' says 'graphscene stays an editable path source on ../graphscene' and cites 'test_the_manifest_sources_graphscene_from_the_editable_sibling'; it is now { workspace = true }, checked by test_the_manifest_sources_graphscene_from_the_workspace. It also says 'devscene-flow-host/uv.lock moves only through a re-lock', but that file no longer exists and the root uv.lock is the one lock. The '## What accompanies a new unit here' row 'A runtime dependency' should name the workspace lock. Follow-up: /devscene:analyze .claude/context/devscene-flow-host.md, or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/graphscene.md — '## What this layer owns, and what it is not' says it owns 'graphscene/uv.lock', and '## The stack, in the words the rules below use' says 'graphscene/uv.lock pins them'. The branch deletes graphscene/uv.lock; its dev tools are now pinned by the workspace's root uv.lock. Follow-up: /devscene:analyze .claude/context/graphscene.md, or a hand edit.
  - skeptic-reviewer: stale-rule — .claude/context/conventions.md: the rules that each Python package keeps its own `pyproject.toml` and `uv.lock` (`## The stack…`, `## Shared code, and where it lives`), that `devscene-flow-host`'s lock follows GraphScene's (`## The layers`), and that `_LOCK` reads `devscene-flow-host/uv.lock` (`## The testing bar`) are falsified: graphscene and devscene-flow-host are now members of the repository-root uv workspace with the one root `uv.lock`. `.claude/review-sweep.md`'s `devscene-flow-host/uv.lock` row goes in the same edit. Follow-up: a supervised hand edit, or `/devscene:analyze general`.
  - skeptic-reviewer: stale-rule — .claude/context/devscene-flow-host.md: `## What it may depend on` says `graphscene` stays an editable path source on `../graphscene` and `devscene-flow-host/uv.lock` moves only through a re-lock. The source is now `{ workspace = true }` and the lock is the repository root's `uv.lock`. Follow-up: a supervised hand edit, or `/devscene:analyze devscene-flow-host`.
  - skeptic-reviewer: stale-rule — .claude/context/graphscene.md: `## What this layer owns…` and `## The stack…` name `graphscene/uv.lock` as the layer's own lock pinning its dev tools. That file is deleted, and the root `uv.lock` pins them. Follow-up: a supervised hand edit, or `/devscene:analyze graphscene`.
