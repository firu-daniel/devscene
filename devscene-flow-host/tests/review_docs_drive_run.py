"""The rule this module exists to enforce: the suites that drive a user-review round's docs phase
end to end share one planted run, `review_complete_drive_run.py`'s with `R5d` open and a docs tree,
whose docs commits are real git commits of the paths, and under the subject,
`commit-on-branch.sh` gives them.

`ReviewDocsRun` is `ReviewCompleteRun` with `r5s_open`, so `R5s`, `R5o`, `R5c` and `R5` are open,
round 2 is active and `RG` is `[x]`. `gates_open` leaves `RG` open too; the launcher has one gate
round to give, and it passes.
- The run copy's committed configuration has `phases.docs` on and `docs.root` at `docs`. The
  ledger of every `plant_round` says `docs=true` on its `- phases:` line. With `docs` false the
  phase is off in both and `R5d` is `[-]`. `switch_docs` commits the configuration alone.
- `main` holds `BASE_DOCUMENTS`, and `docs/INDEX.md` with `index`, and is merged into the branch, so
  no document is a change of the branch.
- `earlier` are the sections the target list holds before this round's, and `own` is round 2's. Each
  is committed in turn, after a commit of `src/survey_<k>.py`, the `k`th section's `surveyed`
  commit. `surveyed` is those commits' ids in that order and `planted_list` the list's text, `""`
  with no section.
- `docs_drive` runs one drive and returns its `DocsDrive`. `writer` is the `docs-writer`'s script,
  the survey's sessions and the documents' in one order, `reviewer` the `docs-reviewer`'s and
  `statistics` the `statistics-plan-writer`'s, as `fake_planning_agent.py`'s entries. A docs session
  with no entry left gives an answer its schema refuses, so a case scripts every one.
- A commit is named by its artifact kind, or by its kind and the call's `--entry`, as
  `ledger-flip R5d`. The wrapper counts the calls of each name within one drive, from 1, a second
  try included. `refuse` gives, by name, the calls to refuse, by number or `From` one on: each
  stages its paths, ticks nothing and exits `1`. `stop_after` writes the run's `STOP` file once that
  call's commit landed. None of these outlives its drive.
- `killed_docs_drive` runs one drive as a process of its own and ends it with `SIGKILL` at a `Cut`,
  or at a `Kill`: before the call stages or ticks anything, or, with `landed`, once its commit
  landed and before the driver reads the answer.
- `docs-document` commits its first `--path`, the document, with the list and every other `--path`
  that exists, under `ucl_document_subject`'s subject. One that is no regular file is refused.
- `reset_copy` is the stall watchdog's reset, `harness-run-lib.sh` → `hr_run_reset_var`: a tracked
  file goes back to `HEAD`'s, an untracked one stays. `fresh_checkout` leaves the run copy as a new
  checkout of its branch: every untracked and ignored file is gone too, but with `keep_walk` the
  saved walks and the progress record stay, as a GitHub job's restore brings them back.
- A round 3 is planted after a drive by `plant_round(number=3)` and `tick("RG")`.
- `leaving` is an agent's entry whose session also writes `files`, a signal file included.

Deliberately not covered:
- The real wrapper's path, link and branch checks, its ref-lock exit and its push: the `cli`
  suite's.
- A path another call left staged: the shipped wrapper leaves it staged, this one unstages it, as
  `review_digest_drive_run.py` states.
- A GitHub job's restore of anything but the walks and the progress record.
"""

import contextlib
import json
import shlex
import shutil
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest

from docs_drive_run import BASE_DOCUMENTS, BASE_INDEX, ROUND_2, section_list, survey_section
from fix_item_drive_run import Fix
from fix_plan_drive_run import LEDGER, Commit, Cut, Drive, Session
from observed_run import PlantedCheck
from review_complete_drive_run import PLANTED_SUMMARY, ReviewCompleteRun
from review_statistics_drive_run import written
from round_fixtures import commit, git

