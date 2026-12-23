#!/usr/bin/env bash
# gate-git-lib.sh — makes a Run gates round call the real `git` where `git` is
# Apple's `/usr/bin/git` shim, which can start `xcodebuild` on every call.
# Hand-written for this repository; not an `init` output.
#
# WHO SOURCES IT: `scripts/run-gates.sh` and `cli/test/gate-git-lib.test.mjs`,
# nothing else.
#
# SOURCED, NEVER EXECUTED. It sets no shell option. Bash 3.2. Every name is
# `gg_`, internal ones `gg__`.
#
# THE RULE THIS LIBRARY EXISTS TO ENFORCE: only `git` changes, and a failed
# lookup never stops a round. The one directory put on `PATH` holds a single
# `git` symlink, never the real binary's own directory, which also holds
# `python3`, `make`, `clang` and others. Every failure leaves `PATH` as it was.
#
# REPRO — from the repository root, on a Mac whose `git` is the shim, with `$t`
# a throwaway directory:
#   . scripts/lib/gate-git-lib.sh
#   gg_use_real_git "$t/git-bin"   # -> run-gates: git: using <path> instead of …
#   command -v git                 # -> $t/git-bin/git
# In a fresh shell, with the lookup made to fail:
#   DEVELOPER_DIR=/nonexistent gg_use_real_git "$t/git-bin"
#                                  # -> run-gates: git: could not find the real git …

# gg_use_real_git <link_dir> — when `git` is Apple's shim, put <link_dir>,
# holding one `git` symlink to the real binary, first on PATH and say so; when
# the real one cannot be used, say why and change nothing. Silent when `git` is
# not the shim. <link_dir> must not exist yet; its owner removes it. Always 0.
gg_use_real_git() {
  local link_dir="${1-}" shim=/usr/bin/git found real='' reason=''
  [ "$(uname -s 2>/dev/null)" = Darwin ] || return 0
  found="$(command -v git 2>/dev/null)" || return 0
  [ "$found" -ef "$shim" ] || return 0

  # A relative entry would stop resolving at the caller's next `cd`, and a colon
  # would split the entry in two.
  case "$link_dir" in
    *:*) reason='the link directory has a colon in its path' ;;
    /*) ;;
    *) reason='the link directory is not an absolute path' ;;
  esac
  if [ -z "$reason" ]; then
    if ! real="$(xcrun --find git 2>/dev/null)"; then
      reason='xcrun --find git failed'
    else
      case "$real" in
        /*)
          if [ ! -f "$real" ] || [ ! -x "$real" ]; then
            reason='xcrun named a path that is not an executable file'
          elif [ "$real" -ef "$shim" ]; then
            reason='xcrun named the shim itself'
          fi
          ;;
        *) reason='xcrun printed no absolute path' ;;
      esac
    fi
  fi
  if [ -z "$reason" ]; then
    if ! mkdir "$link_dir" 2>/dev/null; then
      reason='could not create the link directory'
    elif ! ln -s "$real" "$link_dir/git" 2>/dev/null; then
      reason='could not create the link'
      rmdir "$link_dir" 2>/dev/null
    elif ! "$link_dir/git" --version >/dev/null 2>&1; then
      reason='the git xcrun named does not run'
      rm -f "$link_dir/git"
      rmdir "$link_dir" 2>/dev/null
    fi
  fi

  if [ -n "$reason" ]; then
    printf "run-gates: git: could not find the real git behind Apple's /usr/bin/git shim (%s); running with the shim, which can make the gates much slower\n" "$reason"
    return 0
  fi
  export PATH="$link_dir:$PATH"
  hash -r
  printf "run-gates: git: using %s instead of Apple's /usr/bin/git shim\n" "$real"
  return 0
}
