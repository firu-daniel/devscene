#!/usr/bin/env bash
# restore-run-copy.sh — put a run copy back to its branch tip outside
# `<stateDir>/`, for the planning driver's resume: every tracked path there that
# differs from the tip is restored to it, in the index and the working tree,
# and every untracked, non-ignored file there is removed.
#
# Usage: restore-run-copy.sh [--job] <run-copy-dir>
#   --job  ask for a job's own checkout, where the main checkout and the run
#          copy are one directory, to be restored too. It changes nothing for a
#          clone or a linked worktree.
#
# OUTCOMES. Stdout carries exactly one result line, and only on exit 0:
#   0  `restored: none` — nothing outside `<stateDir>/` differed;
#      `restored: <t> tracked, <u> untracked` — <t> tracked paths restored,
#      <u> untracked files removed;
#      `restored: not a run copy` — the target is a linked worktree of the main
#      checkout this file sits in, or, without `--job`, that main checkout
#      itself; nothing is touched.
#   1  one stderr line `restore-run-copy.sh: refusing to restore: <cause>` —
#      a usage error, a main checkout this file cannot be placed in, an
#      unreadable configuration or `stateDir`, a target that is neither of the
#      above nor a clone the run registry records, `--job` on a main checkout
#      with no `running` registry record naming it, a target the library's
#      run-copy check or its sync-in refuses, a target with no branch tip, or a
#      path to restore whose attributes select a filter driver. Nothing is
#      written, except what the sync-in itself heals (`hr_copy_sync_in_var`).
#   3  one stderr line `restore-run-copy.sh: restore failed: <cause>` — a git
#      call, or a file removal, failed after every check passed; the copy may be
#      partly restored, and a second call resumes from what is left.
# An untracked embedded repository (a `<path>/` entry) is never removed: it is
# reported on stderr as `restore-run-copy.sh: left the embedded repository
# '<path>'` and is not counted.
#
# WHY `<stateDir>/` IS LEFT ALONE, tracked or not. Planning's drafts, round
# files and revision notes are what the flow host's `round_resume` re-derives
# the round from. Restoring a revised story index to its last committed round
# while the next round's revision note stays on disk would re-review an
# unrevised plan. Nothing under `<stateDir>/` is read or written here; every
# listing excludes it by a literal pathspec.
#
# THE TARGET IS NOT TRUSTED. The caller runs unsandboxed, and a sandboxed
# session can rewrite the run copy, its `.git/config` included. So the main
# checkout is placed from this file's own location (`hr_wrapper_main_of`),
# never from the argument; `stateDir` is that checkout's; the target is judged
# by `hr_wrapper_target_check_var`, and a clone then by `hr_run_copy_check_var`,
# which syncs its branch in before anything is written. The main checkout is
# accepted only on the run registry's record: the record of the branch it has
# out is `running` and its `worktree` is that checkout. Neither `--job` nor an
# environment variable permits it. In a job the watcher writes that record
# before every launch; on a person's machine it refuses to launch a run whose
# copy is not a clone, so no running record names the main checkout there.
# Every git call goes through the library's run-copy runners
# (`hr_run_copy_git`, or `hr_copy_git_at` on a temporary index), as
# `hr_run_reset_var` does: objects, refs and configuration come from the main
# checkout's `.git`, no hook runs and no fsmonitor starts. The tip is read
# through a fresh index, never the copy's own, whose skip-worktree and
# assume-unchanged bits a session can set; the restore ignores those bits, and a
# second comparison after it is the proof.
#
# NO FILTER DRIVER RUNS ON A WRITE. A tracked path to restore whose attributes
# select a `filter` — read as data, from the working tree, the copy's index and
# the tip — is refused before anything is written, as `commit-on-branch.sh`
# refuses one. The comparison that finds the paths may run a configured clean
# filter, as `hr_run_worktree_diff_var` does: its driver can only come from the
# main checkout's write-protected configuration. An untracked file is removed,
# never written, so no filter applies to it.
#
# REMOVAL IS ONE FILE AT A TIME. Each untracked file is `rm -f` on its own path,
# never a recursive removal, and only after every parent directory under the
# copy is checked to be a real directory, so a parent swapped for a symbolic
# link is not followed out of the copy. Emptied directories are left in place.
#
# WHY NO DENY-LIST ENTRY IS NEEDED. Only the main checkout's copy acts: aimed at
# a run copy, or with `--job` at a job's own checkout. In a local run, a
# session's own copy of this file places the run copy as the main checkout, so
# any target it can name is that checkout or a worktree of it, and meets the
# not-a-run-copy line or, with `--job`, the registry refusal. From a run copy
# the script-allowlist guard does not vouch for the main checkout's copy, and
# `agentInvocable: false` gives it no permission-profile entry. In a job the
# session's own checkout is the main one and its record is running, so a session
# there can restore it with `--job`. That call is not an excluded command, so it
# stays in the session's sandbox and reaches only the checkout the session
# already works in.
#
# REPRO — each outcome, by hand, on a throwaway main checkout and clone:
#
#   r=$(mktemp -d); m="$r/main"; mkdir -p "$m/scripts" "$m/devscene"
#   git -C "$m" init -q -b trunk
#   printf '%s' '{"version":1,"defaultBranch":"trunk","protectedBranches":["trunk"],"stateDir":"devscene/","layers":[],"commands":{}}' > "$m/devscene.config.json"
#   cp -R <this script> <its lib/> "$m/scripts/"
#   printf 'a\n' > "$m/notes.txt"; printf 'b\n' > "$m/other.txt"; printf 'p\n' > "$m/devscene/plan.md"
#   git -C "$m" add -A && git -C "$m" commit -qm seed
#   mkdir -p "$m/devscene/autonomous_logs"
#   bash -c '. "$1"; hr_clone_create_var "$2" feat_c trunk' _ "$m/scripts/lib/harness-run-lib.sh" "$m"
#   c="$r/main-feat_c"; R="bash $m/scripts/restore-run-copy.sh"
#
#   clean clone       $R "$c"                          -> `restored: none`
#   a dirty clone     printf 'x\n' > "$c/notes.txt"; rm "$c/other.txt"
#                     printf 's\n' > "$c/stray.txt"; printf 'q\n' > "$c/devscene/plan.md"
#                     $R "$c"     -> `restored: 2 tracked, 1 untracked`, and
#                     "$c/devscene/plan.md" still holds `q`
#   the main checkout $R "$m"                          -> `restored: not a run copy`
#   a worktree        git -C "$m" worktree add -q -b feat_w "$r/wt"
#                     $R "$r/wt"                       -> `restored: not a run copy`
#   the clone's copy  bash "$c/scripts/restore-run-copy.sh" "$c"
#                                                      -> `restored: not a run copy`
#   an embedded repo  git init -q "$c/sub"; $R "$c"    -> `restored: none`, and a
#                     "left the embedded repository 'sub/'" line
#   a filtered path   printf 'notes.txt filter=marker\n' > "$c/.gitattributes"
#                     git -C "$m" config filter.marker.clean cat
#                     git -C "$m" config filter.marker.smudge "touch $r.smudge; cat"
#                     printf 'y\n' > "$c/notes.txt"; $R "$c"
#                     -> exit 1, "refusing to restore: 'notes.txt' selects a
#                     filter driver", no "$r.smudge", notes.txt still `y`
#   not a checkout    $R "$r"                          -> exit 1, a refusal
#   --job, no record  printf 'x\n' > "$m/notes.txt"; $R --job "$m"
#                     -> exit 1, a refusal, and notes.txt still holds `x`
#   --job, running    g="$m/devscene/autonomous_logs/registry.json"
#                     jq --arg w "$m" '.runs.trunk = {status: "running", worktree: $w}' "$g" > "$r/g"
#                     cp "$r/g" "$g"; $R --job "$m"
#                     -> `restored: 1 tracked, 0 untracked`, and notes.txt holds `a`

