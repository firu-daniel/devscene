# Dispatch discipline — what an orchestrator may and may not add to a dispatch prompt

## Resolved values

The tokens below resolve from the adopting repository's `devscene.config.json`, except `<MAIN_REPO>` and `<repo_root>`, which are derived at runtime.

| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory the wrapper scripts live in. Invoke `commit-on-branch.sh` under `<MAIN_REPO>`, never repo-relative. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<repo_root>` | derived at runtime | The run-copy root, from your flow's `<repo_root>` binding; `$REPO_ROOT` holds the same value. In the commit command, spell it as a literal absolute path, never through a substitution or a variable. |

---
This file governs what you add to a sub-agent's prompt beyond the block its governing instruction defines.

**Placeholder resolution.** `<branch>` resolves from your flow's own entry core `## Setup`, and `$REPO_ROOT` from that flow's `<repo_root>` binding, never from the file that cites this one. If either is unresolved, read that `## Setup` first. Where your entry core states no path anchor, take `$REPO_ROOT` from a bare `git rev-parse --show-toplevel`.

## Knowledge, not conclusions — the boundary

Ask one question of every sentence you are about to add to a dispatch prompt: **does the addition change what the agent *knows*, or what it *concludes*?**

**Knowledge — permitted.** Facts the receiving agent cannot obtain from any file it reads: a path correction, which sibling unit owns a site two units both touch, a constraint stated in an artifact outside its read set. Pass them only in the shape `## The sanctioned form` below defines.

Never pass the checkout root, or a rule about repo-relative paths: the agent derives both.

**Conclusions — barred.** Four kinds:

- **Attention-steering** — what to suspect, where to look, what to expect to find.
- **Verdict or severity calibration** — what should count as Must Fix, when to stop failing, what a further round is worth.
- **Scope narrowing** — what not to check, what not to re-run, which class of finding to pass over.
- **Output calibration** — what the output should look like relative to other units: its length, its section count, its shape "in keeping with" what already landed.

### What a dispatch prompt is

Do NOT add stylistic or consistency directives to a dispatch prompt. A dispatch prompt is exactly the block its governing instruction defines and nothing more:

- **A unit-loop dispatch** — the shape `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop` defines for the row you are running: step 3's prompt plus that row's `Implementer prompt extras` for the implementer, `### Per-unit review step`'s fenced block for the reviewer.
- **A phase a core declares** — the fenced block in that phase's own section of that core.
- **A phase a fork's override adds** — the step spec of the module the override points at.

You may add a **bare pointer**, `apply <file> → <section>`, to a rule in a file the agent already reads. Never restate, paraphrase or summarise that rule, quote a threshold out of it, or add emphasis to it.

If a convention must hold across units, dispatch an implementer to put it in the per-task / per-finding detail file, never in your prompt.

## The three measured cases — each decidable under this rule

- **The branch edits the instructions you obey.** Pass that fact. Never pass a list of flaw classes with it, or a claim that more flaws exist.
- **Grading.** Point at `${CLAUDE_PLUGIN_ROOT}/instructions/finding_grades.md` bare. Never put its thresholds in your own words, quote or adjust one, or add an "only".
- **A gate already ran.** Pass which gate ran, at which commit, with which result. Never pass an instruction not to re-check, even near the dispatch cap.

## The sanctioned form — the `context_notes:` line

Pass permitted knowledge as one optional trailing `context_notes:` line, below every field the dispatch block defines. It is allowed on any dispatch, in any flow.

- Write one fact per line, each ending with its source: a path, a commit sha or a finding id.
- Put nothing else on it. A conclusion written there is still barred.
- Leave it out entirely when you have no fact to pass.

## The receiving side — the roster that carries the backstop

A return from one of these agents may carry a `## Unsolicited dispatch guidance` section: write it into the record, as `## The entry format` states.

- `architecture-reviewer`
- `branch-reviewer`
- `business-parity-reviewer`
- `docs-reviewer`
- `layer-reviewer`
- `qa-tester`
- `review-plan-reviewer`
- `skeptic-reviewer`
- `task-plan-reviewer`
- `ui-tests-plan-reviewer`

## The record — where an addition is written

The record is `<state_dir>/dispatch_additions/<branch>.md` — **one file per branch, never shared.**