DOCS_WRITER: Final = "docs-writer"
DOCS_REVIEWER: Final = "docs-reviewer"
LIST: Final = "state/docs_catalog/feat_x_doc_targets.md"
REGISTER: Final = "state/docs_catalog/needs_review.md"
STOP: Final = "state/STOP"
UPDATED_STATISTICS: Final = "# Branch statistics\n\nstatus: post-user-review\n"
_CONFIG: Final = "devscene.config.json"
_WALKS: Final = "state/.flow_walker_state"
_NO_LAST_CALL: Final = 1_000_000
# `killed_drive` needs a place to end at; no session has this agent, so the wrapper ends the drive.
_NO_CUT: Final = Cut("no-agent")

_PATHS_ANCHOR: Final = 'paths=(${UCL_PATHS[@]+"${UCL_PATHS[@]}"} ${given[@]+"${given[@]}"})\n'
_ANSWER_ANCHOR: Final = 'printf \'commit_sha: %s\\nsubject: %s\\n\' "$sha" "$UCL_SUBJECT"\n'
_BEFORE_STAGING: Final = (
    'action=""\n'
    'for name in "$kind" ${entry:+"$kind $entry"}; do\n'
    '  echo call >>"$actions/$name.calls"\n'
    '  nth="$(grep -c . "$actions/$name.calls")"\n'
    "  while read -r first last word call; do\n"
    '    if [ "$call" = "$name" ] && [ "$nth" -ge "$first" ] && [ "$nth" -le "$last" ]; then\n'
    '      action="$word"\n'
    "    fi\n"
    '  done <"$actions/planned"\n'
    "done\n"
    'if [ "$action" = kill-before ]; then kill -9 "$PPID"; exit 1; fi\n'
    'if [ "$kind" = docs-document ]; then\n'
    '  document="${given[0]-}"\n'
    '  if [ ! -f "$document" ] || [ -L "$document" ]; then\n'
    "    refuse \"refusing to commit: --path '$document' is not a regular file\"\n"
    "  fi\n"
    '  word=new; if git cat-file -e "HEAD:$document" 2>/dev/null; then word=update; fi\n'
    '  ucl_document_subject "$word" "$document" "$document" || refuse "no document title"\n'
    "fi\n"
    'if [ "$action" = refuse ]; then\n'
    '  for path in "${paths[@]}"; do\n'
    '    if [ -e "$path" ] || [ -n "$(git ls-files -- "$path")" ]; then\n'
    '      git add -A -- "$path" || refuse "git add failed"\n'
    "    fi\n"
    "  done\n"
    '  refuse "this commit is refused"\n'
    "fi\n"
)
_AFTER_LANDING: Final = (
    f'if [ "$action" = stop ]; then : >{STOP}; fi\n'
    'if [ "$action" = kill-after ]; then kill -9 "$PPID"; exit 1; fi\n'
)


@dataclass(frozen=True)
class PlantedSection:
    """`run` is `task`, `ROUND_1` or `ROUND_2`; each entry is its mark and its text, as
    `docs_drive_run.py` → `survey_section` takes them. `by_terminal_session` gives the section the
    looser layout an agent may leave."""

    run: str
    entries: tuple[tuple[str, str], ...]
    by_terminal_session: bool = False


@dataclass(frozen=True)
class From:
    """Every call from the `first`-th on."""

    first: int


@dataclass(frozen=True)
class CommitCall:
    name: str
    nth: int = 1


@dataclass(frozen=True)
class Kill:
    name: str
    nth: int = 1
    landed: bool = False


