# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 1's fix stops the check from reporting a home path that follows `@` or `_`** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_end_of_run_check_config_skeptic_review/finding_1.md`.

   The defect the finding reports is real, and its proposed rows all pass. Its step 1 goes too far. `PATH_CHARACTER` holds `@` and `_`, and `startsPath` lets only a flag, an escape sequence or a colour code through. The finding says *"Three things end in a name character and still stand before a path, so they stay hits"*, and that list is incomplete: `@` before a path is how `curl -d @<file>` and an agent's file mention are written, and `_` before one is Markdown emphasis. These are whole home-directory paths, not the middle of a longer one.

   The check reports them today and would not after the fix, and the fix script would leave them in place. The task prompt requires the check to fail on a tree where a committable file *"holds a home-directory path"*.

   Executed: `bash scripts/scratch-run.sh harness-runs/scratch/<probe>.mjs` applied step 1, taken from the finding's own code blocks, to a temporary copy of the module and ran `check-machine-paths.sh` in a temporary repository. `curl -d @<HOME>/b`, `@<HOME>/b` and `_<HOME>/b_` are each reported by the module as it is now, and by none of the patched runs. The same probe confirmed the rest of the finding: 8 of the 30 forms are wrong today, 0 are wrong with step 1, and step 3's two expected lines print.

   **Class:** Wrong build
   **Failure:** If the implementer applies step 1 of `finding_1.md`, then `scripts/check-machine-paths.sh` exits 0 on a repository whose one tracked file holds `curl -d @<HOME>/b`, which it reports with exit 1 today.
   **Fix:** In `finding_1.md`, keep the finding and change its fix:
   - In step 1's `startsPath`, replace the flag line and its comment with:

     ```js
     // A flag with its value attached, as in `-I/Users/ann/include`, or a lone `@` or `_`, as in `curl -d @/Users/ann/x`.
     if (text[start - 1] !== '/' && (text[start] === '-' || /^[@_]+$/.test(text.slice(start, at)))) return true;
     ```

   - In step 2, add the rows ``[`curl -d @${home}/x`, 'curl -d @~/x'],`` and ``[`_${home}/x_`, '_~/x_'],`` to `forms`.
   - In step 3, add a `curl -d @${home}/x` line to `loud.txt` and its expected hit.
   - Correct the sentence *"Three things end in a name character…"* to include a lone `@` or `_`, and update the closing probe paragraph to what is run on the changed fix.

   A second probe ran the changed condition alone over 15 strings. It accepted every `@`, `_`, flag, escape and colour-code form, and still refused `/mnt/backup<HOME>/b`, `../..<HOME>/b`, `https://example.com<HOME>/b`, `${DIR}<HOME>/b`, `<HOME>/backup<HOME>/b`, `/mnt/@<HOME>/b`, `/mnt/_<HOME>/b` and `/mnt/x_<HOME>/b`. Not executed: the two changed test files, and the new `forms` rows through the fix script.
