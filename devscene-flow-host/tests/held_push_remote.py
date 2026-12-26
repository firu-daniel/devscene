"""The rule this module exists to enforce: a suite that drives a run through a held push has a real
remote, so a push that must not happen shows in the remote's tip and never only in what a fake
printed.

`HeldPushRemote` takes a planted run copy and its main checkout's scripts directory. It makes the
bare `origin` under the directory given, pushes the run branch to it, sets
`refs/remotes/origin/<branch>` in the run copy, and replaces two scripts:
- `push-branch.sh` does what the real script's header states for a workflow change. It refreshes
  the remote ref, then judges the commits to send. When they change a file under
  `.github/workflows/`, `--hold-workflows` prints the hold line and one path line per file, and the
  call without it prints the refusal line naming the files and appends that line to the record
  `refusals` reads; neither pushes. Otherwise it pushes the branch.
- `commit-on-branch.sh` runs the wrapper that was there, its arguments unchanged. When that one
  exits `0` or `3` and the call carries `--push`, it runs `push-branch.sh`, with `--hold-workflows`
  when the call carries it. On exit `0` the `pushed:` line becomes `yes`, `held`, `refused` or
  `failed`; on exit `3` a held push adds `pushed: held`, as the real wrapper's return block does.

`commit_workflow` commits workflow files at once. Two settings place such a commit inside a drive:
- `commit_workflow_after` makes the commit when the wrapper has made its next commit of a kind, so
  the driver meets it at its next check or push.
- `checks_fail_until` makes every push call but a commit's own exit `1` with no line, which stops no
  run, until the wrapper is called with `--push` for a kind. A commit an earlier row left is then
  first held at that kind's commit.

`push_by_hand` pushes to the remote's path, not to `origin`, so the run copy's remote ref stays
stale, as it does after a push from another checkout.

Deliberately not covered:
- The credential scan, the retries and every other refusal of the real script, and the real
  wrapper's stage set: the `cli` suite's.
- A merge among the commits to send.
"""

import shlex
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from round_fixtures import commit, git

WORKFLOW_SUBJECT: Final = "ci: Change a workflow"

# Called as `[--hold-workflows] <worktree>`.
_PUSH: Final = r"""
hold=no
if [ "$1" = --hold-workflows ]; then hold=yes; shift; fi
cd "$1" || exit 1
if [ -z "${HELD_PUSH_REMOTE_COMMIT-}" ] && [ -f "$state/checks-fail-until" ]; then exit 1; fi
git fetch -q origin "+refs/heads/$branch:refs/remotes/origin/$branch" || exit 1
changed="$(git log --format= --name-only --no-renames "refs/remotes/origin/$branch..HEAD" \
  -- .github/workflows/ | sort -u)"
if [ -n "$changed" ] && [ "$hold" = yes ]; then
  echo "push-branch.sh: holding the push: the commits to send change a file under" \
    ".github/workflows/; nothing was pushed — push them by hand in a supervised session"
  while IFS= read -r path; do
    echo "push-branch.sh: held workflow path: $path"
  done <<<"$changed"
  exit 0
fi
if [ -n "$changed" ]; then
  line="refusing to push: the commits to send change a file under .github/workflows/, and a"
  line="$line workflow edit is supervised-only; nothing was pushed; changed: ${changed//$'\n'/, }"
  echo "$line" >>"$state/refusals"
  echo "push-branch.sh: $line"
  exit 0
fi
if git push -q origin "HEAD:refs/heads/$branch" >&2; then
  echo "push-branch.sh: pushed $branch to origin"
else
  echo "push-branch.sh: push failed for $branch"
fi
"""
# Called as `--repo <worktree> --artifact|--unit <kind> …`.
_WRAPPER: Final = r"""
here="$(cd "$(dirname "$0")" && pwd -P)"
worktree="$2"
kind="$4"
push=no
hold=()
for word in "$@"; do
  if [ "$word" = --push ]; then push=yes; fi
  if [ "$word" = --hold-workflows ]; then hold=(--hold-workflows); fi
done
if [ "${#hold[@]}" -gt 0 ]; then echo "$kind" >>"$state/holding-commits"; fi
out="$(bash "$here/planted-commit-on-branch.sh" "$@")"
status=$?
pushed=no
if [ "$push" = yes ] && { [ "$status" -eq 0 ] || [ "$status" -eq 3 ]; }; then
  if [ "$(cat "$state/checks-fail-until" 2>/dev/null)" = "$kind" ]; then
    rm "$state/checks-fail-until"
  fi
  answer="$(HELD_PUSH_REMOTE_COMMIT=1 bash "$here/push-branch.sh" ${hold[@]+"${hold[@]}"} \
    "$worktree")"
  case "$answer" in
    *"holding the push:"*) pushed=held ;;
    *"refusing to push:"*) pushed=refused ;;
    *": pushed "*) pushed=yes ;;
    *) pushed=failed ;;
  esac
fi
if [ "$status" -eq 0 ]; then
  printf '%s\n' "$out" | sed "s/^pushed: .*/pushed: $pushed/"
else
  printf '%s\n' "$out"
  if [ "$pushed" = held ]; then echo "pushed: held"; fi
fi
if [ "$status" -eq 0 ] && [ -f "$state/workflow-after-$kind" ]; then
  cd "$worktree" || exit 1
  while IFS= read -r path; do
    mkdir -p "$(dirname "$path")"
    echo "on: push" >"$path"
    git add -- "$path"
  done <"$state/workflow-after-$kind"
  rm "$state/workflow-after-$kind"
  git -c user.name=r -c user.email=r@r -c commit.gpgsign=false commit -q -m "$subject" >&2
fi
exit "$status"
"""


