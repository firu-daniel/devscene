#!/usr/bin/env bash
# flow-walker.sh — the next step of a declared flow, read off its graph instead
# of worked out from prose: given the flow, the branch and the outcome of the
# node that just ran, print the next action in one fixed form. This script is a
# hand-off: the walk is `devscene-flow-walker`'s, the flow host's compatibility
# command (`devscene-flow-host/README.md` → `## The command line`), and HAND-OFF
# below is all this script does itself.
#
# THE WALKER ROUTES; THE ORCHESTRATOR JUDGES. It owns the next node, the shared
# counter and its cap, both skip semantics, the round number, each reviewer's
# `iteration:` and review-mode arguments and the escalation payload, and it
# rejects an outcome the pending node does not declare. Which outcome a return
# carries, and what a binding resolves to, stay the orchestrator's.
#
# THE SAFETY CONTRACT IS DELIBERATELY NOT THE WALKER'S. The STOP check, the
# `.dispatch_counter` increment, the PAUSE check and the halt messages stay
# orchestrator steps, so the heartbeat carries the literal slot
# `(#<total_dispatches>)` for the orchestrator to fill. A binding is printed by
# NAME and never resolved; no dispatch prompt is composed — only the values the
# core's dispatch block lacks (`arg.iteration`, `arg.review_mode`,
# `arg.findings_file`) and the prompt variant. This holds for the step verbs
# (`start`, `next`, `current`). `run` and `returned` check STOP, PAUSE and the
# kill switch and count each agent themselves, and print each whole prompt:
# their caller does none of it again. `observations` checks and counts nothing:
# it starts no agent.
#
# USAGE — each call one literal command from the repository root:
#
#   bash <scripts_dir>/flow-walker.sh start   --flow <flow> --branch <branch> [--entry <node>]
#   bash <scripts_dir>/flow-walker.sh next    --flow <flow> --branch <branch> --outcome <outcome> [--node <node>] [--findings <path>]
#   bash <scripts_dir>/flow-walker.sh current --flow <flow> --branch <branch>
#   bash <scripts_dir>/flow-walker.sh check-round-file --findings <path>
#   bash <main checkout>/<scripts_dir>/flow-walker.sh run      --engine <docs|task|user_review> --branch <branch> --plugin-dir <dir>
#   bash <main checkout>/<scripts_dir>/flow-walker.sh returned --engine <docs|task|user_review> --branch <branch> --plugin-dir <dir> --step <token>
#   bash <main checkout>/<scripts_dir>/flow-walker.sh observations --branch <branch>
#
#   `run` and `returned` are called by the session of a run typed in a terminal —
#   a docs catalog run (`docs`) or a task run (`task`), each to its end, the
#   end-of-run checks included, or a user-review round (`user_review`), through
#   its documentation phase, up to the tick of its docs entry, `R5d` — and by
#   nothing else: the main checkout's copy of this script, from the root of the
#   checkout the run is in.
#   A task run is driven through its last ledger entry, `D`, and handed to the
#   session once at most: at `E`, when that entry is open after the reviews, for
#   the interactive tests, after which the session ticks `E` and issues `run`
#   again. A user-review round is handed to the session at `R4`, when that entry
#   is open after the UI-test plan update, for the interactive tests, after which
#   the session ticks `R4` and issues `run` again; and at its first open entry
#   after `R5d`, from which the rest of the round is the session's. `run`
#   starts the run, or goes on from the files on disk. `returned` goes on once
#   every agent of the last `action: dispatch` has answered and each answer is
#   in its `return_file:`, or at once after an `action: wait`, for which no
#   return file is owed; its <token> is the one in that action's `then:`. <dir>
#   is the plugin's root.
#
#   `observations` is called by the session of a user-review round, at the
#   round's observations step, from the same copy and the same root. It writes
#   what the flow host noticed during the round's planning, its fixes, its
#   UI-test plan update, its gates and its documentation phase into the branch's
#   observations file and commits nothing: the session commits that file.
#
#   Every flag is required, and no value may carry a `$`.
#
#   `check-round-file` runs the check a round gate's return must pass, for a
#   flow routed by prose. It is read-only, takes no lock, reads no configuration
#   or graph, and refuses `--flow` and `--branch`; a relative <path> resolves
#   against the repository root.
#
#   `current` is read-only and takes no lock: it re-renders the saved pending
#   step in the form it was printed, with the values read from disk when it was
#   printed, and is how a planning (re-)entry finds a saved walk to continue.
#   Its output names the saved `awaiting`: one `action: dispatch` block of a
#   non-gate node is `dispatch`; gate blocks are `set`; `binding: <ask>` is
#   `answer`, any other `binding:` (`<escalate>`, `<terminal_handoff>`) is
#   `done` — a finished walk, re-printed but continued by nothing: `next`
#   refuses it with exit 1.
#
#   <outcome>  a key of the pending node's `outcomes` (of the `--node` gate
#              while a set is pending), or `answered` while an `<ask>` is
#              pending. `FAIL` requires `--findings`; so do `PASS` and `FAIL`
#              at a round gate — a node some `round` node lists in its
#              `gates` — whose reviewer writes a file every round.
#   --node     the node the outcome is for, `[a-z0-9_]` only. Required while a
#              set is pending, naming a gate of the set with no recorded
#              outcome; otherwise optional and, when given, the pending node.
#   --findings the reviewer's findings_file; it may not carry a tab. A round
#              gate's `PASS` or `FAIL` reads it, absolute as given and relative
#              under the repository root (ROUNDS, on a refused file).
#   The graph is `<this script's dir>/flows/<flow>.graph.json`, formatVersion
#   6; the root is a bare `git rev-parse --show-toplevel` in the working
#   directory. Each branch keeps its own walk, so a call naming another branch
#   is not refused; one naming another flow than the branch's saved walk is.
#
# ROUNDS — a `round` node dispatches nothing. Arriving at it (the writer's
# outcome, or a `start`) OPENS the round: each gate's skip constructs are
# evaluated in `gates` order before anything is printed, and every gate not
# skipped is due, all dispatched at once as one SET. Each gate's outcome is
# recorded by its own `next --node <gate>`, in any order; until the last one
# the walker prints `wait`. The last outcome is the JOIN. A gate whose round
# file was refused is dispatched again first, as one set in the same round,
# even beside a held gate; once no refused gate is out, when any gate's outcome
# was `error` or `blocker` (HELD, not routed when recorded), the first held
# gate's binding is printed and the round is not closed; otherwise the round
# closes FAIL when a gate recorded FAIL (a skipped gate counts as passed), else
# PASS — with every gate skipped, at once on arrival — followed through the
# node's `outcomes` as an agent's outcome is. Two numbers are kept apart: the
# loop COUNTER (`counter.<name>`, the heartbeat's `{iteration}`) alone drives
# the cap and the review mode; the ROUND NUMBER names the round files, is the
# same index in every gate's folder, and carries on across the branch's
# planning history. A `start` at a round's writer or round node resumes the
# round number and the round's recorded verdicts from the round files on disk;
# convergence is never inferred from files.
#
# A REFUSED ROUND FILE records no verdict. A gate's `PASS` or `FAIL` whose
# --findings `check-round-file` would refuse marks the gate for re-dispatch,
# and the walker waits for the gates still out; with none out, every marked
# gate is dispatched again as one set, in the same round (ROUNDS). The third
# refusal of one gate in a round holds it as `error`. A refusal moves neither
# the round number nor the counter, and never reaches the writer.
#
# OUTPUT — stdout, `key: value` lines, in this order, for the step verbs:
#
#   dispatch  action: dispatch / node: / agent: / prompt: (writer nodes) /
#             arg.iteration: (a round's writer, either variant: the round
#             number the write feeds) / arg.findings_file: (with `prompt:
#             revision`: one line per findings file of the closed round, in
#             `gates` order; `ui_writer`'s one) / arg.iteration: (a round gate:
#             the round number; any other reviewer: the next free index in its
#             findings folder) / arg.review_mode: full|converging (a round
#             gate: `full` while the counter is below the round node's
#             `convergingFrom`) / skip: <node> <skipped|passed-by-exclusion>,
#             round: <n> <PASS|FAIL> (<n> the round it closed) and ledger: <id>
#             lines for what the walk passed through /
#             heartbeat: <template, {iteration} = the counter>  (#<total_dispatches>)
#   set       one dispatch block per due gate, in `gates` order, back to back;
#             the passed-through skip: / round: / ledger: lines in the first
#             block only. A set of one gate is a single dispatch block. A set
#             re-dispatched after a refusal adds, among the first block's
#             passed-through lines, refused: <gate> attempt <n> of 3: <reason>
#             per gate in it
#   wait      action: wait / node: <round> / recorded: <gate> <outcome>, or
#             for a refused file refused: <gate> attempt <n> of 3: <reason> /
#             pending: <gate> per gate still out, in `gates` order; a gate
#             marked for re-dispatch is not out
#   binding   action: binding / binding: <name> / node: / then
#             <ask>               agent: / resume: <node>
#             <escalate>          agent: (none when node: is a round node) /
#                                 reason: <cap|error|blocker>, and for a cap:
#                                 findings_file: per file of the closing round /
#                                 rounds: <node> <its folder's FAIL files> (a
#                                 node recorded `skipped` omitted) / evidence
#                                 lines / summary: ({cap}; {open_gates} the
#                                 closing round's FAIL gates, `, `-joined);
#                                 at a join with a held outcome, node: and
#                                 agent: are the first held gate's in `gates`
#                                 order, reason: its outcome, then held: <gate>
#                                 <outcome> per held gate, one refused: line
#                                 per gate held by refusal, and no round: line
#             <terminal_handoff>  report: <key> <value> per recorded key
#             then its skip: / round: / ledger: lines.
#
#   `observations` prints one of these two lines, <path> relative to the
#   repository root:
#
#     observations: <n> added to <path>
#     observations: none
#
#   `run` and `returned` print one `note: <line>` per line the run narrated, then
#   one of these five actions; every path is absolute:
#
#   dispatch  action: dispatch / per agent, back to back: node: /
#             agent: <plugin>:<agent> / heartbeat: <text>  (#<its dispatch
#             number>) / return_file: <path> / prompt: << and a random token,
#             the prompt's lines, that token alone on a line / after the last
#             agent, then: <the `returned` command>
#   wait      `task` and `user_review` only, while a gate round runs on past the
#             call: action: wait / waiting_for: <one line naming the round> /
#             then: <the `returned` command>, run at once; no agent is out
#   ask       action: ask / per open question question: <path> and
#             answer_file: <path> / then: <the `run` command>
#   stopped   action: stopped / reason: unsafe|unfinished|pause|budget|
#             undelivered|stop|kill-switch|graph-change (`task` and `user_review`
#             only: the user answered `stop` to changed graphs) / go_on: <one
#             sentence: the file to delete or edit, if any, and the command to
#             type; for `unsafe` on `user_review`, each file to edit,
#             `, `-joined> / for `unsafe`, question: <path> per question
#   done      action: done / next: <entry> when the run is handed over: for
#             `task`, E; for `user_review`, R4 while it is open, else, with R5d
#             ticked or `[-]`, the first open entry after R5d: R5s, or a later
#             one when the session has ticked that.
#             Otherwise no entry is open, and
#             summary: <path> follows when `HEAD` holds the section of the run
#             or the round
#
#   A `then:` command is run as printed: it names this script by its full path
#   and leaves out the flags HAND-OFF appends.
#
# EXIT CODES — the command's, as `devscene-flow-host/README.md` → `## The
# command line` gives them, plus this script's own refusals:
#
#   0  an action was printed; for check-round-file, the named round file is
#      valid and nothing is printed; for observations, its line was printed,
#      `none` included, and stderr may carry `flow-walker: ` lines beside it
#   1  refusal: a usage error; a step the walk refuses (an undeclared outcome,
#      a gate not pending, a missing `--node`, a finished walk, an `--entry`
#      outside the flow's entries, an unresolvable phase flag); `next` or
#      `current` with no saved walk (a re-entry's "no saved walk"); no
#      `<this script's dir>/flows/<flow>.graph.json`; for `run` and `returned`,
#      an `--engine` other than `docs`, `task` or `user_review`; for those two
#      and `observations`, a value carrying a `$`, or another call for the
#      branch still running; for `returned`, no agents handed out and no wait
#      open, a <token> that is not the last one, another run that went on in
#      between, or an absent return file
#   2  a fault: not inside a git repository; a graph that does not load or
#      declares another flow; a lock not acquired within 120 s; for
#      `observations`, an observations file that cannot be read or written; any
#      other failure, `internal error: <type>: <message>` among them. This
#      script's own: lib/harness-run-lib.sh predates this walker; for `run`,
#      `returned` and `observations`, the main checkout cannot be placed; the
#      flow host's workspace is incomplete, answered `npx devscene init
#      --upgrade`; the flow host's environment is not provisioned, answered
#      `flow-host-provision.sh` (HAND-OFF)
#   3  check-round-file only: the named round file is invalid or absent. That
#      command's usage refusals stay 1 and its faults 2
#   Every non-zero exit prints one `flow-walker: <cause>` line on stderr and
#   nothing on stdout. A fault after `start` or `next` saved the walk leaves it
#   saved.
#
# HAND-OFF — what this script does, in order, and nothing else:
#
#   1. Sources lib/harness-run-lib.sh from beside itself. Every layout name
#      below comes from that library's declared mirror (THE FLOW HOST'S
#      ENVIRONMENT, its six layout `HR_FLOW_HOST_*` names); this script spells
#      none. A library that cannot be sourced, defines no `hr_repo_root`,
#      `hr_state_dir`, `hr_wrapper_main_of`, `hr_flow_host_missing` or
#      `hr_flow_host_exec`, or leaves one of the six names unset or empty
#      predates this walker: exit 2, for every verb.
#   2. For every verb but `check-round-file`: deletes
#      `<root>/<stateDir>/.flow_walker_state` when it is a regular file and not
#      a symbolic link — the bash walker's flat state, which would stand where
#      the command keeps its per-branch directory — and prints nothing about
#      it. When the root or `stateDir` does not resolve, deletes nothing and
#      leaves the cause to the command.
#   3. For `run`, `returned` and `observations`: places the main checkout with
#      the library's `hr_wrapper_main_of`, from this script's own directory and
#      never from the caller. When it cannot be placed: exit 2, running nothing.
#   4. Refuses with exit 2, running nothing, when the library's
#      `hr_flow_host_missing` names a cause, choosing the remedy by its status.
#      Status 2, a workspace root file under `<scripts_dir>/python/` is absent:
#      the one stderr line names `npx devscene init --upgrade`, which is what
#      provisioning and `doctor`'s `flow-host` check name in that state. Status
#      1 — `uv` is not on PATH, the environment's marker file is absent, or its
#      `bin/devscene-flow-walker` is not executable: the one stderr line names
#      `bash <scripts_dir>/flow-host-provision.sh`, run outside the sandbox —
#      the same remedy the provisioning line and `doctor`'s `flow-host` check
#      print.
#   5. Is the library's: `hr_flow_host_exec` execs, under `uv` from the
#      environment beside this script,
#
#        devscene-flow-walker <arguments> [--flows <this script's dir>/flows] [--main-repo <main checkout>]
#
#      Why no environment variable chooses what runs, and why `--no-cache` is
#      always passed, is that function's header.
#
#      `--flows` is appended for every verb but `check-round-file` and
#      `observations`, and `--main-repo` for `run`, `returned` and
#      `observations` only, because the command refuses a flag its verb does not
#      take. Both come last, and the command keeps a repeated flag's last value,
#      so a caller overrides neither. Every other argument passes through
#      unchanged, and the command's stdout, stderr and exit status are the
#      caller's answer.
#
#   THE WALK'S STATE, LOCKS AND RECORDS ARE THE COMMAND'S, under
#   `<state_dir>/.flow_walker_state/` (`devscene-flow-host/README.md` →
#   `## What it reads, answers and keeps`).
#
# REPRO — in a throwaway fixture, never in a checkout:
#
#   d=$(mktemp -d); git -C "$d" init -q -b feat_x; cd "$d"
#   npx devscene init     # writes <scripts_dir>/ and, with uv, builds <scripts_dir>/python/.venv
#   printf 'verdict: PASS\n' > p0.md
#   bash <scripts_dir>/flow-walker.sh start --flow task_plan_writing --branch feat_x
#     -> exit 0, action: dispatch, node: plan_writer, prompt: initial, arg.iteration: 0
#   mv <scripts_dir>/python/.venv <scripts_dir>/python/.venv.off
#   bash <scripts_dir>/flow-walker.sh current --flow task_plan_writing --branch feat_x
#     -> exit 2, nothing on stdout, stderr flow-walker: the flow host is not
#        provisioned (...): run bash <scripts_dir>/flow-host-provision.sh outside the sandbox
#   bash "$d"/<scripts_dir>/flow-walker.sh run --engine docs --branch feat_x --plugin-dir "$d"
#     -> exit 2, nothing on stdout, the same line naming "$d"/<scripts_dir>/flow-host-provision.sh
#   mv <scripts_dir>/python/.venv.off <scripts_dir>/python/.venv
#   bash <scripts_dir>/flow-walker.sh check-round-file --findings absent.md
#     -> exit 3, stderr flow-walker: absent.md: no single verdict line (no `--flows` error)
#   bash <scripts_dir>/flow-walker.sh check-round-file --findings p0.md   -> exit 0, no output
#   rm -rf <state_dir>/.flow_walker_state; printf 'flow=x\n' > <state_dir>/.flow_walker_state
#   bash <scripts_dir>/flow-walker.sh current --flow task_plan_writing --branch feat_x
#     -> exit 1, flow-walker: no walk in progress at <root>/<state_dir>/.flow_walker_state/task_plan_writing/feat_x.json: ...;
#        the flat <state_dir>/.flow_walker_state is gone

