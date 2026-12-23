### 4. The README says provisioning refuses a stale lock, but this repository's `provision` does not check it

**File:** `devscene-flow-host/README.md` → `## The lock follows GraphScene` — "Provisioning refuses a lock that no longer matches."

The branch rewrote this paragraph to cover the `dev` dependency group and made the claim its opening sentence. Two commands provision, and they differ:

- `flow-host-provision.sh`, which an adopter runs, calls `uv lock --check` first and refuses a stale lock (`docs/cli.md`, the paragraph opening "A lock that no longer matches its members' `pyproject.toml` is refused before the sync").
- `bash scripts/python-service.sh provision`, the command this README gives under `## Running the toolchain`, runs only `uv sync --frozen`, which installs from the lock as it stands.

A maintainer who adds a `dev` tool and forgets the re-lock is told that provisioning will catch it. It will not: `provision` succeeds without the tool. `docs/development.md` → **Gate 13** already says the correct thing: "For a `dev` tool, no provisioning installs it until the lock carries it."

This was confirmed by reading `scripts/python-service.sh` (the `provision` branch) and `cli/templates/scripts/lib/harness-run-lib.sh` (`uv lock --check --offline`). That `--frozen` skips the freshness check is `uv`'s documented behaviour, and was not run here.

**Fix:** replace the paragraph

```markdown
Provisioning refuses a lock that no longer matches. `tests/test_graphscene_dependency.py` fails until a runtime dependency change is re-locked; it does not check the `dev` group, so no test catches a missed re-lock there.
```

with

```markdown
`tests/test_graphscene_dependency.py` fails until a runtime dependency change is re-locked. It does not check the `dev` group, and `bash scripts/python-service.sh provision` installs from the lock without checking it, so a missed re-lock of a `dev` tool shows only as the tool missing from the environment. In an adopting repository, `flow-host-provision.sh` refuses a lock that no longer matches.
```
