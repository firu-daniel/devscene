### Task 1 — Read the range since the last docs survey

**Goal:** Let `read_survey_range` read what changed on a branch since an earlier docs survey, with exactly the commands `plugin/instructions/docs_phase_instructions.md` gives the engine session, falling back to the whole branch when that survey's commit is not in the branch's history.

**Where this task stops.** It reads a range between two commits it is given. Which section of the target list names those commits is Task 2's, and choosing a range per run or per document is Task 4's and Task 6's. No caller passes the new argument yet.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/survey_range.py`
- `devscene-flow-host/tests/test_survey_range.py`
- `devscene-flow-host/tests/test_docs_survey_agreement.py`

**Source:** `plugin/instructions/docs_phase_instructions.md` → `## What to survey`, **The since-last-survey pair** (read only; this branch does not change it).

**Work:**

- [ ] `survey_range.py`: add the keyword `since: str | None = None` to `read_survey_range(repo_root, config, branch, *, end=None, since=None)`. The since-last-survey pair is used when `since` is not empty, names a commit git knows, and `git merge-base --is-ancestor <since> <end>` exits `0`. In every other case, `None`, `""`, an unknown commit and one that is not an ancestor, the result is the whole-branch pair, as today, and no error. Resolve `since` to its full commit id through `git rev-parse --verify --quiet` before any other command takes it, because the value comes from a file and must never be read as an option.
- [ ] `survey_range.py`: build the pair with the same base (`origin/<default_branch>`, or `<default_branch>` where git does not know the first) and the same two exclusions:
  - names: `git log -c --name-only --no-renames --format= <since>..<end> --not <base> -- <exclusions>`
  - content: `git log -c -p --format=%h <since>..<end> --not <base> -- <exclusions>`

  `names` is read by the names command with `-z` added, each path once, in the order first seen, and no empty name. Check what `git log -z` prints between commits, and take out any separator that is not part of a path. `names_command` is the command without `-z`. `surveyed` stays the full id of `end`.
- [ ] `survey_range.py` docstring: state both pairs and the fallback, and drop the *"Deliberately not covered"* line on the since-last-survey pair.
- [ ] `test_survey_range.py`: add a case for each of these, expected values as literals:
  - commits after `since` are named, commits up to it are not, and a file changed in two of them is named once;
  - a file that reached the branch only by merging the default branch is not named, while a file changed by hand on the branch is;
  - a merge whose conflict was resolved by hand names the resolved file;
  - nothing changed since gives `()`;
  - `None`, `""`, an unknown id, a value opening with `-` and a commit no longer in the branch's history each give the whole-branch range;
  - the branch's own run artifacts and the docs review files are left out, and a non-ASCII name is read unquoted;
  - with no remote ref, the local default branch is the base.
- [ ] `test_docs_survey_agreement.py`: hold the since-last-survey pair equal to the instructions as the whole-branch pair is held: the two commands under the lead `- **The since-last-survey pair**`, with `<base>` and `<end>` filled, equal `names_command` and `diff_command`. Add a planted case with one changed command and one for a pair with no command. Update the header's rule and its *"Deliberately not covered"* list.

**Verification:**

- `tests/test_survey_range.py` and `tests/test_docs_survey_agreement.py` pass.
- Every existing case of both files still passes unchanged, except the header text: a call without `since` reads what it read before.
