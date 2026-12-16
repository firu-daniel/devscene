### 1. `flow-host-provision.sh`'s REPRO fixture plants two packages, so its documented `provisioned` run now exits 1

**File:** `cli/templates/scripts/flow-host-provision.sh` (header `REPRO` block) — `mkdir -p "$d/scripts/lib" "$py/graphscene" "$py/devscene-flow-host" "$w/bin"`, and its byte-identical self-adopted copy `scripts/flow-host-provision.sh`
**Class:** Wrong action from operative text
**Failure:** If a person reproduces the `provisioned` exit by hand from `flow-host-provision.sh`'s `REPRO` block, then the script exits `1` with `flow-host: provision: failed — no flow host package devscene-run-report at $py/devscene-run-report; run npx devscene init --upgrade` instead of the documented exit `0`, `flow-host: provisioned $py/.venv` and the two `uv.args` lines.

This branch added `devscene-run-report` to `HR_FLOW_HOST_PACKAGES` in `cli/templates/scripts/lib/harness-run-lib.sh` (`HR_FLOW_HOST_PACKAGES='graphscene devscene-flow-host devscene-run-report'`). `hr_flow_host_provision` checks `<ws>/<pkg>/pyproject.toml` for every member of that list (`for pkg in $HR_FLOW_HOST_PACKAGES; do`), and it runs that check before it calls `uv` at all. The `REPRO` block in `flow-host-provision.sh`'s header was not updated. Its fixture copies this script and `lib/` into a throwaway checkout and still plants only two members:

```
#   mkdir -p "$d/scripts/lib" "$py/graphscene" "$py/devscene-flow-host" "$w/bin"
...
#   : > "$py/graphscene/pyproject.toml"; : > "$py/devscene-flow-host/pyproject.toml"
```

So with the library this branch ships, the `REPRO` steps that need a complete workspace fail at the member check:

- **`provisioned`** promises exit `0`, `flow-host: provisioned $py/.venv`, and two lines in `"$w/uv.args"`. It now exits `1` with the missing-member line, and `uv` is never called.
- **`stale lock`** promises the `the lock $py/uv.lock does not match …` line, and **`sync failed`** promises `flow-host: provision: failed (exit 3)`. Both are reached only after the member check, so both now print the missing-member line too.

`plugin`'s and `cli`'s shell rules make a `REPRO` block the documented way to reproduce each exit by hand. Gate 4 does not run it: `cli/test/flow-host-provision.test.mjs` plants its members from `FLOW_HOST_PACKAGES`, which is why every suite stayed green. None of the committed reviews names this file.

**Proof (executed).** A probe under `harness-runs/scratch/` replayed the `REPRO` fixture exactly as written. It used a throwaway `git init -b trunk` checkout under the temp directory, the branch's `cli/templates/scripts/flow-host-provision.sh` and `lib/harness-run-lib.sh` copied in, the two planted members and the argv-logging `uv` stub on `PATH`. Then it ran the `provisioned` step:

```
bash scripts/scratch-run.sh harness-runs/scratch/skeptic_provision_repro.py <repo_root>
exit 1
stdout
stderr flow-host: provision: failed — no flow host package devscene-run-report at …/demo/scripts/python/devscene-run-report; run npx devscene init --upgrade
uv.args exists False
```

**Fix:** in **both** `cli/templates/scripts/flow-host-provision.sh` and `scripts/flow-host-provision.sh`, edit only the two fixture lines of the header's `REPRO` block. Keep the two files byte-identical, and change no code and no other line.

1. Replace

   ```
   #   mkdir -p "$d/scripts/lib" "$py/graphscene" "$py/devscene-flow-host" "$w/bin"
   ```

   with

   ```
   #   mkdir -p "$d/scripts/lib" "$py/graphscene" "$py/devscene-flow-host" "$py/devscene-run-report" "$w/bin"
   ```

2. Replace

   ```
   #   : > "$py/graphscene/pyproject.toml"; : > "$py/devscene-flow-host/pyproject.toml"
   ```

   with

   ```
   #   : > "$py/graphscene/pyproject.toml"; : > "$py/devscene-flow-host/pyproject.toml"
   #   : > "$py/devscene-run-report/pyproject.toml"
   ```

The `no member` step (`rm "$py/graphscene/pyproject.toml"`) and its expected line stay as they are: the first member checked is still `graphscene`.

This fix edits no test file, so it runs no test file of its own. Selected tree guards run as `unit_loop_core.md` → `## The test-run rule` point 7 states (`cli/templates/scripts/**` matches `devscene.config.json` → `treeGuards`). The full suite runs later, in the Run gates phase.