**Write mechanics — absolute write, repo-relative commit.** Create or append with the file tool at the absolute path `$REPO_ROOT/<state_dir>/dispatch_additions/<branch>.md`: a bare `<state_dir>/…` path resolves against the main checkout and puts the file on that checkout's branch. The commit wrapper stages the repo-relative path itself.

## The entry format

Write one block per dispatch that carried an addition, and one per dispatch whose return carried a `## Unsolicited dispatch guidance` section — never one per phase, never one summary per run. Take the block's key from the dispatch, always with the agent name and the iteration in it:

- **The flow's heartbeat names the agent and the iteration** — the key is that heartbeat line: `[<phase> · <unit> · <layer-or-step> · iter <i>] → <agent_name>  (#<total_dispatches>)`.
- **The heartbeat lacks the agent or the iteration** — the key is `<heartbeat> → <agent_name> (iter <i>)`. Extend it in the block only, never in the heartbeat the flow prints.
- **The flow prints no heartbeat** — the key is the flow's own step number, the agent name and that step's iteration counter.

```markdown
## <dispatch key>
- **added:** `context_notes:` — or `outside the sanctioned form`, which is itself the disclosure of a violation
- **verbatim:** the exact text you passed beyond the block the governing instruction defines
- **why the agent could not derive it:** the artifact the fact is absent from
- **reported back by the agent:** the receiving agent's own `## Unsolicited dispatch guidance` section, copied verbatim (omit this line entirely when the return carried none)
```

**A returned report forces a block, whatever you believe you added.** Copy the agent's section verbatim on the `reported back by the agent:` line. Set `added:` to `outside the sanctioned form`, or to `nothing — reported by the agent` where you hold the prompt was clean; in that second case write `n/a` on the `why the agent could not derive it:` line.

**`verbatim:` is a quotation.** Never paraphrase what you added.

## Write point — once per phase, never per dispatch

- **Write once at the end of each phase that owes a block**, before the flow leaves that phase and before any durable phase-completion marker its fork records for it.
- **The fixes of a task run typed in a terminal write once per failed round of interactive tests**: after the round's last fix, before the session issues the flow host's command. Add each round's blocks to the same record.
- **A flow with no phases writes once, at its terminal point**: a planning loop at its `## Convergence`, before the hand-off.
- **A phase that owes no block writes nothing** — no empty block, no empty commit, no note.
- **Resume safety.** Read the existing file before appending and skip any block whose `## <dispatch key>` is already present. Never rewrite, re-label or reorder a block that is already there.

## Commit mechanics

Commit through the main checkout's copy of the wrapper. The call stages `<state_dir>/dispatch_additions/<branch>.md` and writes the subject `chore: Log dispatch additions for <branch>`, so name neither. In a flow that pushes its commits:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact dispatch-additions --push
```

In a flow that pushes none:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact dispatch-additions
```

Spell every token as the literal text it resolves to, with no `$` anywhere in the command, and make the call the only command in its Bash call.

The call prints its return block, or one `error: <line>` with exit 1 (a refusal or a git failure), 2 (protected branch), 3 (nothing to commit) or 4 (the branch moved or its ref could not be locked, and nothing was committed).

- **Exit 3 is normal for a re-entry that appended nothing.** It is not an error; do not retry it.
- **An exit 1, 2 or 4 on a write to an already-tracked record leaves the tracked tree dirty.** Revert the block you just added with the file tool, restoring the file to its committed content: `git restore` and `git checkout` are refused. On a first write the file is untracked and there is nothing to revert. Either way, report the exit code where `## The disclosure line` says.

## Push

Use the form with `--push` in a flow that pushes its commits, and the form without it in a flow that does not. Issue no separate push.

## Best-effort — never a gate

Log any failure at this step — a write error, a wrapper refusal, a push that did not land — and proceed unchanged: it never blocks "branch ready for review" and is never a stop condition. Still revert a dirty tree as `## Commit mechanics` states.

## The disclosure line

Always print one of these two lines in the flow's Done summary or hand-off:

`📌 Dispatch additions: <N> recorded → <state_dir>/dispatch_additions/<branch>.md`

or, when this session added nothing to any dispatch prompt **and no return carried a `## Unsolicited dispatch guidance` section**:

`📌 Dispatch additions: none`

`<N>` is the number of blocks this session wrote: never an estimate, and never counting a block an earlier session or round wrote or one you reverted. Where the commit did not land, say so on the same line with the wrapper's exit code.