@dataclass(frozen=True)
class DocsDrive:
    """`answer` is the exit status, stdout and stderr; `commits` is oldest first; `calls` is each
    wrapper call's arguments after `--repo <copy>`; `log` is the lines the drive added."""

    answer: tuple[int, str, str]
    sessions: tuple[Session, ...]
    commits: tuple[Commit, ...]
    calls: tuple[str, ...]
    log: tuple[str, ...]

    def agents(self) -> list[str]:
        return [session.agent for session in self.sessions]

    def prompts(self, *agents: str) -> list[str]:
        return [session.prompt for session in self.sessions if session.agent in agents]

    def subjects(self) -> list[str]:
        return [landed.subject for landed in self.commits]

    def landed(self) -> list[tuple[str, tuple[str, ...]]]:
        return [(landed.subject, landed.files) for landed in self.commits]

    def lines(self, prefix: str) -> list[str]:
        return [line for line in self.log if line.startswith(prefix)]


# --- the agents' scripts and the expected texts -------------------------------------------------


def review_file(slug: str, n: int = 0) -> str:
    return f"state/docs_catalog/reviews/{slug}/review_{n}.md"


def reviews(
    slug: str,
    n: int = 0,
    *,
    outcome: str = "PASS",
    summary: str = "accurate",
    missed: Sequence[str] = (),
) -> dict[str, object]:
    findings = review_file(slug, n)
    document: dict[str, object] = {
        "outcome": outcome,
        "findings_file": findings,
        "summary": summary,
    }
    if missed:
        document["missed_docs"] = list(missed)
    return {"return": document, "writes": {findings: f"verdict: {outcome}\n{summary}\n"}}


def leaving(entry: Mapping[str, object], files: Mapping[str, str]) -> dict[str, object]:
    written_already = entry.get("writes")
    held = written_already if isinstance(written_already, dict) else {}
    return {**entry, "writes": {**held, **files}}


def moved(text: str, run: str = ROUND_2) -> tuple[str, str]:
    """An earlier section's entry once `run` took its target over."""
    return "-", f"{text}  - cause: moved to {run}\n"


def as_a_terminal_session_writes(text: str) -> str:
    """Blank lines round the entries, and a space after an empty `hints:`."""
    return text.replace("- result: targets\n", "- result: targets\n\n").replace(
        "  - hints:\n", "  - hints: \n"
    )


_EXCLUDED: Final = "':(top,exclude)state/*feat_x*' ':(top,exclude)state/docs_catalog/reviews/*'"


def since_commands(since: str, end: str) -> tuple[str, str]:
    commits = f"{since}..{end} --not main -- {_EXCLUDED}"
    return (
        f"git log -c --name-only --no-renames --format= {commits}",
        f"git log -c -p --format=%h {commits}",
    )


def whole_branch_commands(end: str) -> tuple[str, str]:
    commits = f"main...{end} -- {_EXCLUDED}"
    return f"git diff --name-only --no-renames {commits}", f"git diff {commits}"


# --- the run ------------------------------------------------------------------------------------


