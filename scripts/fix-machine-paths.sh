#!/usr/bin/env bash
# fix-machine-paths.sh — rewrite every path `scripts/check-machine-paths.sh` reports, so that no
# committable file names the running user's `$HOME`. Hand-written for this repository.
#
# COVERED, AND LEFT OUT: exactly the files that check reads, by the same definitions, in
# `scripts/lib/machine-paths.mjs`. It finds that module beside itself, never in the checkout it
# fixes, because a copy of this script may be run against another checkout.
#
# THE REWRITE. A path inside the checkout becomes relative to the checkout root, the root itself
# becomes `.` (`./` where a slash followed it), and any other path under the home directory has that
# directory replaced by `~`.
#
# A file holding a NUL byte is binary: it is named and left unchanged. Any other file is replaced
# through a temporary file beside it, keeping its mode; one whose content does not change is not
# written.
#
# Usage: bash scripts/fix-machine-paths.sh   (no arguments)
# Output: `fixed: ./<path>` on stdout for each file rewritten; each file still holding a hit on stderr.
# Exit: 0 no hit is left · 1 a hit is left · 2 could not run, or could not read or write a covered
#   file, with the cause on stderr.
set -uo pipefail

module="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib/machine-paths.mjs"
if [ ! -r "$module" ]; then
  echo "fix-machine-paths: cannot read ${module}" >&2
  exit 2
fi
if ! command -v node >/dev/null 2>&1; then
  echo "fix-machine-paths: node is not on PATH" >&2
  exit 2
fi
# `exec`, so a signal sent to this script reaches the process that is writing.
exec node "$module" fix "$@"
