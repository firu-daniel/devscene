# `plugin` layer conventions

> **Read this when:** you are changing anything under `plugin/` — an agent definition or its return schema, a `/devscene:branch-*`, `/devscene:analyze` or other slash command, an instruction core or fork, a shared instruction module, a guard hook or its shared library, a helper script, a sample fixture, or a flow document. **Skip when:** your change is confined to another layer's path or to the repository root. Either way read `.claude/context/conventions.md` first: this document states only this layer's consequences of its rules.

## What this layer is

`.claude/context/conventions.md` → `## The stack, in the words the rules below use` owns the stack statement, and `## The layers` owns the boundary between the two shipped halves. Two consequences bind every file here:

- **An asset's text is its behaviour.** A heading, a field name, a placeholder spelling and a quoted literal are interface; `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` owns the rename rule that follows.
- **No branch, directory or command name from any one adopter appears as a literal in `plugin/`.** The corpus writes `<state_dir>`, `<scripts_dir>`, `<default_branch>` and their siblings; a guard reads the real values through the shared library (`plugin/hooks/README.md` → *"No branch name is baked into any of these files"*). The schema's own default is not an adopter's value: `plugin/hooks/lib/harness-config-lib.sh` (`hc_protected_patterns`) may fall back to `main`, the `protectedBranches` default.
- **The locator convention, the localization and theming accessors and the storage-key constants are the adopting project's to state**: an asset reads them from that project's conventions documents, as `plugin/agents/ui-tests-plan-reviewer.md` reads *"the surface layer's test-attribute locator convention"*.

## Where a new asset goes

| The new thing is… | It goes in |
|---|---|
| a role the flow dispatches as a sub-agent | `plugin/agents/<name>.md` |
| that agent's return shape | `plugin/schemas/<name>.return.json` |
| a slash command a user types, or a shipped script runs (`read-mention`, by `remote-run.sh`) | `plugin/commands/<slash-command-name>.md` |
| flow prose an agent or command loads | `plugin/instructions/` |
| a `PreToolUse` decision about a tool call | `plugin/hooks/`, registered in `plugin/hooks/hooks.json` |
| code two or more guards need | `plugin/hooks/lib/harness-config-lib.sh` |
| a shell helper an instruction or agent body invokes by path | `plugin/scripts/`, declared in `plugin/scripts/README.md` |
| a worked artifact shape an asset dereferences instead of restating | `plugin/samples/` |
| a statement of the plugin's own loop | `plugin/docs/` |

**A shell wrapper an adopting repository runs is not a plugin asset.** It ships from `cli/templates/scripts/` and is named by its `<scripts_dir>/` destination; only a script resolved from the plugin root belongs in `plugin/scripts/` (`plugin/scripts/README.md` → *"Note the split deliberately"*).

## Naming

- **An agent definition's `name:` is its file basename** (`plugin/agents/branch-reviewer.md` → `name: branch-reviewer`). The file-name patterns are owned by `.claude/CLAUDE.md` → `## File naming conventions`.
- **An instruction family spells its mode-free core `<family>_instructions_core.md` and each fork `<family>_instructions_<mode>.md` beside it** (`plugin/instructions/plan_orchestration_instructions_core.md`, `…_semi_autonomous.md`, `…_autonomous.md`). The `…_autonomous.md` file of the task-plan and of the fix-plan writing family is no fork: it binds nothing and holds the session's part while the flow host drives the run (`docs/instruction-files.md` → `## 2. The mode contract`). A file with no fork and no family drops the `_instructions` infix (`plugin/instructions/unit_loop_core.md`, `plugin/instructions/mode_contract.md`).
- **A supervised item-loop flow carries the family name with no suffix and is not a core** — `plugin/instructions/plan_orchestration_instructions.md` and `plugin/instructions/user_review_fixes_instructions.md`. Never bind either as a core (`plugin/instructions/mode_contract.md` → `## Which files use this`).
- **A sample fixture's per-item files sit in a sibling directory carrying the fixture's stem** (`plugin/samples/sample_story_plan.md` with `plugin/samples/sample_story/task_1_plan.md`).
- **Every slash spelling of a command this plugin ships is `/devscene:<name>`**, in model-read text too; an agent invokes a command through the `Skill` tool as `devscene:<name>` with no slash. Never rename a file under `plugin/commands/` for the prefix (`docs/development.md` → gate 6d).

## Frontmatter

