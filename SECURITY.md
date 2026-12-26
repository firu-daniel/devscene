# Security policy

## Supported versions

Only the latest published release is supported: the `devscene` npm package and the plugin at the same version. Fixes are not backported.

## Reporting a vulnerability

Please report it privately, through GitHub's private vulnerability reporting: the repository's **Security** tab → **Report a vulnerability**. Do not open a public issue or pull request for it.

Include what you ran, the DevScene and Claude Code versions, your OS, and what happened compared with what you expected. If you have a minimal reproduction, include it, and any decision record or log line it produced. Never include a real token or credential.

Reports are handled on a best-effort basis. The reporter is kept informed, and is credited in the fix unless they ask not to be.

## What is in scope

DevScene contains its own agents' runs. A report is in scope when it shows that one of these layers does less than its documentation says:
- **The guard hooks** (`plugin/hooks/`). A command shape a guard allows that it should refuse or leave to a prompt, or a refusal it misses.
- **The permission profile and the unattended sandbox profile** that `devscene init` writes. A route to a credential, a write outside the allowed roots, or a network destination outside the domain list, that the profile was meant to close.
- **The prompt-injection screen.** Untrusted input that reaches an agent unscreened, or a screened file that changes between the screen and its use.
- **The commit, push and worktree wrappers** (`scripts/`). A bypass of their target checks or their protected-branch refusal.
- **The workflows DevScene renders for adopters**, and its own release and publishing path.

## What is out of scope

- **Known residuals.** The disclosed residuals in [`docs/sandbox-record.md`](docs/sandbox-record.md) → `## 6. The residuals` and [`docs/guard-verification.md`](docs/guard-verification.md) → `### 2.4 Disclosed residuals, re-confirmed` are known. A report is still welcome if it shows a route worse than the bound they state.
- **Upstream platforms.** Vulnerabilities in Claude Code itself, its sandbox runtime or GitHub. Report those to Anthropic or GitHub through their own disclosure programs.
- **The adopter's own code**, and the code agents write in an adopting repository.

## How DevScene is secured

What each layer protects and against what: [`plugin/README.md`](plugin/README.md) → `## What the guards and the security around them do`. What is planned: [`docs/security-research/README.md`](docs/security-research/README.md).
