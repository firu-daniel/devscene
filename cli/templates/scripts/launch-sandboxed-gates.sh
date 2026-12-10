#!/usr/bin/env bash
# launch-sandboxed-gates.sh — start a Run gates round of <label> for the run
# copy <target> under a sandbox of this script's own — `bwrap` on Linux and
# WSL2, Seatbelt through `sandbox-exec` on macOS — detached so it outlives the
# calling Bash call, and answer `pending` once it has started.
#
# Used by: the Phase G binding `<gate_launcher>`
# (`plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run
# the gates`), issued before the run form on every autonomous fork; and the run
# driver's Run gates row (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py`),
# which launches through it and never asks it to end a round (ENDING A
# ROUND).
#
# WHY IT EXISTS. On a bubblewrap host a process detached inside a sandboxed Bash
# call did not outlive the call (`docs/sandbox-verification.md` §5 F10; BG9,
# LB5, T3), so `run-test-suite.sh`'s run form never reaches a verdict there. The
# MAIN checkout's copy of this script is a `sandbox.excludedCommands` entry: it
# runs outside Claude Code's sandbox, so what it detaches survives. A gate run
# executes session-written code, which never runs unsandboxed, so this script
# runs no byte of the target itself: its one command of the target's is run
# inside the `bwrap` or Seatbelt sandbox it builds below
# (`docs/sandbox-verification.md` §5 F10, the user's ruling: route 1, the run
# copy's own `run-test-suite.sh` never excluded). On macOS the exclusion is
# also what lets `sandbox-exec` apply its profile at all: inside the session's
# own Seatbelt sandbox it cannot apply another.
#
# WHY IT MAY BE EXCLUDED: the git wrappers' two grounds. It is run from the main
# checkout, which the profile write-protects as it does the git wrappers, and it
# carries their checks: `hr_wrapper_main_of` places the main checkout from this
# file's own location, `hr_git_env_drop` drops the inherited git environment,
# `hr_run_target_check_var` runs `hr_wrapper_target_check_var` — accepting the
# main checkout, a clone the run registry records, or a worktree the main
# repository lists — and then refuses the linked worktree, because a run copy
# is a clone, and `hr_wrapper_branch_var` reads the branch from the main checkout.
# `hr_pinned_hooks_path` and `hr_worktree_config_check_var` are not called: they
# guard git commands run in or for the target, and this script runs none — its
# only git calls are the library's, in the main checkout.
#
# THE TARGET IS READ AS DATA ONLY. Outside the `bwrap` vector and
# `sandbox-exec`'s argument vector nothing here
# executes, sources or `eval`s a path under <target>. It reads the target's git
# records through the target check, its `devscene.config.json` through
# `hr_state_dir` (for `stateDir` alone), and its lane files through `-f`, `-e`
# and `hr_lane_mtime`. `scriptsDir` and both profiles are read from the main
# checkout and the machine lane, never from the target.
#
# NO ENVIRONMENT VARIABLE DECIDES TRUST IN THE TARGET. An assignment prefix on
# an excluded call could set one, as `autonomous-watcher.sh`'s header says of
# `DEVSCENE_MAIN_REPO`; nothing here reads that or any other `DEVSCENE_*` or
# `HARNESS_*` name.
# What the environment does reach, as residuals:
#   - `PATH` finds `bwrap`, `sandbox-exec`, `jq`, `git`, `setsid`, `dscl` and
#     `ps`, the trust `docs/sandbox-record.md` residual 5 states for the
#     wrappers; `BASH_ENV` arrives as it does for them.
#   - `HOME` reads a credential path's `~/`. The account's passwd home — from
#     `getent` where it answers, else from `dscl`, since macOS has no
#     `getent` — is masked as well, so redirecting `HOME` unmasks nothing that
#     path names.
# What keeps an assignment prefix from setting these is measured, not
# structural: a prefixed call does not match the `excludedCommands` entry and
# stays sandboxed (`docs/sandbox-verification.md` P1b, macOS, runs 2 and 3;
# P1b (Linux), `pass`, answered by F9's earlier refusal, the answer after F9's
# fix not traced). Both rows measure `push-branch.sh`; this script's own
# spelling is not measured, and no row takes it.
#
# The label pattern, the staleness bound, the lane layout and the heartbeat
# reader are the run library's (`HR_TEST_RUN_LABEL_PATTERN`,
# `HR_TEST_RUN_STALE_SECONDS`, `hr_test_run_lane_dir`, `hr_heartbeat_age`);
# `RUN_TEST_SUITE_STALE` is not honoured here.
#
# THE CHECKS, in this order, every one before anything is started:
#   1. the library beside this file, then `hr_git_env_drop`;
#   2. the argument count and form, and the label against HR_TEST_RUN_LABEL_PATTERN;
#   3. the main checkout, `hr_wrapper_main_of` this file's directory;
#   4. the base profile, `<main>/.claude/settings.autonomous.json` (the path
#      `autonomous-watcher.sh`'s SETTINGS_PROFILE defaults to): one JSON object
#      (`hr_json_single_object`, as in step 8), else a refusal; `.sandbox.enabled`
#      `false` is `in-session`, on every host, and nothing else is;
#   5. `hr_gate_sandbox_probe_var` picks the arm: `bwrap` (Linux, WSL2),
#      `seatbelt` (macOS), or `none`, a refusal;
#   6. `hr_run_target_check_var <main> <target>` — a target it classifies as a
#      linked worktree is a refusal — and, when the target is
#      the main checkout, `hr_registry_foreign_copy_var` over the main
#      checkout's run registry: a live record naming another working copy is a
#      refusal (local mode); the main checkout is the target only in job mode;
#   7. `hr_wrapper_branch_var`, refusing a failure or a branch starting `-`;
#   8. the session's own profile: the base when the target is the main checkout,
#      which check 6 has established is job mode, else the per-run copy whose absolute path the watcher
#      recorded in the branch's run-registry record (`run_profile`), which must
#      be a regular, non-link, readable file holding one JSON object;
#   9. the lane: `scriptsDir` from the main checkout, `stateDir` from the
#      target, and `log_dir` (`hr_test_run_lane_dir`, with the branch check 7
#      read), whose canonical form must lie under <target>/;
#  10. the live check: a `<label>.running` heartbeat no older than
#      HR_TEST_RUN_STALE_SECONDS is `pending`;
#  11. the arm's binary on `PATH` — `bwrap`, or `sandbox-exec` — an absolute
#      path to an executable file;
#  12. the arm's preflight: `bwrap --ro-bind / / --dev /dev --unshare-all
#      --proc /proc true`, the recipe's own check (§0, PD20); or
#      `sandbox-exec -p '(version 1)(allow default)' /usr/bin/true`, which
#      fails both where `sandbox-exec` cannot run and where it is applied
#      inside another Seatbelt sandbox (owed by `docs/sandbox-verification.md`
#      §11 SG6).
#
# THE BWRAP VECTOR (`lsg_bwrap_args_var`), against the ruling's requirements:
#   --new-session --unshare-all --die-with-parent
#       NO NETWORK: `--unshare-all` takes a new network namespace, and the
#       vector never carries `--share-net`.
#   --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --bind <target> <target>
#       WRITES ONLY TO THE TARGET: every root is read-only but <target>; `/tmp`
#       is a private tmpfs, gone with the sandbox.
#   --ro-bind <p> <p>, or --ro-bind /dev/null <p> for an absent <p>
#       NO WRITE TO A PATH THE SESSION ITSELF CANNOT WRITE: every exact
#       `.sandbox.filesystem.denyWrite` entry of the session's own profile under
#       <target>/. An absent one is pinned by a read-only placeholder, as
#       bubblewrap does for the session (§5 AP2); one whose parent is absent is
#       a refusal. The supervisor sweeps its placeholders after `bwrap` exits.
#       A `<target>/<scripts_dir>/.git` entry is pinned like every other absent
#       one, and the worker's scripts place their root past it from the nearest
#       confirmed `devscene.config.json` (`lib/harness-run-lib.sh` →
#       `hr_script_root`), never by git's discovery from the scripts
#       directory (F15).
#   --ro-bind <target>/.claude <target>/.claude, and --ro-bind <p> <p> or
#   --ro-bind /dev/null <p> for each root-level built-in <p>
#       NO WRITE TO CLAUDE CODE'S OWN PROTECTED PATHS: the session's sandbox
#       write-protects them at its root whatever the profile says
#       (`docs/sandbox-verification.md`, "Claude Code's built-in protected
#       paths"); `.claude` whole, after the entries above, and `.bash_profile`,
#       `.bashrc`, `.gitconfig`, `.gitmodules`, `.idea`, `.profile`,
#       `.ripgreprc`, `.vscode`, `.zprofile`, `.zshrc` by path.
#   --ro-bind <target>/.git <target>/.git, after the entries above
#       NO WRITE TO THE RUN COPY'S GIT RECORDS: it closes `.git/commondir`,
#       `.git/config.worktree` and `.git/objects/info/http-alternates`, which a
#       per-run profile leaves out of `denyWrite` on a bubblewrap host and no
#       placeholder may pin (§5 F9). It comes last so the placeholders above
#       are created before `.git` turns read-only.
#   --tmpfs <dir> / --ro-bind /dev/null <file>, --unsetenv <name>
#       NO READ OF A DENIED CREDENTIAL: each base-profile
#       `.sandbox.credentials.files` path that exists, and its canonical form,
#       is masked; each `.sandbox.credentials.envVars` name
#       (`hr_profile_env_var_names`, in the library), and
#       `RUN_TEST_SUITE_WORKER`, is unset.
#   --setenv TMPDIR /tmp --chdir <target>
#     -- bash <target>/<scripts_dir>/run-test-suite.sh --no-detach <label>
#       EVERY SESSION-WRITTEN BYTE ONLY INSIDE IT: the target's own
#       `run-test-suite.sh` and every gate it runs are the sandbox's one command.
#
# THE SEATBELT PROFILE (`lsg_seatbelt_profile_var`), one rule per line in this
# order, against the same requirements. Seatbelt matches resolved paths
# (`/var` is `/private/var`), so every path is canonical; one carrying `"`,
# `\` or a newline cannot be written into the profile and is a refusal.
#   (version 1) (allow default)
#       The base; every line below narrows it, and a later rule wins.
#   (deny network*), (allow network* (local ip "localhost:*")),
#   (allow network* (remote ip "localhost:*"))
#       NO NETWORK, BUT LOOPBACK — A RESIDUAL: Seatbelt has no private
#       loopback as a network namespace is, so loopback stays open, as the
#       macOS session sandbox already reaches it (§5 F8). A gate can reach a
#       loopback listener the host runs.
#   (deny file-write*), (allow file-write* (subpath "<target>")),
#   (allow file-write* (subpath "<tmpdir>")), and the device-node line
#   `(allow file-write* (literal "/dev/null") … (subpath "/dev/fd"))`
#       WRITES ONLY TO THE TARGET: <tmpdir> is the supervisor's private temp
#       directory, the worker's TMPDIR, removed on every exit. The device-node
#       line's members are DERIVED, UNMEASURED — the nodes a shell, `node` and
#       a test runner open for writing, read off their code — and owed by §11
#       SG1 and SG2.
#   (deny file-write* (subpath "<c>"))
#       NO WRITE TO A PATH THE SESSION ITSELF CANNOT WRITE: each exact
#       `.sandbox.filesystem.denyWrite` entry under <target>/, selected as the
#       bwrap vector selects it. A deny needs no existing path, so this arm
#       plants no placeholder.
#   the same, for each root-level built-in, then `.claude`, then `.git`
#       NO WRITE TO CLAUDE CODE'S OWN PROTECTED PATHS, NOR TO THE RUN COPY'S
#       GIT RECORDS: the paths and reasons the bwrap vector gives.
#   (deny file-read* (subpath "<p>"))
#       NO READ OF A DENIED CREDENTIAL: each base-profile
#       `.sandbox.credentials.files` path that exists, and its canonical form;
#       the envVars names, and `RUN_TEST_SUITE_WORKER`, are `env -u`'d.
#   (deny mach-lookup (global-name "com.apple.dnssd.service"))
#       NO NAME RESOLUTION, so no DNS query carries data out; owed by §11 SG3.
#   (deny mach-lookup … launchservicesd … lsd.mapdb … lsd.modifydb),
#   (deny appleevent-send), (deny mach-lookup … appleevents)
#       NO PROGRAM STARTED OR DRIVEN OUTSIDE THE SANDBOX through `open`
#       (Launch Services) or `osascript` (Apple Events) — routes bwrap's
#       namespaces close by themselves; owed by §11 SG5.
#   These four lines are DERIVED, UNMEASURED: their service names are those
#   the resolver, `open` and `osascript` code paths look up.
#   The command: `sandbox-exec -p <profile> env -u <name>…
#   -u RUN_TEST_SUITE_WORKER TMPDIR=<tmpdir> LSG_ROUND_MARKER=<marker> bash
#   <target>/<scripts_dir>/run-test-suite.sh --no-detach <label>`, run from
#   <target>. `<marker>` is `<supervisor PID>.<epoch second>.<$RANDOM>`, new
#   each round; it is never read from the environment, only written into the
#   worker's.
#
# START, SUPERVISE, WAIT. The launch form detaches the supervisor, this file
# re-invoked with `--supervise`, through a `( trap '' HUP; exec … )` subshell,
# `</dev/null` and `disown`, so the supervisor still enters with HUP ignored;
# not `nohup`, which exits 127 inside the macOS session sandbox
# (`docs/sandbox-verification.md` §5 F17). The supervisor leads its own
# process group on every host: through `setsid` where it resolves, else — on
# stock macOS, which has none — by job control (`set -m`), under which bash
# 3.2 gives the background job a group whose id is its PID. It then polls the
# lane each second for at most
# HR_TEST_RUN_STALE_SECONDS. The supervisor re-runs checks 1–9 and 11.
#   bwrap: it runs `bwrap` in its own foreground, sweeps its placeholders
#   through `hr_placeholder_sweep_paths_var`, and exits with `bwrap`'s
#   status, printing nothing on stdout. A `TERM` it receives runs once `bwrap`
#   has exited — bash defers a trap until its foreground child returns, and
#   `bwrap`, in the same group, takes the group's `TERM` itself, ending the
#   sandbox's PID namespace — and then sweeps the same placeholders and exits
#   143.
#   seatbelt: it creates its private temp directory, runs `sandbox-exec` in
#   its own foreground from <target>, removes the directory and exits with
#   `sandbox-exec`'s status, printing nothing on stdout. It plants no
#   placeholder. There is no PID namespace and no `--die-with-parent`, so the
#   supervisor ends the round's leftovers itself through `lsg_round_sweep`:
#   after `sandbox-exec` returns, and in its `TERM` trap, it ignores `TERM`,
#   sends it to its own group, then sends it to every process of this account
#   whose `ps -E` environment carries the round's `LSG_ROUND_MARKER`, which
#   reaches a process a gate moved out of the group (`setsid()`, a detached
#   spawn); the trap then removes the directory and exits 143. A process that
#   clears its environment (`env -i`) or ignores `TERM` is not ended, though
#   it stays under the profile (`docs/sandbox-record.md` residual 13; owed as
#   `docs/sandbox-verification.md` §11 `SG7`). A refusal removes it too. The
#   launch form builds the same profile against a throwaway directory it
#   removes, so a refusal the profile carries reaches the caller. Issued
#   directly,
# `--supervise` only runs that same sandboxed gate run in the caller's
# foreground, so it needs no guard of its own.
#
# ENDING A ROUND. This script has no form that ends a round. The run driver
# ends one on STOP, the kill switch or a PAUSE during its wait, itself
# (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py` →
# `_end_round`). It finds the process whose `args` are exactly
# `bash <this file's directory>/launch-sandboxed-gates.sh --supervise <target>
# <label>`, <target> canonical, and whose PID is its process group's: the
# group leader the launch form makes on every host (START, SUPERVISE, WAIT).
# It sends `TERM` to that
# group, which runs the supervisor's trap (START, SUPERVISE, WAIT). That
# `args` spelling is the driver's contract; keep the launch line's
# `--supervise "$target" "$label"` as it is. The form is not offered here
# because this file's `sandbox.excludedCommands` entry, `bash <path>:*`,
# admits any arguments from any session, and nothing here can tie a target
# to its caller. A session or driver failure leaves the detached round running, and G.0 on resume
# reuses its verdict or waits on it.
#
# Usage:
#   launch-sandboxed-gates.sh <target> <label>               start a sandboxed gate run of <label> in <target>
#   launch-sandboxed-gates.sh --supervise <target> <label>   the detached supervisor; runs `bwrap` or `sandbox-exec` in the foreground
#
# Exit map (the launch form prints one stdout line, or nothing on a refusal):
#   2  refusal — one stderr line `launch-sandboxed-gates.sh: <reason>`, nothing
#      on stdout: bad arguments, a label outside HR_TEST_RUN_LABEL_PATTERN, an unplaceable
#      main checkout, an unparsable base or per-run profile, a host with
#      neither bubblewrap nor Seatbelt, a refused target
#      (a linked worktree included), the main checkout as the target outside job mode, an unreadable run
#      registry, an unreadable branch, a lane outside <target>, an unreadable heartbeat,
#      `bwrap` or `sandbox-exec` not on `PATH`, either unable to start a
#      sandbox, a protected path whose parent is absent (bwrap), a path the
#      Seatbelt profile cannot express, a temp directory that cannot be
#      created, or a run that did not start
#   3  `pending` — a run of <label> is live, or this call's run claimed
#      `.running` or wrote `.verdict` at or after this call's start second;
#      collect it with `run-test-suite.sh --wait <label>`
#   4  `in-session` — the base profile's `.sandbox.enabled` is `false`, on any
#      host; issue the run form in the session
# The supervisor exits with its sandbox's status, 143 after a `TERM`, 2 on a
# refusal and 4 in-session, printing nothing on stdout.

