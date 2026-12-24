#!/usr/bin/env bash
# gate-git-lib.sh — makes a Run gates round, and every `scripts/python-service.sh`
# command, call the real `git` where `git` is Apple's `/usr/bin/git` shim, which
# can start `xcodebuild` on every call.
# Hand-written for this repository; not an `init` output.
#
# WHO SOURCES IT: `scripts/run-gates.sh`, `scripts/python-service.sh`,
# `cli/test/gate-git-lib.test.mjs` and `cli/test/python-service.test.mjs`,
# nothing else.
#
# SOURCED, NEVER EXECUTED. It sets no shell option. Bash 3.2. Every function is
# `gg_`, internal ones `gg__`; the two result variables are `GG_`.
#
# THE RULE THIS LIBRARY EXISTS TO ENFORCE: only `git` changes, and a failed
# lookup never stops the caller. The one directory put on `PATH` holds a single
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

# gg_git_is_shim — 0 when `git` is Apple's shim, else 1. Prints nothing and
# never calls `xcrun`.
gg_git_is_shim() {
  local found
  [ "$(uname -s 2>/dev/null)" = Darwin ] || return 1
  found="$(command -v git 2>/dev/null)" || return 1
  [ "$found" -ef /usr/bin/git ] || return 1
  return 0
}

# gg_link_real_git <link_dir> — when `git` is Apple's shim, put <link_dir>,
# holding one `git` symlink to the real binary, first on PATH and set GG_REAL_GIT
# to that binary; when it cannot be used, set GG_GIT_REASON to why and change
# nothing. The other variable is empty; both are when `git` is not the shim.
# Prints nothing: a caller's stdout may carry a protocol. <link_dir> must not
# exist yet; its owner removes it. Always 0.
gg_link_real_git() {
  local link_dir="${1-}" shim=/usr/bin/git real='' reason=''
  GG_REAL_GIT=''
  GG_GIT_REASON=''
  gg_git_is_shim || return 0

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
    GG_GIT_REASON="$reason"
    return 0
  fi
  export PATH="$link_dir:$PATH"
  hash -r
  GG_REAL_GIT="$real"
  return 0
}

# gg_use_real_git <link_dir> — gg_link_real_git for a Run gates round: says on
# stdout which `git` the round uses, or why it stays on the shim. Silent when
# `git` is not the shim. Always 0.
gg_use_real_git() {
  gg_link_real_git "${1-}"
  if [ -n "$GG_GIT_REASON" ]; then
    printf "run-gates: git: could not find the real git behind Apple's /usr/bin/git shim (%s); running with the shim, which can make the gates much slower\n" "$GG_GIT_REASON"
  elif [ -n "$GG_REAL_GIT" ]; then
    printf "run-gates: git: using %s instead of Apple's /usr/bin/git shim\n" "$GG_REAL_GIT"
  fi
  return 0
}
