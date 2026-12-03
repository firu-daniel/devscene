## [C · Item 2 · general · iter 0] → layer-implementer  (#15)
- **added:** `context_notes:`
- **verbatim:** `context_notes: the cli-layer dispatch of this same finding already edited cli/templates/scripts/prompt-injection-screen.sh (uncommitted in the working tree; see `git diff -- cli/templates/scripts/prompt-injection-screen.sh`) and left scripts/prompt-injection-screen.sh untouched.`
- **why the agent could not derive it:** the sibling layer's edit of the same multi-layer unit (`_(layer: cli, general)_` on Finding 3) existed only as an uncommitted working-tree change; neither harness-runs/code_reviews/feat_setup_screen_code_review/finding_3.md nor any committed artifact records which copy the cli dispatch had already edited.