- **An agent definition carries exactly `name`, `description`, `tools` and `model`**, with `model: inherit` and a `tools:` allowlist (`plugin/agents/README.txt`).
- **Never add a `permissions.deny` backstop on the browser namespaces**: the allowlist is the whole mechanism (`plugin/agents/README.txt` → *"NOT by a `permissions.deny` backstop"*).
- **The allowlist is the agent's output surface.** An agent that writes no file carries no `Write` and no `Edit` (`plugin/agents/conventions-reviewer.md` → *"that omission is deliberate: it makes the read-only guarantee tool-level rather than a prose request"*). Widening an allowlist past what its `## Output contract` produces is a finding.
- **An agent that carries `Bash` and searches keeps `Glob` and `Grep` on its `tools:` line** (`plugin/agents/README.txt` → *"Keep both names on the line of an agent that searches"*).
- **`mcp__devscene-docs__search_docs` is granted to every plan writer, every plan reviewer and every end-of-branch reviewer, and to no other agent**; the roster and its re-derivation grep live in `plugin/agents/README.txt` → `The docs-retrieval grant — one roster, one wire`, and a change to it is a change to that list.
- **`description:` states what the agent does, whether it is read-only, who dispatches it, and any phase gate it runs under**, written for selection by a dispatcher (`plugin/agents/docs-reviewer.md`, `plugin/agents/business-parity-reviewer.md`).
- **A command carries `description:`, and `argument-hint:` exactly when its body reads `$ARGUMENTS`**; it declares no `tools:` and no `model:` (`plugin/commands/branch-answer.md`, `plugin/commands/branch-review.md`).
- **`plugin/agents/` and `plugin/commands/` carry `README.txt`, never `README.md`**; every other directory carrying a README carries `README.md` (`docs/development.md` → `## 3. Manifest facts a contributor must not rediscover`).
- **Add only manifest fields the validator recognizes.** The marketplace entry carries no `version`; `plugin/.claude-plugin/plugin.json` is the sole version of record (`docs/development.md` → `## 3. Manifest facts a contributor must not rediscover`).
- **A flow document under `plugin/docs/` carries no frontmatter**, and opens with a `**Who reads this:**` statement (`plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/README.md`).

## The sections an asset carries

- **Every agent, command and instruction file carries a `## Resolved values` table**, declaring each configuration- or runtime-derived token once, ahead of the body; a file with none says so in that section (`plugin/instructions/agent_return_contract.md` → *"This file declares no token"*). A directory README carries none (`plugin/instructions/README.md`). Ordinary path placeholders stay out of the table and are resolved by the body at their point of use.
- **Every agent carries `## Output contract` with a `### Return fields` list that describes its `plugin/schemas/<name>.return.json` field for field**; `.claude/context/conventions.md` → `## What accompanies a new unit of each kind` owns the schema requirement. The contract opens with the sentence every `plugin/agents/*.md` `## Output contract` carries verbatim, *"End your reply with your return object"*.
- **A dispatchable agent also carries `## Invocation contract`. A declared-but-unimplemented variant carries none**, and its `## Output contract` returns only `blocker` (`plugin/agents/qa-tester-mobile-maestro.md`, `plugin/agents/qa-tester-mobile-mcp.md`).
- **An agent that grades Must Fix carries a `### Must Fix triggers` table naming each trigger's class** (`plugin/instructions/finding_grades.md` → `### Checklist triggers`; `plugin/agents/layer-reviewer.md` → `### Must Fix triggers`).
- **An agent a dispatch-discipline-bound caller sends out to grade carries `## Unsolicited dispatch guidance`**; the roster is `plugin/instructions/dispatch_discipline_instructions.md` → `## The receiving side — the roster that carries the backstop`. An agent that produces work rather than grading it carries none, and neither does `conventions-reviewer`.
- **`## Read first` names the inputs an agent loads before acting** (`plugin/agents/layer-implementer.md` → `## Read first`).
- **An agent that cannot read a cited contract, sample or instruction file reports it** in its return object — a `blocker` outcome, or the outcome its schema names for that case — naming the path and the refusal, and produces no artifact (`plugin/agents/README.txt` → *"a `blocker` outcome, or the outcome its schema names for that case"*).
- **A mode fork carries its own statement of what it does not redefine** (`plugin/instructions/task_plan_writing_instructions_semi_autonomous.md` → `## What this fork does NOT redefine`; `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## What this file does NOT redefine`).

## Writing agent prose

