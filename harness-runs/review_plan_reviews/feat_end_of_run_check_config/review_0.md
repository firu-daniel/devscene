# Review plan meta-review — iteration 0

## Should Fix
1. **Finding 3's fix leaves the fix script's header inaccurate** — refers to review finding #3 (`harness-runs/code_reviews/feat_end_of_run_check_config_code_review/finding_3.md`).
   With `ROOT_NAME_MAY_GO_ON` in place, the checkout root itself, directly followed by one of `+ @ ~ % # =` or a non-ASCII byte (a closing curly quote or an em dash, for example), is written `~/<…>/repo` rather than `.`. The finding argues that this spelling is right either way, and it is a valid path. But the header of `scripts/fix-machine-paths.sh` — "the root itself" / "becomes `.`" — states no such exception, and the finding does not ask for that sentence to change. Confirmed by reading the proposed regular expression and the header; this particular input was not executed.
   **Fix:** in `finding_3.md`, add a step that adds the exception to the "THE REWRITE" paragraph of `scripts/fix-machine-paths.sh`: the root is written from `~` when the next character could continue its name.
