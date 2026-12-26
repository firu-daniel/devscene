#!/usr/bin/env bash
# run-summary.sh — adds a task run's, a user-review round's or a docs catalog
# run's section to a branch's run summary, puts back a summary that could not be
# committed, and records a dispatched agent's report. This script is a hand-off,
# routed by its first argument: `write`, `write-round`, `write-docs` and
# `put-back` go to `devscene-run-summary` (`devscene-run-report/pyproject.toml` →
# `[project.scripts]`), `report` goes to `devscene-run-reports`
# (`devscene-flow-host/pyproject.toml` → `[project.scripts]`), and any other
# first argument goes to `devscene-run-summary`, which refuses it with its
# usage. It passes its arguments through untouched and never parses or re-words
# the command's output.
#
# USAGE — each call one literal command from the repository root:
#
#   bash <scripts_dir>/run-summary.sh write <branch>
#   bash <scripts_dir>/run-summary.sh write-round <branch>
#   bash <scripts_dir>/run-summary.sh write-docs <branch>
#   bash <scripts_dir>/run-summary.sh put-back <branch>
#   bash <scripts_dir>/run-summary.sh report <branch> <agent> <state_dir>/scratch/<file>.json
#
#   `write` prints `written: <path>` or `unchanged: <path>` as its first stdout
#   line, followed by the task-run section. `write-round` prints the same first
#   line, followed by the user-review round's section, and `write-docs`, called
#   once no entry of a docs catalog run's checklist is open, the same first
#   line, followed by that run's section. The run driver calls `write` and
#   `write-round`, from the main checkout; in a task run or a round typed in a
#   terminal, that flow's session does. The flow host calls `write-docs`, from
#   the main checkout, on a headless docs catalog run and on one typed in a
#   terminal.
#   `put-back`, called only by the session of a user-review round typed in a
#   terminal, when the summary could not be committed, prints one
#   `put back: <path>` or `unchanged: <path>` line. `report` prints one
#   `recorded: <agent> <n>` line. No flow's session calls it: the flow host
#   records the agents' reports itself.
#
# EXIT CODES — the command's, plus this script's own faults:
#
#   0  the section was written or found unchanged, the summary was put back or
#      had nothing to put back, or the report was recorded
#   1  refusal
#   2  a fault. `write-docs` answers it, with no file written, while an entry of
#      the checklist is open or `phases.docs` is not `true`. This script's own:
#      lib/harness-run-lib.sh predates this script;
#      the flow host's workspace is incomplete (`hr_flow_host_missing` status
#      2), answered `npx devscene init --upgrade`, which is what provisioning
#      and `doctor`'s `flow-host` check name in that state; the flow host's
#      environment is not provisioned (every other cause), answered
#      `flow-host-provision.sh`
#   Every non-zero exit prints one `run-summary: <cause>` line on stderr and
#   nothing on stdout.
#
# REPRO — in a throwaway fixture, never in a checkout:
#
#   d=$(mktemp -d); git -C "$d" init -q -b feat_x; cd "$d"
#   npx devscene init --no-provision-python   # writes <scripts_dir>/, builds no <scripts_dir>/python/.venv
#   bash <scripts_dir>/run-summary.sh write feat_x
#     -> exit 2, nothing on stdout, stderr run-summary: the flow host is not
#        provisioned (...): run bash <scripts_dir>/flow-host-provision.sh outside the sandbox

set -uo pipefail

rs_given="$(dirname "${BASH_SOURCE[0]}")"
rs_dir="$(cd "$rs_given" && pwd)"
rs_lib="$rs_dir/lib/harness-run-lib.sh"

rs_predates() {
  printf 'run-summary: %s predates this script (%s): delete that file and re-run devscene init, which writes the current copy\n' "$rs_lib" "$1" >&2
  exit 2
}

# shellcheck source=/dev/null
{ [ -r "$rs_lib" ] && . "$rs_lib"; } || rs_predates "it cannot be sourced"
for rs_fn in hr_flow_host_missing hr_flow_host_exec; do
  declare -F "$rs_fn" >/dev/null || rs_predates "it defines no $rs_fn"
done
for rs_name in HR_FLOW_HOST_DIRNAME HR_FLOW_HOST_PACKAGES HR_FLOW_HOST_WORKSPACE_FILES \
  HR_FLOW_HOST_ENV_DIRNAME HR_FLOW_HOST_SOURCE_DIRNAME HR_FLOW_HOST_ENV_MARKER; do
  [ -n "${!rs_name-}" ] || rs_predates "it sets no $rs_name"
done

case "${1-}" in
  report) rs_script=devscene-run-reports ;;
  *) rs_script=devscene-run-summary ;;
esac

rs_status=0
rs_missing="$(hr_flow_host_missing "$rs_dir" "$rs_script")" || rs_status=$?
if [ "$rs_status" -eq 2 ]; then
  printf 'run-summary: the flow host workspace is incomplete (%s): run npx devscene init --upgrade\n' "$rs_missing" >&2
  exit 2
elif [ "$rs_status" -ne 0 ]; then
  printf 'run-summary: the flow host is not provisioned (%s): run bash %s/flow-host-provision.sh outside the sandbox\n' "$rs_missing" "$rs_given" >&2
  exit 2
fi

hr_flow_host_exec "$rs_dir" "$rs_script" "$@"