set -uo pipefail

fw_given="$(dirname "${BASH_SOURCE[0]}")"
fw_dir="$(cd "$fw_given" && pwd)"
fw_lib="$fw_dir/lib/harness-run-lib.sh"

fw_predates() {
  printf 'flow-walker: %s predates this walker (%s): delete that file and re-run devscene init, which writes the current copy\n' "$fw_lib" "$1" >&2
  exit 2
}

# shellcheck source=/dev/null
{ [ -r "$fw_lib" ] && . "$fw_lib"; } || fw_predates "it cannot be sourced"
for fw_fn in hr_repo_root hr_state_dir hr_wrapper_main_of hr_flow_host_missing hr_flow_host_exec; do
  declare -F "$fw_fn" >/dev/null || fw_predates "it defines no $fw_fn"
done
for fw_name in HR_FLOW_HOST_DIRNAME HR_FLOW_HOST_PACKAGES HR_FLOW_HOST_WORKSPACE_FILES \
  HR_FLOW_HOST_ENV_DIRNAME HR_FLOW_HOST_SOURCE_DIRNAME HR_FLOW_HOST_ENV_MARKER; do
  [ -n "${!fw_name-}" ] || fw_predates "it sets no $fw_name"
done

fw_added=()
case "${1-}" in
  start|next|current|run|returned|observations)
    [ "$1" = observations ] || fw_added=(--flows "$fw_dir/flows")
    if fw_root="$(hr_repo_root)" && fw_state_dir="$(hr_state_dir "$fw_root")"; then
      fw_flat="$fw_root/$fw_state_dir/.flow_walker_state"
      if [ -f "$fw_flat" ] && [ ! -L "$fw_flat" ]; then
        rm -f "$fw_flat"
      fi
    fi
    ;;
esac
case "${1-}" in
  run|returned|observations)
    if ! fw_main="$(hr_wrapper_main_of "$fw_dir")"; then
      printf 'flow-walker: cannot place the main checkout from %s\n' "$fw_dir" >&2
      exit 2
    fi
    fw_added+=(--main-repo "$fw_main")
    ;;
esac

fw_status=0
fw_missing="$(hr_flow_host_missing "$fw_dir" devscene-flow-walker)" || fw_status=$?
if [ "$fw_status" -eq 2 ]; then
  printf 'flow-walker: the flow host workspace is incomplete (%s): run npx devscene init --upgrade\n' "$fw_missing" >&2
  exit 2
elif [ "$fw_status" -ne 0 ]; then
  printf 'flow-walker: the flow host is not provisioned (%s): run bash %s/flow-host-provision.sh outside the sandbox\n' "$fw_missing" "$fw_given" >&2
  exit 2
fi

hr_flow_host_exec "$fw_dir" devscene-flow-walker "$@" ${fw_added[@]+"${fw_added[@]}"}
