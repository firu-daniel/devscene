### 1. The engine session's undo opens committed ticks whose box line its listing pattern does not match

**File:** `plugin/instructions/prompt_injection_screen.md` → `## The steps`, step 4, at `an entry whose box line does not have the shape the call prints included`, with the listing call `git show HEAD:<checklist> | grep -oE '^[[:space:]]*- \[x\] .[A-Za-z0-9._-]+. · [a-z]+ · [A-Za-z0-9._/-]+[[:space:]]*$'` and step 0's sentence on `step 4's listing call`
**Class:** Wrong behaviour
**Failure:** If the docs engine session runs step 4 on a modified checklist whose `HEAD` holds `` - [x] `spaced` · feature · Product Docs/features/spaced.md ``, then it changes that committed tick back to `[ ]`, commits the checklist, and the docs loop writes and commits the finished document a second time.

**Problem.** Step 4 now has the `docs` engine undo every tick that no commit holds, before it commits an edited checklist. It learns the ticks at `HEAD` from one filtered call, whose pattern admits only the characters `A-Za-z0-9._-` in the slug and `A-Za-z0-9._/-` in the path. The last bullet then opens every ticked entry with no printed line, and says outright that this includes an entry whose box line does not have that shape. Such a tick may well be committed, so the act does the opposite of its own heading, *"first undo every tick no commit holds"*.

**Why it is reachable.**

- Nothing restricts a slug or a path to those characters. `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Checklist entry format (parse contract)` states no character set. `docs.root` in `schemas/devscene.config.schema.json` is any non-empty string, so a root such as `Product Docs` puts a blank in the path of every entry. A path such as `docs/[id].md` and a slug such as `c++-guide` fail the pattern too.
- The step runs in every docs session the driver did not start, so with `execution.scriptDrivenPlanning` off, on every launch, a resume included (`plugin/commands/branch-start-docs-autonomous.md` → **Prompt-injection screen**).
- Any tracked change to the checklist triggers it: a person's edit to one open entry, or the tick a killed session left. With a blank in `docs.root`, one such change opens every finished entry of the run.

**Why it is wrong.** The task prompt requires that *"With `execution.scriptDrivenPlanning` off, an engine session runs the whole docs catalog run as it does today."* On `origin/dev`, step 4 commits the edit and leaves every committed tick alone. The driver's own undo also keeps these ticks: `devscene-flow-host/src/devscene_flow_host/host/catalog_ticks.py` → `_uncommitted_ticks` matches by digest or by slug and path, with no limit on characters. The plan chose the narrow pattern so that text at `HEAD` that the screen refused is never printed. That aim is right and the fix keeps it; opening committed ticks is not needed for it.

**Proof.** A probe, `bash scripts/scratch-run.sh harness-runs/scratch/<file>.py`, committed a checklist to a throwaway repository with four ticked entries (`plain`, `docs/plain.md`; `spaced`, `Product Docs/features/spaced.md`; `c++-guide`, `docs/cpp.md`; `route`, `docs/[id].md`), then ticked a fifth on disk only:

| Call | Exit | Ticks printed |
|---|---|---|
| Step 4's listing call | 0 | `plain` alone, so the other three committed ticks are opened |
| The second call of the fix below | 0 | all four committed ticks, and not the uncommitted one |
| The second call, after the `spaced` path was changed on disk | 0 | the other three; the text only `HEAD` holds is not printed |

That the session then rewrites the opened entries was read, not run: `docs_orchestration_instructions_autonomous.md` → `## Resume` goes to the first `[ ]` entry.

**Fix.** In `plugin/instructions/prompt_injection_screen.md`, add a second listing call for the box lines the first pattern does not match. It prints only lines that the checklist on disk, already held `SAFE`, also holds, so no refused text can appear.

1. In step 0, replace *"and for any outcome of step 4's listing call other than its documented ones"* with *"and for any outcome of either of step 4's listing calls other than its documented ones"*. The rest of the sentence stays.

2. In step 4, replace *"no `git show` of it without this filter"* with *"no `git show` of it without the filter of this call or of the second call below"*.

3. Replace the bullet *"Exit 1 with no output at all: no entry is ticked at `HEAD`. This is not a failure; change every `[x]` on disk back to `[ ]`."* with:

   ```
     - Exit 1 with no output at all: no entry of that shape is ticked at `HEAD`. This is not a failure.
   ```

4. Replace the bullet that opens *"Change each entry that is `[x]` on disk but has no printed line"* with these two, the fenced call indented as the first one is:

   ````
   - When an entry is `[x]` on disk and its box line does not have the shape that call prints, also run this one call. It prints the ticked lines at `HEAD` that the screened checklist on disk holds too, and its outcomes read as the first call's do:

     ```
     git show HEAD:<checklist> | grep -xFf <checklist> | grep -E '^[[:space:]]*- \[x\] '
     ```

   - Change each entry that is `[x]` on disk back to `[ ]` when neither call printed its tick: the first call by a line with its slug and output path, the second by a line equal to its box line. Each printed line keeps at most one entry ticked, and a line both calls printed counts once. Change nothing but the box: a person's other edits stay.
   ````

Leave the first call as it is: it keeps a committed tick whose box line was edited in its type or its blanks, which the second call does not print. `git show` and `grep` are both in the `allow` list of `cli/templates/claude/settings.autonomous.json`, so no profile change is needed. Keep every step's number, because code cites them.