set -uo pipefail

refuse() {
  printf 'restore-run-copy.sh: refusing to restore: %s\n' "$1" >&2
  exit 1
}

hr_lib="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/lib/harness-run-lib.sh"
[ -r "$hr_lib" ] || refuse "cannot read '$hr_lib'"
# shellcheck source=lib/harness-run-lib.sh
. "$hr_lib"
hr_git_env_drop

usage="usage: restore-run-copy.sh [--job] <run-copy-dir>"
job=0
if [ "${1-}" = --job ]; then
  job=1
  shift
fi
[ "$#" -eq 1 ] || refuse "$usage"
case "$1" in
  '' | -*) refuse "$usage" ;;
esac
target_arg="$1"

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
main="$(hr_wrapper_main_of "$script_dir")" \
  || refuse "cannot place this script in a main checkout (its .git is a symbolic link, or a directory holding a commondir)"
hr_config_load "$main" || refuse "cannot resolve '$main/devscene.config.json'"
state_dir="$(hr_state_dir "$main")" || state_dir=""
case "$state_dir" in
  '' | . | /* | ./* | ../* | */. | */.. | */./* | */../*)
    refuse "cannot read a usable stateDir from '$main/devscene.config.json'"
    ;;
esac

top="$(hr_checkout_top_nogit "$target_arg")" || refuse "'$target_arg' is not inside a checkout"
hr_wrapper_target_check_var "$main" "$top" || refuse "$HR_TARGET_REFUSAL"
kind="$HR_TARGET_KIND"

# job_checkout_check — refuse unless the run registry records a running run of
# the branch the main checkout has out, in the main checkout itself; sets
# `job_branch`. Not `hr_registry_foreign_copy_var`: that answers 0 for an absent
# registry and for one with no live run, which is a person's idle checkout.
job_branch=""
job_checkout_check() {
  local registry status worktree worktree_c main_c
  hr_wrapper_branch_var "$main" "$HR_TARGET_GITDIR" || refuse "cannot read the branch '$main' has out"
  job_branch="$HR_WRAPPER_BRANCH"
  case "$job_branch" in
    -*) refuse "the branch '$job_branch' starts with '-'" ;;
  esac
  registry="$(hr_state_path "$main" autonomous_logs/registry.json)" \
    || refuse "cannot locate the run registry of '$main'"
  status="$(hr_registry_peek "$registry" "$job_branch" status)" \
    || refuse "the run registry holds no readable record of '$job_branch'"
  worktree="$(hr_registry_peek "$registry" "$job_branch" worktree)" \
    || refuse "the run registry holds no readable record of '$job_branch'"
  [ "$status" = running ] || refuse "the run registry does not record '$job_branch' as running"
  main_c="$(hr_canonical_path_nogit "$main")" || refuse "'$main' has no canonical path"
  worktree_c="$(hr_canonical_path_nogit "$worktree")" || worktree_c=""
  [ -n "$worktree_c" ] && [ "$worktree_c" = "$main_c" ] \
    || refuse "the run registry does not record '$job_branch' as running in '$main'"
}

case "$kind:$job" in
  clone:*) ;;
  main:1) job_checkout_check ;;
  *)
    printf 'restored: not a run copy\n'
    exit 0
    ;;
esac

hr_run_copy_check_var "$main" "$top" || refuse "$HR_RUN_REFUSAL"
[ "$HR_RUN_COPY_KIND" = "$kind" ] || refuse "'$top' is no longer a $kind checkout of $main"
if [ "$kind" = main ] && [ "$HR_RUN_COPY_BRANCH" != "$job_branch" ]; then
  refuse "'$top' no longer has '$job_branch' out"
fi
[ -n "$HR_RUN_COPY_TIP" ] || refuse "'$top' has no branch tip to restore to"
tip="$HR_RUN_COPY_TIP"
copy="$HR_RUN_COPY_TOP"

fail3() {
  printf 'restore-run-copy.sh: restore failed: %s\n' "$1" >&2
  exit 3
}

# Temporary files only, each removed with `rm -f`: the fresh tip index lives in
# its own directory because `hr_copy_git_at` takes the index as `<dir>/index`.
work="$(mktemp -d "${TMPDIR:-/tmp}/restore-run-copy.XXXXXX")" || fail3 "cannot create a temporary directory"
cleanup() {
  rm -f "$work/index" "$work/index.lock" "$work/tracked" "$work/listed" "$work/attrs" "$work/untracked"
  rmdir "$work" 2>/dev/null || :
}
trap cleanup EXIT

outside=(-- . ":(top,exclude,literal)$state_dir")
tip_git() {
  hr_copy_git_at "$HR_RUN_MAIN" "$work" "$copy" "$@"
}
tip_git read-tree "$tip" >/dev/null 2>&1 || fail3 "cannot read the tip $tip into a temporary index"

# tracked_differences — NUL-separated into "$work/tracked", sorted and unique:
# the working tree against the tip, and the copy's index against the tip.
tracked_differences() {
  : >"$work/listed"
  tip_git diff --name-only -z --no-renames --no-ext-diff --no-textconv --ignore-submodules \
    "${outside[@]}" >>"$work/listed" 2>/dev/null || return 1
  hr_run_copy_git diff-index --cached --name-only -z --no-renames --ignore-submodules "$tip" \
    "${outside[@]}" >>"$work/listed" 2>/dev/null || return 1
  LC_ALL=C sort -z -u "$work/listed" >"$work/tracked" || return 1
}
tracked_differences || fail3 "cannot compare '$copy' with the tip $tip"

tracked=0
while IFS= read -r -d '' _; do tracked=$((tracked + 1)); done <"$work/tracked"

if [ "$tracked" -gt 0 ]; then
  for source in worktree tip; do
    if [ "$source" = worktree ]; then
      hr_run_copy_git check-attr -z --stdin filter <"$work/tracked" >"$work/attrs" 2>/dev/null \
        || fail3 "cannot read the attributes of the paths to restore"
    else
      tip_git check-attr --cached -z --stdin filter <"$work/tracked" >"$work/attrs" 2>/dev/null \
        || fail3 "cannot read the tip's attributes of the paths to restore"
    fi
    while IFS= read -r -d '' a_path && IFS= read -r -d '' _ && IFS= read -r -d '' a_value; do
      case "$a_value" in
        unspecified | unset) ;;
        *) refuse "'$a_path' selects a filter driver, which this script never runs" ;;
      esac
    done <"$work/attrs"
  done

  GIT_LITERAL_PATHSPECS=1 hr_run_copy_git restore --source="$tip" --staged --worktree \
    --ignore-skip-worktree-bits --pathspec-from-file="$work/tracked" --pathspec-file-nul >/dev/null \
    || fail3 "the tracked paths could not be restored to $tip (see output above)"
  tracked_differences || fail3 "cannot compare '$copy' with the tip $tip after the restore"
  if [ -s "$work/tracked" ]; then
    IFS= read -r -d '' left <"$work/tracked" || left=""
    fail3 "'$left' still differs from the tip $tip after the restore"
  fi
fi

# Listed after the restore, so a tracked `.gitignore` the session edited is
# back at the tip before it decides what is ignored.
tip_git ls-files -z --others --exclude-standard "${outside[@]}" >"$work/untracked" 2>/dev/null \
  || fail3 "cannot list the untracked files in '$copy'"

untracked=0
while IFS= read -r -d '' rel; do
  case "$rel" in
    */)
      printf "restore-run-copy.sh: left the embedded repository '%s'\n" "$rel" >&2
      continue
      ;;
    '' | /* | ./* | ../* | */./* | */../*)
      fail3 "the untracked listing named '$rel', which is not a path inside '$copy'"
      ;;
  esac
  dir="$copy"
  rest="$rel"
  while [ "${rest#*/}" != "$rest" ]; do
    dir="$dir/${rest%%/*}"
    rest="${rest#*/}"
    if [ -L "$dir" ] || [ ! -d "$dir" ]; then
      fail3 "a parent of '$rel' is not a real directory"
    fi
  done
  leaf="$copy/$rel"
  if [ -L "$leaf" ] || [ -f "$leaf" ]; then
    rm -f -- "$leaf" || fail3 "cannot remove '$rel'"
    untracked=$((untracked + 1))
  elif [ -e "$leaf" ]; then
    fail3 "'$rel' is neither a regular file nor a symbolic link"
  fi
done <"$work/untracked"

if [ "$tracked" -eq 0 ] && [ "$untracked" -eq 0 ]; then
  printf 'restored: none\n'
else
  printf 'restored: %s tracked, %s untracked\n' "$tracked" "$untracked"
fi
exit 0