- **A rule is a direct instruction.** An agent, command or instruction file carries only what its reader must do, the facts it needs to do that, and every edge case (`plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`).
- **Each rule is stated once.** A block several assets carry is one wording copied byte-for-byte into every copy — the `## Minimal prose — every line carries a rule` section of `plugin/agents/layer-implementer.md`, `plugin/agents/conventions-writer.md`, `plugin/agents/conventions-reviewer.md` and `plugin/commands/analyze.md` is one; where copies differ only in a word, keep that difference and nothing else.
- **Drop rationale the agent does not act on. Keep every edge case** (`plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`).
- **Never paraphrase a wire literal or a cited anchor.** A heading another file cites by `→ ## heading`, a string a script or another agent matches, and every `<placeholder>` are carried byte-for-byte.

## The placeholder vocabulary

- **A placeholder is `<snake_case>` in angle brackets, and its spelling is its identity** — `<state_dir>`, `<repo_root>`, `<layer_path_map>`, `<default_branch>`. The token in the body is the token in the table; there is no second name and no mapping layer.
- **`## Resolved values` is the table `| Token | Class | How to resolve it |`**, and `Class` is `config value`, `derived at runtime` or `conventions document` (`plugin/agents/docs-writer.md`).
- **Mode-contract bindings and path placeholders are two vocabularies.** A binding resolves from the citing flow's fork and an unbound one halts the flow; every other `<…>` name resolves from the flow's own entry core `## Setup`, however many core→core citations deep (`plugin/instructions/mode_contract.md` → `### Bindings vs. path placeholders`). A shared file reached by two cores records per section or per row whose `## Setup` owns its paths (`plugin/instructions/unit_loop_core.md` → `### Placeholder resolution`).
- **A run-artifact path shape is a wire, owned by the file that states it**: `question_<n>.md` / `answer_<n>.md` (`plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)`), `<state_dir>/dispatch_additions/<branch>.md` (`plugin/instructions/dispatch_discipline_instructions.md` → `## The record — where an addition is written`). Changing one is an edit to every reader, inside this tree and outside it.

## Wires: dispatch in, return out

- **Dispatch argument names and return field names are byte-stable** (`plugin/agents/conventions-writer.md` → `## Output contract`, *"Field names byte-stable"*). Decorating, translating or reordering one is the same edit as deleting it.
- **A missing dispatch value is a stop, never a guess**: return a blocker naming it; never widen a scope or substitute an input (`plugin/agents/layer-implementer.md`, `plugin/agents/conventions-writer.md` → `## Invocation contract`).
- **A return is one fenced `json` block holding one object, routed on its `outcome`**, an outcome value being one token a script or graph routes on — `already_passing`, never `already passing` (`plugin/agents/layer-implementer.md` → `### Return fields`). A caller cites a field as `` `<agent>.<field>` `` and reads the return as `plugin/instructions/agent_return_contract.md` → `## Reading a return` states.
- **Narration surfaces are prescribed, and an asset adds none**: the pre-dispatch heartbeat of a core's `## Safety contract — applies before EVERY Agent dispatch`, the Done-summary disclosure line (`plugin/instructions/dispatch_discipline_instructions.md` → `## The disclosure line`), and a guard's single JSON object (`## Guards, the shared library and the helper scripts`).
- **The committed artifact is the source of truth across a session boundary, never the transcript.** An orchestrator's addition to a dispatch prompt is written to its durable record before the phase ends and before any phase-completion marker (`plugin/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`).
- **An orchestrator's addition to a dispatch prompt is knowledge or it is barred.** Facts the receiving agent cannot derive travel on a trailing `context_notes:` line; attention-steering, verdict or severity calibration, scope narrowing and output calibration are refused (`plugin/instructions/dispatch_discipline_instructions.md` → `## Knowledge, not conclusions — the boundary`, `## The sanctioned form`).

## Cores, forks and the single-owner rule

`.claude/context/conventions.md` → `## Shared code, and where it lives` owns the core/fork split. This layer's mechanism is the bindings `plugin/instructions/mode_contract.md` defines, under five numbered rules (`docs/instruction-files.md` → `## 2. The mode contract` is the authoring side of rules 3 to 5):

1. **No defaults** — a core supplies no binding value, a fork binds every binding its core declares, and an unbound binding halts the flow.
2. **Read-order independence** — a fork carries its binding values inline, never by pointer and never in a third file.
3. **Additions stay in the fork** — mint a binding only where the core cannot state the behaviour mode-free, or where the value is a mode-specific literal.
4. **Cores are literal-free** — no reader-naming escalation phrase, no slash-command name, no absolute machine path, no step any mode deletes.
5. **A core may cite another core by reference and never copy it.**