class ReviewDocsRun(ReviewCompleteRun):
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        docs: bool = True,
        gates_open: bool = False,
        index: bool = False,
        earlier: Sequence[PlantedSection] = (),
        own: PlantedSection | None = None,
        summary: str | None = PLANTED_SUMMARY,
        checks: Sequence[PlantedCheck] = (),
    ) -> None:
        self._docs = docs
        self._docs_writer: Sequence[Mapping[str, object]] = ()
        self._docs_reviewer: Sequence[Mapping[str, object]] = ()
        super().__init__(tmp_path, monkeypatch, r5s_open=True, summary=summary, checks=checks)
        self._actions = self._records / "docs-actions"
        self._plan_actions(())
        self._extend_wrapper()
        self._plant_documents(index=index)
        self.switch_docs(docs)
        if docs:
            self._reopen("- [-] R5d.")
        if gates_open:
            self._reopen("- [x] RG.")
        self.surveyed: tuple[str, ...] = ()
        self.planted_list = ""
        self._plant_sections([*earlier, *([] if own is None else [own])])

    # --- planting -------------------------------------------------------------------------------

    def plant_round(
        self,
        *fixes: Fix,
        number: int = 1,
        test_fixes: Sequence[str] = (),
        gate_round: int = 1,
        docs_mark: str = " ",
        observations_mark: str = " ",
        digest_mark: str = " ",
        complete_mark: str = " ",
    ) -> None:
        super().plant_round(
            *fixes,
            number=number,
            test_fixes=test_fixes,
            gate_round=gate_round,
            docs_mark=docs_mark,
            observations_mark=observations_mark,
            digest_mark=digest_mark,
            complete_mark=complete_mark,
        )
        # While `_deferred`, the parent plants nothing.
        if self._docs and not self._deferred:
            self._edit_ledger(", docs=false\n", ", docs=true\n")

    def land(self, files: Mapping[str, str | bytes], message: str) -> None:
        """Each text at its path in the run copy, in one commit."""
        for relative, content in files.items():
            path = self.copy / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        commit(self.copy, [self.copy / relative for relative in files], message)

    def switch_docs(self, on: bool) -> None:
        config = json.loads(self.read(_CONFIG))
        config["phases"]["docs"] = on
        config["docs"] = {"root": "docs"}
        self.land({_CONFIG: json.dumps(config)}, f"switch docs {'on' if on else 'off'}")

    # --- driving --------------------------------------------------------------------------------

    def docs_drive(
        self,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        reviewer: Sequence[Mapping[str, object]] = (),
        statistics: Sequence[Mapping[str, object]] | None = None,
        refuse: Mapping[str, Sequence[int] | From] | None = None,
        stop_after: CommitCall | None = None,
    ) -> DocsDrive:
        planned = _refusals(refuse or {})
        if stop_after is not None:
            planned.append((stop_after.nth, stop_after.nth, "stop", stop_after.name))
        self._docs_writer, self._docs_reviewer = writer, reviewer
        with self._planned(planned):
            drive = self.statistics_drive(
                writer=[written(UPDATED_STATISTICS)] if statistics is None else statistics
            )
        return DocsDrive(
            answer=drive.drive.answer,
            sessions=drive.drive.sessions,
            commits=drive.drive.commits,
            calls=drive.calls,
            log=drive.log,
        )

    def killed_docs_drive(
        self,
        at: Cut | Kill,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        reviewer: Sequence[Mapping[str, object]] = (),
        refuse: Mapping[str, Sequence[int] | From] | None = None,
    ) -> DocsDrive:
        planned = _refusals(refuse or {})
        if isinstance(at, Kill):
            word = "kill-after" if at.landed else "kill-before"
            planned.append((at.nth, at.nth, word, at.name))
        self._docs_writer, self._docs_reviewer = writer, reviewer
        self._statistics_writer = [written(UPDATED_STATISTICS)]
        called, logged = len(self._wrapper_calls()), len(self._log_lines())
        with self._planned(planned):
            drive: Drive = self.killed_drive(at if isinstance(at, Cut) else _NO_CUT)
        return DocsDrive(
            answer=drive.answer,
            sessions=drive.sessions,
            commits=drive.commits,
            calls=tuple(self._wrapper_calls()[called:]),
            log=tuple(self._log_lines()[logged:]),
        )

    # --- between two drives ---------------------------------------------------------------------

    def reset_copy(self) -> None:
        git(self.copy, "read-tree", "--reset", "-u", "HEAD")

    def fresh_checkout(self, *, keep_walk: bool = False) -> None:
        git(self.copy, "reset", "-q", "--hard", "HEAD")
        git(self.copy, "clean", "-q", "-ffdx", *(("-e", f"/{_WALKS}") if keep_walk else ()))

    # --- reading --------------------------------------------------------------------------------

    def committed(self, relative: str, revision: str = "HEAD") -> str:
        return git(self.copy, "show", f"{revision}:{relative}")

    def modified(self) -> list[str]:
        """The status lines of every tracked file that is not as `HEAD` holds it."""
        return git(self.copy, "status", "--porcelain", "--untracked-files=no").splitlines()

    # --- the parts ------------------------------------------------------------------------------

    def _extend_wrapper(self) -> None:
        wrapper = self._main / "bin" / "commit-artifact.sh"
        text = wrapper.read_text(encoding="utf-8")
        for anchor, added in (
            (_PATHS_ANCHOR, _PATHS_ANCHOR + _BEFORE_STAGING),
            (_ANSWER_ANCHOR, _AFTER_LANDING + _ANSWER_ANCHOR),
        ):
            assert text.count(anchor) == 1, f"fix_plan_drive_run.py no longer has {anchor!r}"
            text = text.replace(anchor, added)
        shebang, _, body = text.partition("\n")
        actions = f"actions={shlex.quote(str(self._actions))}\n"
        wrapper.write_text(f"{shebang}\n{actions}{body}", encoding="utf-8")

    def _plant_documents(self, *, index: bool) -> None:
        documents = {**BASE_DOCUMENTS, **({"docs/INDEX.md": BASE_INDEX} if index else {})}
        git(self.copy, "checkout", "-q", "main")
        self.land(documents, "plant the base documents")
        git(self.copy, "checkout", "-q", "feat_x")
        git(self.copy, "merge", "-q", "--no-ff", "--no-edit", "main")

    def _plant_sections(self, sections: Sequence[PlantedSection]) -> None:
        texts: list[str] = []
        for k, section in enumerate(sections, start=1):
            self.land({f"src/survey_{k}.py": f"survey = {k}\n"}, f"change before survey {k}")
            surveyed = git(self.copy, "rev-parse", "HEAD").strip()
            text = survey_section(section.run, surveyed, *section.entries)
            texts.append(
                as_a_terminal_session_writes(text) if section.by_terminal_session else text
            )
            self.surveyed = (*self.surveyed, surveyed)
            self.planted_list = section_list(*texts)
            self.land({LIST: self.planted_list}, f"plant section {k}")

    def _reopen(self, resolved: str) -> None:
        self._edit_ledger(resolved, f"- [ ]{resolved[5:]}")

    def _edit_ledger(self, old: str, new: str) -> None:
        text = self.read(LEDGER)
        assert text.count(old) == 1, f"the planted ledger has no one {old!r}"
        self.write(LEDGER, text.replace(old, new))
        self.commit(LEDGER)

    def _plan_actions(self, planned: Sequence[tuple[int, int, str, str]]) -> None:
        shutil.rmtree(self._actions, ignore_errors=True)
        self._actions.mkdir()
        lines = "".join(f"{first} {last} {word} {name}\n" for first, last, word, name in planned)
        (self._actions / "planned").write_text(lines, encoding="utf-8")

    @contextlib.contextmanager
    def _planned(self, planned: Sequence[tuple[int, int, str, str]]) -> Iterator[None]:
        self._plan_actions(planned)
        try:
            yield
        finally:
            self._plan_actions(())

    def _plant_cli(
        self,
        folder: Path,
        calls_log: Path,
        returns: Mapping[str, Sequence[Mapping[str, object]]],
        cut: Cut | None,
    ) -> Path:
        scripted = {
            **returns,
            DOCS_WRITER: list(self._docs_writer),
            DOCS_REVIEWER: list(self._docs_reviewer),
        }
        return super()._plant_cli(folder, calls_log, scripted, cut)


def _refusals(refuse: Mapping[str, Sequence[int] | From]) -> list[tuple[int, int, str, str]]:
    planned: list[tuple[int, int, str, str]] = []
    for name, calls in refuse.items():
        if isinstance(calls, From):
            planned.append((calls.first, _NO_LAST_CALL, "refuse", name))
        else:
            planned.extend((n, n, "refuse", name) for n in calls)
    return planned
