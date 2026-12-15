### Task 12 — Workflow park point: audit the workspace's root lock in supply-chain.yml

**Goal:** The nightly `uv-audit` job in `.github/workflows/supply-chain.yml` audits `graphscene/uv.lock` and `devscene-flow-host/uv.lock`, and both are gone from the branch. Audit the workspace's one lock, the repository-root `uv.lock`, instead, beside `docs-retrieval-service/uv.lock`, and correct the file's header comment. A run never writes a file under the repository root's `.github/workflows/`, so the maintainer applies this change by hand in a supervised session and pushes it.

**Depends on:**

- **Task 3** committed the repository-root `uv.lock` covering `graphscene` and `devscene-flow-host`.
- **Task 4** deleted `graphscene/uv.lock`.
- **Task 10** deleted `devscene-flow-host/uv.lock`.

**Where this layer stops.** This unit writes no file. It checks the branch tip for the change below, under `${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **A workflow park point, in every mode.** The description of the job in `docs/development.md` → `## 8. The nightly supply-chain audit` is Task 13's, which follows this one.

### Workflow change (applied by hand)

`.github/workflows/supply-chain.yml` — edited:

```diff
--- a/.github/workflows/supply-chain.yml
+++ b/.github/workflows/supply-chain.yml
@@ -1,7 +1,7 @@
 # Re-audit the supply chain every night, after changes have merged, and fail loudly on a finding.
 # Four jobs: npm-audit (every moderate-or-higher advisory in the full npm tree), uv-audit (known
-# vulnerabilities in docs-retrieval-service/uv.lock, graphscene/uv.lock and
-# devscene-flow-host/uv.lock), zizmor-online (the
+# vulnerabilities in docs-retrieval-service/uv.lock and the root uv.lock, the one lock of the
+# graphscene and devscene-flow-host workspace), zizmor-online (the
 # rendered adopter workflows and this repository's own .github, with zizmor's online audits) and
 # model-revisions (the retrieval model pins: drift is a notice, an unreadable or unresolvable pin
 # fails).
@@ -75,7 +75,5 @@
           enable-cache: false
       - working-directory: docs-retrieval-service
         run: uv audit --preview-features audit-command --frozen
-      - working-directory: graphscene
-        run: uv audit --preview-features audit-command --frozen
-      - working-directory: devscene-flow-host
-        run: uv audit --preview-features audit-command --frozen
+      - run: uv audit --preview-features audit-command --frozen
 
   zizmor-online:
```

The new step has no `working-directory`, so it runs at the repository root, where the root `pyproject.toml` declares the workspace and `uv.lock` sits.

### Targets

none — this task changes no file

**Work:**

- [ ] Apply `${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **A workflow park point, in every mode.** to the section above.

**Verification:**

- `git show HEAD:.github/workflows/supply-chain.yml` carries the stated change: the two header lines, and exactly one `uv audit` step with no `working-directory` beside the `docs-retrieval-service` one, with no `graphscene` or `devscene-flow-host` step left.