- **A fork never cites another fork for flow-body content** — a phase body, the unit loop or its per-unit review step, a Setup, a safety contract, a stop-condition list. The fork→fork citations kept are enumerated under `docs/instruction-files.md` → `### Sanctioned cross-fork anchors`, and one outside its classes is a Must Fix; that list is closed and its non-fork citers are not, so re-derive the citing set by grep before renaming, relocating or dissolving an anchor.
- **A commit step is `<commit_call>` followed by its `--unit` or `--artifact` arguments**, the prefix a fork binds: the main checkout's `commit-on-branch.sh`, `--repo <repo_root>`, and `--push` in an autonomous fork only (`plugin/instructions/mode_contract.md` → `## Binding vocabulary`, the `<commit_call>` row). A flow file whose family binds `<commit_call>` under `plugin/instructions/mode_contract.md` spells no commit subject. The exception is the docs phase of a user-review round typed in a terminal, whose session commits each document through the wrapper's subject form `<path>... -- <subject>` (`plugin/instructions/docs_phase_instructions.md` → `## Commit mechanics`; `plugin/instructions/commit_calls.md` → `## Commit mechanics (single source of truth)`; `cli/templates/scripts/commit-on-branch.sh` → `Usage`). A docs catalog run's session commits nothing, and the session of a task run typed in a terminal commits only for the interactive tests, the ledger's `E`: the flow host makes every other commit, the closing steps' and the end-of-run fixes' included. In a user-review round typed in a terminal the flow host makes every commit up to the tick of the ledger's `RG`, each fix's, the UI-test plan's and the gates' included, except those of the interactive tests, the tick of `R4` included, which the session makes with those after `RG` (`plugin/instructions/terminal_walk.md` → `## The bounds`).
- **A shared module is pointed at and never restated.** `docs/instruction-files.md` → `## 1. Who cites each shared module` lists the documents that point at it; a new citer joins that list in the same change. An edit that rewords or moves a heading updates every listed document in the same change.

## Registries — a name routed to an implementation

Each is a single list; a new member is added there and nowhere else:

- `plugin/hooks/hooks.json` — every guard, the event names one level down inside a `{"hooks": { … }}` wrapper (`docs/development.md` → `## 3. Manifest facts a contributor must not rediscover`). Each `command` string quotes the token together with the path it prefixes, `bash "${CLAUDE_PLUGIN_ROOT}/hooks/<guard>.sh"` (`plugin/hooks/README.md` → `## Registration, and why it lives here rather than in generated settings`).
- `docs/instruction-files.md` → `### Files that declare bindings` and `### Sanctioned cross-fork anchors`.
- `docs/instruction-files.md` → `## 1. Who cites each shared module`.
- `plugin/instructions/dispatch_discipline_instructions.md` → `## The receiving side — the roster that carries the backstop`.
- `plugin/agents/README.txt` → `The docs-retrieval grant — one roster, one wire`.
- `plugin/scripts/README.md` — the helper scripts an asset may invoke by path.
- `plugin/hooks/README.md` → `## The deny list` — the basenames the script-allowlist guard withholds a permit from.

## Citation

- **Write every reference from one plugin asset to another as `${CLAUDE_PLUGIN_ROOT}/<path>`** — never a relative path, a versioned path or a path into a sibling plugin (`docs/development.md` → `## 2. The one authoring rule that follows`).
- **Except a path a shell body dereferences**: a shell asset resolves a sibling from `${BASH_SOURCE[0]}`, because the runtime does not export the token into the script's environment (`plugin/hooks/README.md` → `## The shared library`). Citing the token as text in a header comment is unaffected: a helper's header cites its invoking instruction file in that form (`plugin/scripts/find-free-port.sh` → the `# Used by` lines).
- **A citation names the file and the heading it takes content from** — `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop`. Carry a cited heading's text byte-identical when its section moves.
- **Anything outside the plugin is cited by its repo-relative path plus, where one exists, a symbol anchor**, never as a `${CLAUDE_PLUGIN_ROOT}` path (`plugin/docs/README.md`; `plugin/commands/analyze.md` → `cli/src/doctor/checks.ts` (`LAYER_PROFILE_CHECK`)).
- **A README in this tree cites repo-relative**, because its commands are run from the checkout root (`plugin/hooks/README.md` → `## Reproducing a decision by hand`; `plugin/agents/README.txt` → `Sample fixture pointers — never rewrite one to make it resolve`).
- **A symbol anchor, a heading or a short quoted substring — never an exact line number, in any shape** (`plugin/agents/conventions-writer.md` → `## House rules`).

