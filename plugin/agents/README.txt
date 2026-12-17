agents/ — genericized agent definitions
=======================================

This directory holds the harness's agent definitions: the per-layer implementers,
the plan writers and their plan reviewers, the per-unit and end-of-branch code
reviewers, the skeptic, the docs writer and reviewer, the
prompt-injection reviewer that screens each untrusted input file before an
autonomous run acts on it, and the interactive-test (QA) agent. It also holds the
pair the setup command `/devscene:analyze` dispatches — the
conventions writer, which writes one conventions document per dispatch, and the
conventions reviewer, which works on two axes: a document pass, dispatched once
per document, reading that one document and never re-reading it, and a corpus
pass, dispatched at most twice per run, reading the corpus against itself — the
whole set on the first dispatch, a set narrowed to what the first pass's fixes
changed on the second. It returns findings on both axes and emits a verdict on
neither.

The interactive-test agent ships as THREE files keyed by the `qa.driver` config
value, but exposes ONE dispatchable name. Flows dispatch `qa-tester` by name, so a
dispatch always reaches `qa-tester.md` — the `web-playwright` variant, the only one
implemented in this release and the only file in this directory that drives a
browser. It opens with a driver gate: when `qa.driver` is not `web-playwright` it
reads no plan, drives nothing, writes no files and returns a `blocker` outcome
naming the configured driver. The other two files —
`qa-tester-mobile-maestro.md` (device-runner CLI) and `qa-tester-mobile-mcp.md`
(device-automation MCP server) — are DECLARED
BUT NOT IMPLEMENTED in this release: each carries valid frontmatter, its own
allowlist, a statement of what it would drive, and a pointer to `qa-tester.md` for
the driver-neutral half of the operating contract, and each returns that same
`blocker` outcome on every dispatch rather than running a test.

One convention survives packaging verbatim and belongs to this directory rather
than to any one file in it: every agent definition MUST declare a `tools:`
allowlist, and that allowlist MUST omit the browser-automation MCP tools for every
agent except the single QA agent, whose allowlist grants them explicitly. The
three-variant split does not widen that closure: `qa-tester.md` is the sole grant
in the directory, and the two mobile variants carry their own allowlists of
built-in tools only — no browser namespace now, and none when they are
implemented, since a device driver is reached through a CLI or its own separate
server namespace. This is enforced only by the per-agent allowlists — deliberately
NOT by a `permissions.deny` backstop. A global deny is evaluated before (and
overrides) any allow, and a subagent's `tools:` allowlist compiles into narrowing
deny rules in the same flattened pool rather than into overriding allow ones, so a
global deny on the browser namespaces would also revoke the QA agent's own grant.
An agent added without a `tools:` field inherits the full default tool set and
silently re-opens browser access; a review must reject it.

An allowlist is a ceiling, not a promise: Claude Code gives a session that has
`Bash` neither `Glob` nor `Grep`, whatever its `tools:` line names (measured on
2.1.325 to 2.1.346), so such an agent searches through `Bash`. Keep both names on
the line of an agent that searches: they cost nothing, and they take effect again
if Claude Code stops withholding them.

Why this file is README.txt and not README.md: component discovery loads every
`.md` file in this directory as an agent, so a `README.md` here is parsed as an
agent definition and fails `claude plugin validate --strict` with
"frontmatter: No frontmatter block found".


The docs-retrieval grant — one roster, one wire
-----------------------------------------------

The docs-retrieval search tool `mcp__devscene-docs__search_docs` is granted to
exactly these eleven agents:

  architecture-reviewer.md
  branch-reviewer.md
  business-parity-reviewer.md
  review-plan-reviewer.md
  skeptic-reviewer.md
  task-plan-reviewer.md
  task-plan-writer.md
  test-fix-plan-writer.md
  ui-tests-plan-reviewer.md
  ui-tests-plan-writer.md
  user-review-fix-plan-writer.md

The set is every plan writer, every plan reviewer and every end-of-branch
reviewer; the per-unit `layer-reviewer`, the implementers,
`docs-writer` and the interactive-test agents are excluded, as are
`docs-reviewer`, `statistics-plan-writer` (which writes a report, not a plan)
and the conventions pair `/devscene:analyze` dispatches.

Each of those allowlists names the tool whatever the configuration, and each
contract's `<docs_retrieval>` row and bullet tell the agent to ignore it unless
`phases.docs` and `docs.retrieval` are both true. Unlike the browser tools, no
`permissions.deny` entry is involved: the unattended profile allows the tool
only when retrieval is on (`cli/templates/claude/settings.autonomous.retrieval.json`).

The server name and the tool name are a wire owned by `cli/src/retrieval/server.ts`
(`DOCS_SERVER_NAME`, `SEARCH_TOOL_NAME`). Renaming either is an edit to the eleven
agent files above, that module, and the two CLI templates that carry the server
name (`cli/templates/repo/mcp.retrieval.json`,
`cli/templates/claude/settings.autonomous.retrieval.json`). Re-derive the roster
with

  grep -rln --include='*.md' "mcp__devscene-docs__search_docs" plugin/agents

whose output must be exactly the eleven files listed above; the `--include` keeps
this file, which names the tool, out of the result.


Sample fixture pointers — never rewrite one to make it resolve
--------------------------------------------------------------

Several agents here dereference a worked fixture under `plugin/samples/`, always
in the settled `${CLAUDE_PLUGIN_ROOT}/samples/<file>` form. Treat the pointer as
the contract in both directions: a reference that does not resolve means the
fixture is missing, and it must NOT be rewritten, softened or deleted to make the
mismatch go away. Regenerate the demand and check it against what ships with

  grep -rno 'samples/[A-Za-z0-9_<>/]*\.md' plugin/agents/
  find plugin/samples -type f

A name on the first list that is missing from the second is a broken pointer; a
file on the second that is missing from the first is a fixture nothing reads.

One convention rides along with those pointers and, like the allowlist rule above,
belongs to this directory rather than to any one file in it: an agent that cannot
read a cited contract, sample or instruction file REPORTS it in its return
object — a `blocker` outcome, or the outcome its schema names for that case,
naming the path and the refusal — and produces no artifact. A substitution is a
finding, not a fallback, so no definition here may swap another document in for a
cited one or fall back on a remembered format.
