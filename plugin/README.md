# harness (plugin)

This plugin carries the harness's process assets — the instruction cores and their thin forks, the agent definitions, the `branch-*` slash commands, the `/devscene:analyze` setup command and `/devscene:read-mention`, the read-only mention reader `remote-run.sh control` runs on GitHub Actions, the tool-guard hooks declared in `hooks/hooks.json`, the helper scripts those assets invoke, and the sample plan/review fixtures that instruction and agent bodies dereference by path. Every intra-plugin reference is written `${CLAUDE_PLUGIN_ROOT}/…`, the only form that resolves under both a git-sourced install and a directory-sourced one.

The outer loop — `init`, `doctor`, `config` and `daemon` — and the opt-in RAG (docs retrieval) verb `docs` are not here; they ship as the sibling `cli/` package.

Roadmap items 3–5 filled the asset directories: the instruction cores and forks with their first sample fixtures at item 3, the agent definitions at item 4, and the slash commands, the guard hooks and the helper scripts at item 5. Item 7 completed them — `docs/` now carries the flow document and its whiteboard companion, and `samples/` carries every fixture a shipped instruction, command or agent body dereferences: the plan trio, the code-review index with its per-finding files, the user-review pair, and the statistics report. The run-artifact tree's own prose landed with the same item but ships from the `cli/` package instead, as the templates `init` writes into the adopter's configured state directory. Item 15 added `/devscene:analyze` to `commands/`, the first command there that is not a `branch-*` entry point: the supervised first-session command that fills the conventions documents `init` writes as skeletons from the adopted repository's real code. The second, `/devscene:read-mention`, is one a shipped script runs rather than a person: `remote-run.sh control` reads a mention of the harness handle with it.

## What the guards and the security around them do

DevScene's security work contains its own agents. It does not scan the adopter's code for vulnerabilities. Three parts live in this plugin:
- **Seven `PreToolUse` guards**, declared in `hooks/hooks.json`. Two can refuse: pushes, merges and rebases onto a protected branch, and file-tool writes to git's redirection files. The others allow only the command shapes they can prove safe, or ask, and stay silent otherwise.
- **A `tools:` allowlist on every agent**, which keeps browser tools to the one QA agent that drives a browser.
- **The prompt-injection screen**, `agents/prompt-injection-reviewer.md` with `instructions/untrusted_input.md`. It reads every task prompt, review round and clarification answer before any other agent acts on it.

The `cli/` package adds the rest:
- a permission profile with deny floors, and the OS sandbox with its domain list, for unattended runs;
- the pre-push guard;
- commit, push and worktree wrappers that check their target;
- `doctor`'s branch-protection grading.

The hard floors are Claude Code's sandbox and GitHub's branch rules. Every layer here states its residuals:
- the guards' contract: [`hooks/README.md`](hooks/README.md);
- each guard decision, measured: [`docs/guard-verification.md`](../docs/guard-verification.md);
- what the sandbox contains and leaves out: [`docs/sandbox-record.md`](../docs/sandbox-record.md).

To report a vulnerability, see [`SECURITY.md`](../SECURITY.md).
