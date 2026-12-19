### Task 7 — Bring the supervised QA file's server, dispatch and result steps to the bar

**Goal:** Leave each step of the test session as instructions, and cut the comparisons with the automatic phase.

**Depends on:** Task 6, which edited the first half of the file. It already says that this session never fixes, commits, edits the plan or ticks a test.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**.

**Literals that stay byte-identical:** every heading; the fenced dispatch block; `That file holds the rules`, which `conventions-writer.md` quotes; `Never read them, check for them or pass them`, which the header of `plugin/hooks/allow-qa-credentials-read.sh` quotes; `QA dev server failed to start`; the citation of `review_files.md` → `## The saving rule`; `## Phase 2 Readiness — Ordered Fix List`.

### Targets

- `plugin/instructions/qa_test_instructions.md`, `### 2.` to `### 5.`
- `plugin/instructions/plan_orchestration_instructions_core.md`, `### E.0` only, for the three shared sentences below

**Work:**

- [ ] **Three shared sentences, in both files.** In the readiness poll: ``If that PID is gone, take step 2's retry path instead of recording `base_url`.`` In the teardown: ``**Always pass `<qa_port>`.**``, without the clause on a portless call, and cut `The script is a no-op if nothing is listening.`
- [ ] **`### 2.`** Keep every command, exit and retry rule. In the first paragraph keep the pointer to the paragraph in E.0 on the plugin root. Cut `Follow the **Phase E.0 convention** verbatim — do not invent a different mechanism`. In the last paragraph keep when the server is torn down, that a `blocked` test is no halt, and that this session never picks, reserves or releases an account. Cut the reason.
- [ ] **`### 3.`**
  - The round: keep the `ls` command with both names, the two cases and the next free number. Replace the reasons with ``Never write into a folder that exists.`` Keep `iteration = 0` in every round.
  - The loop: keep one dispatch per case in order, the four outcomes, the immediate stop on `blocker` or a third failing return, and going on after `blocked`.
  - Replace the paragraph **No auto-skip on `[x]` here.** with ``**Run a test whose checkbox is `[x]` too.** Run every case of the index, or only the ones the user names.``
  - Replace the parenthesis on saved files with: the qa-tester creates the folder and saves its files, by the cited rule, so do not create it.
  - Test scenarios: name `.claude/qa_test_scenarios.md`, keep the quoted sentence, and keep that gating rules are not worked out here.
- [ ] **`### 4.`** Keep the four arms and what each tells the user. In Round PASS, cut the parenthesis. In Round FAIL, keep that the merged index is built only from the indices the `FAIL` returns name, what it holds, and that finding files are not edited; cut the aside on one list against many, the one on workflow documents and the comparison with the code-review file. Keep the three options for the user. In the last paragraph keep asking the user, or dispatching again with fewer tests, and that only the user starts a new round.
- [ ] **`### 5.`** Keep when to stop the server and the command. Cut the last sentence.

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| The port, start and readiness steps, in both files | An orchestrator that tests against another run's server, or retries a failed build as a taken port. |
| `A start that succeeds on a port other than …` | One that records a port nobody answers on and cannot tell the user why. |
| `Read the log through Bash, never with the file-reading tool` | One whose read of a path outside the checkout is refused. |
| The refused `ps` probe, whole | One that treats an unchecked server as its own. |
| `**Always pass `<qa_port>`.**` | One that stops the user's own dev server. |
| Both names in the `ls` command, with the reason in brackets | One that drops the first name, after which zsh aborts the command when no suffixed folder exists. |
| `Never read them, check for them or pass them`, in both files | One that opens the credentials file to see whether it is there. |
| `That file holds the rules; …` | One that looks for an account in the scenarios file. |
| The `blocked` arm | One that counts a blocked test as a failure, or ends the round on it. |

**Where the cut facts live.**

- That each round has its own folder: `plugin/instructions/plan_orchestration_instructions_core.md` → `#### Notes on the QA-review paths`: *"the round suffix is in the folder name only, never in a file name"*. That a reused folder loses the earlier round's files: nobody needs the reason, because ``Never write into a folder that exists.`` is the whole instruction.
- That the automatic phase skips `[x]`: the same file → `### E.1`: *"**Skip** any test whose readiness entry is already `[x]`"*.
- The file names the tester uses: `plugin/agents/qa-tester.md`: *"per-finding files → `finding_t<T>_<N>.md`"* and *"your per-dispatch index → `qa_review_<iteration>_t<T>.md`"*.
- What a call without a port does: the header of `plugin/scripts/kill-dev-server.sh`: *"a portless call from a QA flow would kill the HUMAN's dev server, never its own"*. That the script is safe with nothing listening: the same header: *"No-op with exit 0 when nothing is listening"*.
- Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'is a no-op if nothing is listening' -e 'a portless call kills' -e "another run's server answered" -- plugin/instructions` prints nothing.
- The port, start, readiness and teardown steps of the two files differ only where they did before: the halt route, the pre-start clause and what follows an unreadable log.
- The dispatch block is unchanged in `git diff HEAD`.
- Each of these has one instruction: an index with every test `[x]`; a round where every test is blocked; a tester that returns `blocker` on its second test; a branch with two earlier rounds; a user who asks to run one test again.

**Deviations from plan:**

- `### 3.` says the folder is bound once, before the round's first dispatch. Without that, `Never write into a folder that exists.` would also refuse the round's second test, whose folder the first test created.
- `### 4.`, Round FAIL now names the server teardown of step 5, as the PASS and `blocker` arms do.