set -uo pipefail

refuse() {
  echo "launch-sandboxed-gates.sh: $1" >&2
  exit 2
}

# 1.
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
hr_lib="$script_dir/lib/harness-run-lib.sh"
[ -r "$hr_lib" ] || refuse "cannot read '$hr_lib'"
# shellcheck source=lib/harness-run-lib.sh
. "$hr_lib"
hr_git_env_drop

# 2.
usage='usage: launch-sandboxed-gates.sh <target> <label> | launch-sandboxed-gates.sh --supervise <target> <label>'
mode=launch
case "$#" in
  2) target_arg="$1" label="$2" ;;
  3)
    case "$1" in
      --supervise) mode=supervise ;;
      *) refuse "$usage" ;;
    esac
    target_arg="$2" label="$3"
    ;;
  *) refuse "$usage" ;;
esac
[ -n "$target_arg" ] || refuse "$usage"
[[ "$label" =~ $HR_TEST_RUN_LABEL_PATTERN ]] || refuse "label '$label' does not match $HR_TEST_RUN_LABEL_PATTERN"

in_session() {
  [ "$mode" = supervise ] || echo in-session
  exit 4
}

# 3.
main="$(hr_wrapper_main_of "$script_dir")" ||
  refuse "cannot place this script in a main checkout (its .git is a symbolic link, or a directory holding a commondir)"

