#!/usr/bin/env bash
# check-machine-paths.sh — print every line of a committable file that names the running user's
# `$HOME`. Hand-written for this repository; run-gates.sh runs it as gate 6a.
#
# COVERED: every regular file git tracks, or would add, in the checkout holding the working
# directory, whole tree, from any directory inside it. `scripts/lib/machine-paths.mjs` owns what
# counts as a covered file and as a hit, and `scripts/fix-machine-paths.sh` rewrites by the same two
# definitions. It finds that module beside itself, never in the checkout it checks, because a copy
# of this script may be run against another checkout.
#
# LEFT OUT:
#   - ignored files: no commit can carry them. A tracked file matching an ignore rule is covered.
#   - `.claude/settings.autonomous.json` at the checkout root: the permission profile, whose rules
#     name this machine's absolute paths because they match nothing otherwise.
#   - symbolic links, and anything below a directory that is one: the bytes are another path's.
#
# Usage: bash scripts/check-machine-paths.sh   (no arguments)
# Output: each hit on stdout as `./<path>:<line>:<text>`, or `./<path>: binary file names the home
#   directory` for a file holding a NUL byte. It changes nothing.
# Exit: 0 no hit · 1 at least one hit · 2 could not run, or could not read a covered file, with the
#   cause on stderr. Gate 6a reads the output and not the status, so a 2 is never silent.
set -uo pipefail

module="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib/machine-paths.mjs"
if [ ! -r "$module" ]; then
  echo "check-machine-paths: cannot read ${module}" >&2
  exit 2
fi
if ! command -v node >/dev/null 2>&1; then
  echo "check-machine-paths: node is not on PATH" >&2
  exit 2
fi
exec node "$module" check "$@"
