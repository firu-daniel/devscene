### 1. The prompt-injection screen states two of its rules twice

**File:** `plugin/instructions/prompt_injection_screen.md`
- `## Edit and resume` — "- A new answer is screened at the next launch like any other."
- `## No override` — "- An answer to a screen park never lets the run past it."

**Class:** Broken contract
**Failure:** If the session of an unattended engine loads `prompt_injection_screen.md`, then it reads "A new answer is screened at the next launch like any other." and "An answer to a screen park never lets the run past it.", which change nothing it does, because the same file already states both rules.

This branch wrote both sentences (Task 12). Each repeats a rule that stands elsewhere in the file:

- **The new answer.** `## Where and when it runs` says: "Run the screen at **every** launch, a resume included, at the point your engine command names, before anything reads a screened file. The script's `plan` lists the files." A session that runs `plan` at every launch screens a new answer without being told so again.
- **The answer to a screen park.** The line directly above the bullet says: "An unattended run never goes past `UNSAFE`. There is no override answer, marker or dispatch." The bullet after it adds the one further fact, that a parked file stays `UNSAFE` until its bytes change.

`.claude/context/plugin.md` → `## Writing agent prose` says *"Each rule is stated once."* Task 12 names a reader for `## No override`, "A session that takes a "proceed" answer as leave to continue". The two opening sentences already stop that session. The task names no reader for the sentence on a new answer.

**Proof:** `git grep` for both sentences outside `harness-runs/` prints only these two lines, so no other file or test quotes them. The files that cite `## Edit and resume` point at the removed and re-asked answer and at the screen park, which the other bullets keep.

**Fix:** in `plugin/instructions/prompt_injection_screen.md`:

- [ ] In `## Edit and resume`, delete this whole bullet, the last of the section:

  ```markdown
  - A new answer is screened at the next launch like any other.
  ```

- [ ] In `## No override`, delete this whole bullet:

  ```markdown
  - An answer to a screen park never lets the run past it.
  ```

Keep both headings, the other three bullets of `## Edit and resume`, the opening paragraph of `## No override` and its bullet opening "A parked file stays `UNSAFE`". Change nothing else.