## Guards, the shared library and the helper scripts

`.claude/context/conventions.md` → `## Shell assets` owns the shebang and the rule that a sourced library sets no shell options.

- **A guard hook uses `set -u` and never `set -e`, and a configuration it cannot resolve never produces a permit** (`plugin/hooks/README.md` → `## Prerequisites`, `## Fail closed — and what that means for an allow-only guard`).
- **A guard hook takes its payload on stdin and prints at most one JSON object.** An allow-only guard emits `allow` or nothing, and fails closed by emitting nothing. `plugin/hooks/git-commit-branch-guard.sh` may also answer `ask`. Only two guards may answer `deny`: `plugin/hooks/autonomous-protected-branch-guard.sh` under `Bash`, refusing only what it can prove, and `plugin/hooks/git-trust-file-guard.sh` under `Edit|Write|NotebookEdit`, which also refuses a payload it cannot read (`plugin/hooks/README.md`, the guard table's `May emit` column).
- **`plugin/hooks/lib/harness-config-lib.sh` is the only place a shell asset in `plugin/` resolves the repository it judges, loads its `devscene.config.json`, answers whether a branch is protected, or builds its safe-prefix set (`hc_safe_prefixes`)**; a new script under `plugin/` needing any of those answers sources it (`plugin/hooks/lib/harness-config-lib.sh` → `WHO SOURCES THIS, AND HOW`).
- **Source the library by a path computed from `${BASH_SOURCE[0]}`, never by the plugin-root token** (`plugin/hooks/lib/harness-config-lib.sh` → `WHO SOURCES THIS, AND HOW`).

- **Every shell file here opens with a `# <basename> — <what it is and what it decides>` header comment and carries a `REPRO` block** reproducing each of its outcomes by hand (`plugin/hooks/git-commit-branch-guard.sh`, `plugin/scripts/find-free-port.sh`). Per-case refusals and accepted costs go in the header; the directory README carries only the shared contract.
- **A guard's behaviour with no configuration, an unresolvable one and an unparseable payload is written down before it is relied on**, in `plugin/hooks/README.md` → `## Fail closed — and what that means for an allow-only guard` and `## Jurisdiction: no config, no opinion`; the repository a guard judges is resolved from its command per `## Which repository a guard judges`, never from a hardcoded path or an assumed session root.
- **A guard never re-derives a shared answer.** Beyond the monopoly above, the library owns the compound splitter every `Bash` guard calls (`hc_split_command`) and the `hc_piece_is_never_safe` refusal every allow-only guard calls before any other test (`plugin/hooks/README.md` → `## The shared library`). A guard needing a second copy of either grows the library instead.
- **A change to any guard or to the library records its re-measurement in `docs/guard-verification.md`** (`plugin/hooks/README.md`, its closing paragraph).
- **A helper script states its exit-code contract where callers branch on it**, in its `plugin/scripts/README.md` entry (the `reserve-qa-user.sh` and `release-qa-user.sh` entries).

## Sample fixtures

- **The fixtures describe one coherent worked branch.** They cite each other by task number, finding number and quoted title, so a change to a task title, a finding number or a `_(points: …)_` tag is checked against every file that names it (`plugin/samples/README.md`).
- **A pointer is the contract in both directions.** A reference that does not resolve means the fixture is missing: never rewrite, soften or delete the pointer; regenerate the demand and diff it against what ships (`plugin/agents/README.txt` → `Sample fixture pointers — never rewrite one to make it resolve`).

## What accompanies a new unit of each kind

`.claude/context/conventions.md` → `## What accompanies a new unit of each kind` owns the rows for an agent definition and a guard hook. This layer's other kinds:

| New unit | What must land with it |
|---|---|
| A slash command | Its `description:`, an `argument-hint:` where it reads `$ARGUMENTS`, a `## Resolved values` table, a `## Steps` section, and the instruction file it loads. |
| An instruction core | Its `## Resolved values` table, the binding set it declares against `plugin/instructions/mode_contract.md`, its entry in `docs/instruction-files.md` → `### Files that declare bindings`, and freedom from every literal rule 4 of `## Cores, forks and the single-owner rule` bars. |
| A mode fork | Its core named explicitly, an inline value for every binding that core declares, and its `## What this fork does NOT redefine` section. |
| A shared instruction module | Its citer list under `docs/instruction-files.md` → `## 1. Who cites each shared module`, and the pointer at each citing site. |
| A helper script under `plugin/scripts/` | Its header, its `REPRO` block, its exit-code contract, and its entry in `plugin/scripts/README.md`. |
| A sample fixture | Its place in the one worked branch, and at least one asset that dereferences it as `${CLAUDE_PLUGIN_ROOT}/samples/<file>`. |
| A `qa.driver` value | Its own agent file with valid frontmatter, allowlist and return schema, the driver gate in `plugin/agents/qa-tester.md` that returns a blocker naming the configured driver, and the configuration key that selects it. |
| A document under `plugin/docs/` | Its `**Who reads this:**` statement, what it owns, and what it cites rather than restates (`plugin/docs/AUTONOMOUS_FLOW.md`). |

## Verifying a change in this layer

- **The manifest gate is `claude plugin validate --strict plugin`, with the marketplace manifest beside it** (`docs/development.md` → `## 5. Verifying a change`, **Gate 1 — manifests.**). `.claude/context/conventions.md` → `## The testing bar` owns the full bar.
- **A unit that edits a plugin file runs the tree guards its change selects**, through the single-file test command (`plugin/instructions/unit_loop_core.md` → `## The test-run rule`, point 7); `.claude/context/conventions.md` → `## The testing bar` owns the `treeGuards` entry a new one takes.
- **A change to a wire is verified by the grep that re-derives its readers**, not by reading the file changed (`.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent`). Where a shipped re-derivation sweep covers the wire, run it.
- **A shell change is verified by running the file's own `REPRO` block against a throwaway `git init` fixture carrying a `devscene.config.json`**, never against a real checkout (`plugin/hooks/README.md` → `## Reproducing a decision by hand`).
- **A mocking idiom an asset prescribes is aimed at the application under test, never at this tree**: `mcp__playwright__browser_route`, only where the UI-test detail file calls for it and the run grants it (`plugin/agents/qa-tester.md`; `plugin/agents/ui-tests-plan-writer.md`, which tags `request mocking`).

## The commit-message policy

Owned by `.claude/context/conventions.md` → `## Commit-message policy`, including the fixed-form subjects. This layer's consequence: a flow file whose family binds `<commit_call>` reaches a subject only through `<commit_call> --artifact <kind>` or `--unit` (`## Cores, forks and the single-owner rule`), and a file that quotes a fixed subject quotes it byte-for-byte.

## A worked example

The token-declaration form every asset here uses, from `plugin/instructions/mode_contract.md` → `## Resolved values`:

```markdown
| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
```

## Not determined

- Whether a change under `plugin/` owes an automated assertion beyond the tree guards its files select is not stated: `docs/development.md` → `## 5. Verifying a change` gates this tree with the manifest validation, and the remaining checks are grep sweeps and hand-run `REPRO` blocks. What would settle it: a line in that section stating whether a new wire literal carried across plugin files owes a `cli/test/` corpus suite.
- Application-UI conventions — the localization, theming and sizing accessors, the test-attribute locator convention and the shared helper that applies it, the navigation module and its route and screen registries, and the storage-key constants — have no owner in this layer: an asset reads each from the adopting project (`plugin/agents/ui-tests-plan-reviewer.md`; `plugin/hooks/README.md` → *"No branch name is baked into any of these files"*). What would settle them for an adopter is that project's own conventions documents; `.claude/context/conventions.md` → `## Not determined` records that this repository answers none of them.
- Which sections an agent definition owes beyond `## Output contract` is fixed by no source, so `## Resolved values`, `## Invocation contract` and `## Read first` are written above as observed shape, and whether a declared-but-unimplemented variant's omission of `## Invocation contract` is the rule for that class is open (`plugin/agents/README.txt` describes the variants without saying). What would settle both: one line in `plugin/agents/README.txt` stating which sections a definition owes, which are optional, and which set a stub owes.

_Written by `/devscene:analyze` in `existing` mode (merge), from `plugin/`: the manifest, the directory READMEs, agent and command frontmatter and headings, the return schemas, the instruction documents, the hook and helper-script headers, the samples and the flow documents; plus the developer docs and the shared conventions document for vocabulary; edited by hand after the pass, last for who commits the gates of a typed user-review round._