class HeldPushRemote:
    def __init__(self, directory: Path, worktree: Path, scripts: Path, *, branch: str) -> None:
        self._worktree = worktree
        self._branch = branch
        self._bare = directory / "origin.git"
        self._state = directory / "held-push-remote"
        self._state.mkdir()
        git(directory, "init", "-q", "--bare", str(self._bare))
        git(worktree, "remote", "add", "origin", str(self._bare))
        git(worktree, "push", "-q", "origin", f"HEAD:refs/heads/{branch}")
        git(worktree, "fetch", "-q", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}")

        wrapper = scripts / "commit-on-branch.sh"
        wrapper.rename(scripts / "planted-commit-on-branch.sh")
        settings = "".join(
            f"{name}={shlex.quote(value)}\n"
            for name, value in (
                ("state", str(self._state)),
                ("branch", branch),
                ("subject", WORKFLOW_SUBJECT),
            )
        )
        for path, body in ((wrapper, _WRAPPER), (scripts / "push-branch.sh", _PUSH)):
            path.write_text("#!/usr/bin/env bash\n" + settings + body, encoding="utf-8")
            path.chmod(0o755)

    def commit_workflow(self, paths: Sequence[str]) -> None:
        planted = [self._worktree / rel for rel in paths]
        for path in planted:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("on: push\n", encoding="utf-8")
        commit(self._worktree, planted, WORKFLOW_SUBJECT)

    def commit_workflow_after(self, kind: str, paths: Sequence[str]) -> None:
        self._set(f"workflow-after-{kind}", "".join(f"{path}\n" for path in paths))

    def checks_fail_until(self, kind: str) -> None:
        self._set("checks-fail-until", f"{kind}\n")

    def push_by_hand(self) -> None:
        git(self._worktree, "push", "-q", str(self._bare), f"HEAD:refs/heads/{self._branch}")

    def remote_tip(self) -> str:
        return git(self._bare, "rev-parse", f"refs/heads/{self._branch}").strip()

    def refusals(self) -> list[str]:
        """The lines of the refused pushes, oldest first."""
        return self._lines("refusals")

    def holding_commits(self) -> list[str]:
        """The kind of each commit call that carried `--hold-workflows`, oldest first."""
        return self._lines("holding-commits")

    def _set(self, name: str, text: str) -> None:
        (self._state / name).write_text(text, encoding="utf-8")

    def _lines(self, name: str) -> list[str]:
        path = self._state / name
        return path.read_text(encoding="utf-8").splitlines() if path.exists() else []