# Check 6's target check. The canonical form is the one every later path is
# built on.
lsg_target_check() {
  target="$( CDPATH= cd -P -- "$target_arg" 2>/dev/null && pwd -P )" ||
    refuse "the target '$target_arg' is not a directory"
  hr_run_target_check_var "$main" "$target" || refuse "$HR_TARGET_REFUSAL"
}

# 4.
base="$main/.claude/settings.autonomous.json"
[ -f "$base" ] && [ -r "$base" ] && hr_json_single_object "$base" ||
  refuse "cannot read '$base' as one JSON object (absent, unreadable, invalid JSON, or jq missing)"
enabled="$(jq -r 'if .sandbox.enabled == false then "off" else "on" end' "$base" 2>/dev/null)" ||
  refuse "cannot read '$base' as one JSON object (absent, unreadable, invalid JSON, or jq missing)"
[ "$enabled" != off ] || in_session

# 5.
hr_gate_sandbox_probe_var
arm="$HR_GATE_SANDBOX"
case "$arm" in
  bwrap | seatbelt) ;;
  *) refuse "this host has neither bubblewrap nor Seatbelt, so the gate run cannot be sandboxed here, and Run gates do not run here unsandboxed (docs/cli.md §6)" ;;
esac

# 6.
lsg_target_check
if [ "$HR_TARGET_KIND" = main ]; then
  registry="$(hr_state_path "$main" autonomous_logs/registry.json)" ||
    refuse "cannot resolve the run registry of '$main' to tell job mode from local mode"
  hr_registry_foreign_copy_var "$registry" "$main"
  case $? in
    0) ;;
    1) refuse "the target '$target' is the main checkout, accepted only in job mode, and the run registry records the live run $HR_REGISTRY_FOREIGN" ;;
    *) refuse "cannot read the run registry '$registry' to tell job mode from local mode" ;;
  esac
