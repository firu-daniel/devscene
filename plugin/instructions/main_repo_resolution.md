# Main-checkout resolution — the `<MAIN_REPO>` fallback (canonical, single source of truth)

Load this file only when a bare `printenv DEVSCENE_MAIN_REPO` printed nothing, and resolve `<MAIN_REPO>` by `## The fallback` below.

## Resolved values

| Token | Class | How to resolve it |
|---|---|---|
| `<MAIN_REPO>` | derived at runtime | The main checkout's absolute path — what this file resolves, by `## The fallback`. |
| `<copy>` | derived at runtime | The root of the checkout you are running in, taken at step F1. |
| `<candidate>` | derived at runtime | The directory the alternates file names, taken at step F3. |

## The fallback

Run every command **bare and literal**: no substitution, no variable, no pipe, no wrapping command. The only commands are `git rev-parse --show-toplevel`, `git rev-parse --abbrev-ref HEAD` and `git worktree list --porcelain`, each run in the checkout you are in; read every file with the `Read` tool, never with a shell command.

**Reading a file.** A `Read` answer that the file does not exist means the file is absent, and so does an `ENOTDIR` / "not a directory" answer. A file the `Read` tool cannot read for any other reason — refused, denied, a directory, any other error — is a stop, never an absence.

**Comparing.** Every comparison below is a literal string comparison of the paths as written. A spelling mismatch stops you.

**The stop.** Write one sentence beginning exactly `cannot resolve the main checkout — `, naming the step that failed and the path it read: `cannot resolve the main checkout — F<n> failed reading <path>: <what it could not establish>.` Then do nothing that needs `<MAIN_REPO>`, and **never** use `<copy>` in its place.

1. **F1.** Run `git rev-parse --show-toplevel`; its output is `<copy>`. No output, or an error: stop.
2. **F2.** `Read` `<copy>/.git/objects/info/alternates`. If it does not exist, this is not a clone: `<MAIN_REPO>` is the first `worktree ` line of a bare `git worktree list --porcelain`, with the `worktree ` prefix removed — the checkout itself in a main checkout or an ordinary repository, and its main checkout in a linked worktree. You are done. If it exists, continue at F3.
3. **F3.** The alternates file holds exactly one line, and that line is an absolute path ending in `/.git/objects`. Anything else: stop. `<candidate>` is that line with `/.git/objects` removed.
4. **F4.** `<candidate>` is not `<copy>`: equal strings stop. `Read` `<candidate>/.git/HEAD`; it must read. `Read` `<candidate>/.git/commondir`; only a "does not exist" answer passes.
5. **F5.** Run `git rev-parse --abbrev-ref HEAD`; its output is `<branch>`. An output of `HEAD` is a detached HEAD: stop.
6. **F6.** `Read` `<candidate>/devscene.config.json`. Take `stateDir` from it, default `devscene`, with any trailing `/` removed, and `projectName`, default the last path segment of `<candidate>`. A config that does not exist takes both defaults. `Read` the registry, `<candidate>/<stateDir value>/autonomous_logs/registry.json`. Its `.runs` object must hold a `<branch>` entry whose `copy_kind` is `clone` and whose `worktree` is `<copy>`. Anything else: stop.
7. **F7.** Build `<parent of candidate>/<projectName>-<branch>`, with every `/` in `<branch>` turned into `-` and `<parent of candidate>` being `<candidate>` with its last path segment removed. It must equal `<copy>`. Anything else: stop.
8. **F8.** Every check held: `<MAIN_REPO>` is `<candidate>`.

## Who may cite this