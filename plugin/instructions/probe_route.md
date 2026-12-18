# The probe route

## Resolved values

| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file sits under. Default `devscene/`; no path segment of it begins with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory the outer-loop scripts live in. |

## The route

A probe is one file under `<state_dir>/scratch/`, run with `bash <scripts_dir>/scratch-run.sh <state_dir>/scratch/<name>.<ext>` — one path argument, further arguments forwarded to the file, the interpreter taken from the extension (`.py`, `.js`, `.mjs`, `.cjs`, `.rb`, `.dart`, `.php`; never `.sh`), and any path outside that directory refused.

A probe file never sits in the source tree, only under `<state_dir>/scratch/`: a probe that proves a check becomes a committed test.

**The package-environment form.** Run a `.py` probe that imports a package's declared dependency through the probe form of the wrapper under `<scripts_dir>` that the owning layer's conventions document names, where that wrapper's usage states a probe form taking one file under `<state_dir>/scratch/`. Every other rule in this section holds unchanged. A wrapper's own refusal, such as an unprovisioned environment, is a probe you could not run.

Record the command and what the probe showed, never a pointer to the file: nothing under `<state_dir>/scratch/` is committed. A refusal the tool layer or the sandbox gives a command stays a refusal from inside a probe.

## A reviewer's probe

A reviewer's probe reads and computes; it never writes into the tree under review. You may write your probe file under `<state_dir>/scratch/` even where your definition limits what you write, or has a `PASS` save only the review file. Write no other extra file.

A probe the tool layer moves to the background is not waited on (`${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule` point 6), and a finding resting on it is disclosed under `## A confirmation you did not execute`.

## A confirmation you did not execute

A finding confirmed only by reading — documented behaviour taken on trust, an interpreter not on `PATH`, a probe you could not run — says so in its own entry, naming what was read. An undisclosed one is a false report. Disclosure never changes a grade: the citer's own grading rules alone set severity.
