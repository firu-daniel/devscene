### 4. Gate 5 does not say that `doctor` now needs a built driver environment

**File:** `docs/development.md` (`## 5. Verifying a change`, **Gate 5 — `doctor`'s exit contract.**) — "It **exits 0** against a freshly wired repository **that has a remote**, warnings and all"

Gate 5 names the remote as the one precondition for exit 0. This branch adds a second: an unbuilt environment at `<scriptsDir>/python/.venv` used to be a warning by default and is now a failure in every repository (`cli/src/doctor/checks.ts` → `FLOW_HOST_CHECK`). `init` builds the environment by default, but a failed build is only a warning there and `--no-provision-python` skips it. A maintainer who runs the gate offline, inside a sandbox or with that flag gets exit 1 from a correct tree, and the gate's text does not explain it.

The gate's commands still pass when the build succeeds, so this is a Should Fix. Confirmed by reading `FLOW_HOST_CHECK` and `docs/cli.md` §2; the gate was not run by hand.

**Fix:** insert this directly after the sentence ending "A bare repository beside it satisfies the check and needs no network.":

> The driver's Python environment is a second precondition: gate 4's `init` builds it with `uv`, which reaches the network, and reports a failed build only as a warning. Where that build failed or was skipped with `--no-provision-python`, `doctor` fails `flow-host` and exits 1, naming the command that builds it.