fi

# 7.
hr_wrapper_branch_var "$main" "$HR_TARGET_GITDIR" ||
  refuse "cannot read the branch of '$target' (detached HEAD?)"
branch="$HR_WRAPPER_BRANCH"
case "$branch" in
  -*) refuse "branch '$branch' starts with '-'" ;;
esac

# 8.
if [ "$HR_TARGET_KIND" = main ]; then
  profile="$base"
else
  registry="$(hr_state_path "$main" autonomous_logs/registry.json)" || registry=""
  profile=""
  [ -z "$registry" ] || profile="$(hr_registry_peek "$registry" "$branch" run_profile)" || profile=""
  case "$profile" in
    *$'\n'*) profile="" ;;
    /*) ;;
    *) profile="" ;;
  esac
  [ -n "$profile" ] ||
    refuse "the run registry records no per-run profile for '$branch': the gate sandbox takes its protected paths from the session's own profile"
  if [ ! -f "$profile" ] || [ -L "$profile" ] || [ ! -r "$profile" ] ||
    ! hr_json_single_object "$profile"; then
    refuse "no per-run profile for '$branch' at $profile: the gate sandbox takes its protected paths from the session's own profile"
  fi
fi

# 9.
scripts_dir="$(hr_scripts_dir "$main")" || refuse "cannot resolve scriptsDir from '$main/devscene.config.json'"
state_dir="$(hr_state_dir "$target")" || refuse "cannot resolve stateDir from '$target/devscene.config.json'"
case "$state_dir" in
  /*) refuse "stateDir '$state_dir' in '$target/devscene.config.json' is not repo-relative" ;;
esac
log_dir="$target/$(hr_test_run_lane_dir "$state_dir" "$branch")" ||
  refuse "cannot read the branch of '$target' (detached HEAD?)"
canonical_log_dir="$(hr_canonical_path_nogit "$log_dir")" || canonical_log_dir=""
case "$canonical_log_dir" in
  "$target"/?*) ;;
  *) refuse "the lane '$log_dir' does not lie under '$target'" ;;
esac
running_file="$log_dir/$label.running"
verdict_file="$log_dir/$label.verdict"

# Select the exact `.sandbox.filesystem.denyWrite` entries of <profile> under
# <target>/, in the profile's order: `LSG_DW_CANON` holds each one's canonical
# parent with its literal leaf, and `LSG_DW_ENTRY` the entry it came from. 1
# with `LSG_REFUSAL` set when the list cannot be read. Both arms take these.
lsg_deny_write_var() {
  local profile="$1" target="$2" list p c leaf
  LSG_DW_CANON=()
  LSG_DW_ENTRY=()
  if ! list="$(jq -r '.sandbox.filesystem.denyWrite
      | if type == "array" then .[] | strings | select(contains("\n") | not)
        else error("denyWrite is not a list") end' "$profile" 2>/dev/null)"; then
    LSG_REFUSAL="cannot read .sandbox.filesystem.denyWrite as a list from '$profile'"
    return 1
  fi
  while IFS= read -r p; do
    case "$p" in /*) ;; *) continue ;; esac
    case "$p" in *'*'*) continue ;; esac
    # Canonical parent, literal leaf, so a link entry is bound as itself.
    while [ "$p" != / ] && [ "${p%/}" != "$p" ]; do p="${p%/}"; done
    leaf="${p##*/}"
    case "$leaf" in
      '' | . | ..) c="$(hr_canonical_path_nogit "$p")" || continue ;;
      *)
        c="$(hr_canonical_path_nogit "${p%/*}/")" || continue
        c="${c%/}/$leaf"
        ;;
    esac
    case "$c" in "$target"/?*) ;; *) continue ;; esac
    LSG_DW_CANON+=("$c")
    LSG_DW_ENTRY+=("$p")
  done <<EOF
$list
EOF
  return 0
}

# Set `LSG_CRED_PATHS` to the newline-joined `.sandbox.credentials.files`
# paths of <base>, in its order, a `~/` entry once under `HOME` and once under
# the account's passwd home: `getent` where it answers, else `dscl`, since
# macOS has no `getent`. 1 with `LSG_REFUSAL` set when the list cannot be read.
lsg_credential_paths_var() {
  local base="$1" list p rel home homes h user nl='
'
  LSG_CRED_PATHS=""
  if ! list="$(jq -r '(.sandbox.credentials.files // [])
      | if type == "array" then .[] | objects | .path | strings | select(contains("\n") | not)
        else error("files is not a list") end' "$base" 2>/dev/null)"; then
    LSG_REFUSAL="cannot read .sandbox.credentials.files as a list from '$base'"
    return 1
  fi
  homes=""
  case "${HOME-}" in /?*) homes="${HOME%/}" ;; esac
  home="$(getent passwd "$(id -u)" 2>/dev/null | cut -d: -f6)" || home=""
  if [ -z "$home" ] && user="$(id -un 2>/dev/null)" && [ -n "$user" ]; then
    # `NFSHomeDirectory: <path>`, or the value on the next line when long.
    home="$(dscl . -read "/Users/$user" NFSHomeDirectory 2>/dev/null)" || home=""
    home="${home#NFSHomeDirectory:}"
    while :; do
      case "$home" in
        [[:space:]]*) home="${home#?}" ;;
        *) break ;;
      esac
    done
    home="${home%%"$nl"*}"
  fi
  case "$home" in
    /?*) [ "${home%/}" = "$homes" ] || homes="${homes:+$homes$nl}${home%/}" ;;
  esac
  while IFS= read -r p; do
    case "$p" in
      '~/'?*)
        rel="${p#\~/}"
        while IFS= read -r h; do
          [ -n "$h" ] || continue
          LSG_CRED_PATHS="$LSG_CRED_PATHS$h/$rel$nl"
        done <<EOF
$homes
EOF
        ;;
      /*) LSG_CRED_PATHS="$LSG_CRED_PATHS$p$nl" ;;
    esac
  done <<EOF
$list
EOF
  LSG_CRED_PATHS="${LSG_CRED_PATHS%"$nl"}"
  return 0
}

# Set `LSG_SCRIPT` to the target's own `run-test-suite.sh`.
lsg_worker_script_var() {
  if [ "$2" = . ]; then
    LSG_SCRIPT="$1/run-test-suite.sh"
  else
    LSG_SCRIPT="$1/$2/run-test-suite.sh"
  fi
}

# Set `LSG_ARGS` to the `bwrap` vector (THE BWRAP VECTOR, header) and
# `LSG_PLACEHOLDERS` to the newline-joined placeholder paths it mounts; 1 with
# `LSG_REFUSAL` set when it cannot be built.
lsg_bwrap_args_var() {
  local target="$1" label="$2" scripts_dir="$3" profile="$4" base="$5"
  local list p c i rel name nl='
'
  LSG_ARGS=(--new-session --unshare-all --die-with-parent
    --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --bind "$target" "$target")
  LSG_PLACEHOLDERS=""
  LSG_REFUSAL=""

  lsg_deny_write_var "$profile" "$target" || return 1
  for ((i = 0; i < ${#LSG_DW_CANON[@]}; i++)); do
    c="${LSG_DW_CANON[$i]}"
    p="${LSG_DW_ENTRY[$i]}"
    if [ -e "$c" ] || [ -L "$c" ]; then
      LSG_ARGS+=(--ro-bind "$c" "$c")
    elif [ -d "${c%/*}" ]; then
      LSG_ARGS+=(--ro-bind /dev/null "$c")
      LSG_PLACEHOLDERS="$LSG_PLACEHOLDERS$c$nl"
    else
      LSG_REFUSAL="cannot protect '$p' in the gate sandbox: its parent directory is absent"
      return 1
    fi
  done

  # Claude Code's own protected paths at the target's root, which its sandbox
  # write-protects whatever the profile says (`docs/sandbox-verification.md`,
  # the paragraph "Claude Code's built-in protected paths, new in this
  # session."): `.claude` whole, read-only after the loop so the loop's
  # placeholders under it are created first, and each root-level one by path.
  # `.mcp.json` is left out: every profile's exact list carries it.
  for rel in .bash_profile .bashrc .gitconfig .gitmodules .idea .profile .ripgreprc .vscode .zprofile .zshrc; do
    c="$target/$rel"
    if [ -e "$c" ] || [ -L "$c" ]; then
      LSG_ARGS+=(--ro-bind "$c" "$c")
    else
      LSG_ARGS+=(--ro-bind /dev/null "$c")
      LSG_PLACEHOLDERS="$LSG_PLACEHOLDERS$c$nl"
    fi
  done
  if [ -e "$target/.claude" ] || [ -L "$target/.claude" ]; then
    LSG_ARGS+=(--ro-bind "$target/.claude" "$target/.claude")
  else
    LSG_ARGS+=(--ro-bind /dev/null "$target/.claude")
    LSG_PLACEHOLDERS="$LSG_PLACEHOLDERS$target/.claude$nl"
  fi

  # The run copy's `.git`, read-only and last among the target's binds: it
  # closes the `omit` trio (`autonomous-watcher.sh` → RUN_PROFILE_COPY_GIT_PATHS),
  # which no placeholder may pin (F9), and comes after the loop so bwrap can
  # still create the loop's placeholder mount points under it.
  if [ -e "$target/.git" ] || [ -L "$target/.git" ]; then
    LSG_ARGS+=(--ro-bind "$target/.git" "$target/.git")
  fi

  lsg_credential_paths_var "$base" || return 1
  while IFS= read -r p; do
    [ -n "$p" ] || continue
    lsg_mask_credential "$p"
  done <<EOF
$LSG_CRED_PATHS
EOF

  if ! list="$(hr_profile_env_var_names "$base")"; then
    LSG_REFUSAL="cannot read .sandbox.credentials.envVars as a list from '$base'"
    return 1
  fi
  while IFS= read -r name; do
    [ -n "$name" ] || continue
    LSG_ARGS+=(--unsetenv "$name")
  done <<EOF
$list
EOF
  LSG_ARGS+=(--unsetenv RUN_TEST_SUITE_WORKER)

  lsg_worker_script_var "$target" "$scripts_dir"
  LSG_ARGS+=(--setenv TMPDIR /tmp --chdir "$target" -- bash "$LSG_SCRIPT" --no-detach "$label")
  LSG_PLACEHOLDERS="${LSG_PLACEHOLDERS%"$nl"}"
  return 0
}

# Set `LSG_PROFILE` to the newline-joined Seatbelt rules (THE SEATBELT
# PROFILE, header); 1 with `LSG_REFUSAL` set when it cannot be built.
lsg_seatbelt_profile_var() {
  local target="$1" profile="$2" base="$3" tmpdir="$4" i p c rel
  LSG_PROFILE=""
  LSG_REFUSAL=""

  lsg_sb_add '(version 1)'
  lsg_sb_add '(allow default)'
  lsg_sb_add '(deny network*)'
  lsg_sb_add '(allow network* (local ip "localhost:*"))'
  lsg_sb_add '(allow network* (remote ip "localhost:*"))'
  lsg_sb_add '(deny file-write*)'
  lsg_sb_path '(allow file-write* (subpath "' "$target" '"))' || return 1
  lsg_sb_path '(allow file-write* (subpath "' "$tmpdir" '"))' || return 1
  lsg_sb_add '(allow file-write* (literal "/dev/null") (literal "/dev/zero") (literal "/dev/tty") (literal "/dev/dtracehelper") (literal "/dev/stdout") (literal "/dev/stderr") (subpath "/dev/fd"))'

  lsg_deny_write_var "$profile" "$target" || return 1
  for ((i = 0; i < ${#LSG_DW_CANON[@]}; i++)); do
    lsg_sb_path '(deny file-write* (subpath "' "${LSG_DW_CANON[$i]}" '"))' || return 1
  done

  for rel in .bash_profile .bashrc .gitconfig .gitmodules .idea .profile .ripgreprc .vscode .zprofile .zshrc .claude .git; do
    lsg_sb_path '(deny file-write* (subpath "' "$target/$rel" '"))' || return 1
  done

  lsg_credential_paths_var "$base" || return 1
  while IFS= read -r p; do
    [ -n "$p" ] || continue
    [ -e "$p" ] || continue
    lsg_sb_path '(deny file-read* (subpath "' "$p" '"))' || return 1
    c="$(hr_canonical_path_nogit "$p")" || continue
    [ "$c" = "$p" ] || lsg_sb_path '(deny file-read* (subpath "' "$c" '"))' || return 1
  done <<EOF
$LSG_CRED_PATHS
EOF

  lsg_sb_add '(deny mach-lookup (global-name "com.apple.dnssd.service"))'
  lsg_sb_add '(deny mach-lookup (global-name "com.apple.coreservices.launchservicesd") (global-name "com.apple.lsd.mapdb") (global-name "com.apple.lsd.modifydb"))'
  lsg_sb_add '(deny appleevent-send)'
  lsg_sb_add '(deny mach-lookup (global-name "com.apple.coreservices.appleevents"))'
  return 0
}

lsg_sb_add() {
  local nl='
'
  LSG_PROFILE="${LSG_PROFILE:+$LSG_PROFILE$nl}$1"
}

# Add `<prefix><path><suffix>`; 1 with `LSG_REFUSAL` set for a path a Seatbelt
# string literal cannot carry.
lsg_sb_path() {
  case "$2" in
    *'"'* | *'\'* | *$'\n'*)
      LSG_REFUSAL="cannot express '$2' in the gate's Seatbelt profile"
      return 1
      ;;
  esac
  lsg_sb_add "$1$2$3"
}

# Set `LSG_ENV_ARGS` to `env`'s unset arguments: each base-profile envVars
# name, then `RUN_TEST_SUITE_WORKER`; 1 with `LSG_REFUSAL` set when the list
# cannot be read.
lsg_seatbelt_env_args_var() {
  local list name
  LSG_ENV_ARGS=()
  if ! list="$(hr_profile_env_var_names "$1")"; then
    LSG_REFUSAL="cannot read .sandbox.credentials.envVars as a list from '$1'"
    return 1
  fi
  while IFS= read -r name; do
    [ -n "$name" ] || continue
    LSG_ENV_ARGS+=(-u "$name")
  done <<EOF
$list
EOF
  LSG_ENV_ARGS+=(-u RUN_TEST_SUITE_WORKER)
  return 0
}

# Create a private temp directory, canonical, in `LSG_TMPDIR`; 1 with
# `LSG_REFUSAL` set, and nothing left behind, when it cannot.
lsg_tmpdir_var() {
  local raw
  LSG_TMPDIR=""
  if ! raw="$(mktemp -d "${TMPDIR:-/tmp}/launch-sandboxed-gates.XXXXXX")"; then
    LSG_REFUSAL="cannot create a temporary directory under '${TMPDIR:-/tmp}'"
    return 1
  fi
  if ! LSG_TMPDIR="$(hr_canonical_path_nogit "$raw")"; then
    rm -rf -- "$raw"
    LSG_TMPDIR=""
    LSG_REFUSAL="cannot resolve the temporary directory '$raw'"
    return 1
  fi
  return 0
}

# End what a Seatbelt round left running (START, SUPERVISE, WAIT, header):
# ignore `TERM`, send it to this supervisor's own process group, then to
# every process of this account whose `ps -E` line carries the word `$1`,
# the round's marker assignment. A `ps` that fails sweeps nothing more.
lsg_round_sweep() {
  local line pid
  trap '' TERM
  kill -TERM 0 2>/dev/null || :
  while IFS= read -r line; do
    line="${line#"${line%%[![:space:]]*}"}"
    pid="${line%%[[:space:]]*}"
    case "$pid" in '' | *[!0-9]*) continue ;; esac
    [ "$pid" != "$$" ] || continue
    case " ${line#"$pid"} " in
      *" $1 "*) kill -TERM "$pid" 2>/dev/null || : ;;
    esac
  done < <(ps -E -ww -U "$UID" 2>/dev/null)
}

# Mask one credential path, and its canonical form when that differs: a
# directory by a tmpfs, a regular file by `/dev/null`; an absent path adds
# nothing.
lsg_mask_credential() {
  local p="$1" c
  lsg_mask_one "$p"
  c="$(hr_canonical_path_nogit "$p")" || return 0
  [ "$c" = "$p" ] || lsg_mask_one "$c"
}

lsg_mask_one() {
  if [ -d "$1" ]; then
    LSG_ARGS+=(--tmpfs "$1")
  elif [ -f "$1" ]; then
    LSG_ARGS+=(--ro-bind /dev/null "$1")
  fi
}

# 10.
if [ "$mode" = launch ] && [ -f "$running_file" ]; then
  if age="$(hr_heartbeat_age "$running_file")"; then
    if [ "$age" -le "$HR_TEST_RUN_STALE_SECONDS" ]; then
      echo pending
      exit 3
    fi
  elif [ -f "$running_file" ]; then
    refuse "cannot read the heartbeat of '$running_file'"
  fi
fi

# 11.
case "$arm" in
  bwrap) arm_bin="$(command -v bwrap 2>/dev/null)" || arm_bin="" ;;
  seatbelt) arm_bin="$(command -v sandbox-exec 2>/dev/null)" || arm_bin="" ;;
esac
case "$arm_bin" in
  /*) [ -f "$arm_bin" ] && [ -x "$arm_bin" ] || arm_bin="" ;;
  *) arm_bin="" ;;
esac
if [ -z "$arm_bin" ]; then
  case "$arm" in
    bwrap) refuse "bwrap is not on PATH, so the gate run cannot be sandboxed on this bubblewrap host, and Run gates do not run here unsandboxed (docs/cli.md §6)" ;;
    seatbelt) refuse "sandbox-exec is not on PATH, so the gate run cannot be sandboxed on this macOS host, and Run gates do not run here unsandboxed (docs/cli.md §6)" ;;
  esac
fi

if [ "$mode" = supervise ] && [ "$arm" = bwrap ]; then
  lsg_bwrap_args_var "$target" "$label" "$scripts_dir" "$profile" "$base" || refuse "$LSG_REFUSAL"
  placeholders=()
  while IFS= read -r p; do
    [ -n "$p" ] && placeholders+=("$p")
  done <<EOF
$LSG_PLACEHOLDERS
EOF
  # Runs once `bwrap` has returned (START, SUPERVISE, WAIT, header).
  trap 'hr_placeholder_sweep_paths_var ${placeholders[@]+"${placeholders[@]}"}; exit 143' TERM
  "$arm_bin" "${LSG_ARGS[@]}" >/dev/null
  status=$?
  hr_placeholder_sweep_paths_var ${placeholders[@]+"${placeholders[@]}"}
  exit "$status"
fi

if [ "$mode" = supervise ]; then
  lsg_tmpdir_var || refuse "$LSG_REFUSAL"
  sb_tmpdir="$LSG_TMPDIR"
  sb_marker="LSG_ROUND_MARKER=$$.$(date +%s).$RANDOM"
  # Runs once `sandbox-exec` has returned (START, SUPERVISE, WAIT, header).
  trap 'lsg_round_sweep "$sb_marker"; rm -rf -- "$sb_tmpdir"; exit 143' TERM
  if ! lsg_seatbelt_profile_var "$target" "$profile" "$base" "$sb_tmpdir" ||
    ! lsg_seatbelt_env_args_var "$base"; then
    rm -rf -- "$sb_tmpdir"
    refuse "$LSG_REFUSAL"
  fi
  lsg_worker_script_var "$target" "$scripts_dir"
  if ! cd -- "$target"; then
    rm -rf -- "$sb_tmpdir"
    refuse "cannot enter the target '$target'"
  fi
  "$arm_bin" -p "$LSG_PROFILE" env "${LSG_ENV_ARGS[@]}" TMPDIR="$sb_tmpdir" "$sb_marker" \
    bash "$LSG_SCRIPT" --no-detach "$label" >/dev/null
  status=$?
  lsg_round_sweep "$sb_marker"
  rm -rf -- "$sb_tmpdir"
  exit "$status"
fi

# 12.
case "$arm" in
  bwrap)
    if ! preflight_err="$("$arm_bin" --ro-bind / / --dev /dev --unshare-all --proc /proc true 2>&1 >/dev/null)"; then
      preflight_err="${preflight_err%%$'\n'*}"
      refuse "bwrap cannot start a sandbox here: ${preflight_err:-no message}; on a host whose kernel.apparmor_restrict_unprivileged_userns is 1, unprivileged user namespaces need an AppArmor profile for bwrap (docs/cli.md §6)"
    fi
    ;;
  seatbelt)
    if ! preflight_err="$("$arm_bin" -p '(version 1)(allow default)' /usr/bin/true 2>&1 >/dev/null)"; then
      preflight_err="${preflight_err%%$'\n'*}"
      refuse "sandbox-exec cannot start a sandbox here: ${preflight_err:-no message}; Run gates do not run here unsandboxed (docs/cli.md §6)"
    fi
    ;;
esac

# The vector or profile is built here as well, so a refusal it carries reaches
# the caller rather than the supervisor's discarded stderr.
case "$arm" in
  bwrap) lsg_bwrap_args_var "$target" "$label" "$scripts_dir" "$profile" "$base" || refuse "$LSG_REFUSAL" ;;
  seatbelt)
    lsg_tmpdir_var || refuse "$LSG_REFUSAL"
    if ! lsg_seatbelt_profile_var "$target" "$profile" "$base" "$LSG_TMPDIR" ||
      ! lsg_seatbelt_env_args_var "$base"; then
      rm -rf -- "$LSG_TMPDIR"
      refuse "$LSG_REFUSAL"
    fi
    rm -rf -- "$LSG_TMPDIR"
    ;;
esac

t0="$(date +%s)"
errfile="$(mktemp "${TMPDIR:-/tmp}/launch-sandboxed-gates.XXXXXX")" ||
  refuse "cannot create a temporary file under '${TMPDIR:-/tmp}'"
trap 'rm -f "$errfile"' EXIT

# The subshell is the background job and `exec`s in place, keeping its PID,
# so `$!` stays the supervisor. `setsid` without `-f`: a background job of a
# non-interactive shell is no process-group leader, so it execs in place too.
# Without `setsid`, job control makes the job its own group's leader.
setsid_bin="$(command -v setsid 2>/dev/null)" || setsid_bin=""
case "$setsid_bin" in
  /*) ( trap '' HUP; exec "$setsid_bin" bash "$script_dir/launch-sandboxed-gates.sh" --supervise "$target" "$label" ) </dev/null >/dev/null 2>"$errfile" & ;;
  *)
    set -m
    ( trap '' HUP; exec bash "$script_dir/launch-sandboxed-gates.sh" --supervise "$target" "$label" ) </dev/null >/dev/null 2>"$errfile" &
    ;;
esac
supervisor_pid=$!
disown
set +m

# A lane file stamped at or after t0 is this call's run.
started() {
  [ -f "$verdict_file" ] && [ "$(hr_lane_mtime "$verdict_file")" -ge "$t0" ] && return 0
  [ -f "$running_file" ] && [ "$(hr_lane_mtime "$running_file")" -ge "$t0" ] && return 0
  return 1
}

deadline=$((SECONDS + HR_TEST_RUN_STALE_SECONDS))
while :; do
  if started; then
    echo pending
    exit 3
  fi
  # `kill -0` goes only to this shell's own child.
  if ! kill -0 "$supervisor_pid" 2>/dev/null; then
    if started; then
      echo pending
      exit 3
    fi
    first=""
    IFS= read -r first <"$errfile" 2>/dev/null || :
    first="${first#launch-sandboxed-gates.sh: }"
    refuse "the sandboxed gate run of $label did not start: ${first:-no message}"
  fi
  [ "$SECONDS" -lt "$deadline" ] || break
  sleep 1
done
refuse "the sandboxed gate run of $label did not start within ${HR_TEST_RUN_STALE_SECONDS}s"
