# Review plan meta-review — iteration 1

## Must Fix
1. **Finding 1's fix makes the check pass over home paths it reports today** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_end_of_run_check_config_skeptic_review/finding_1.md`.
   The defect finding 1 reports is real, and its fix direction is right. But the `startsPath` it gives in step 1 handles a flag, a lone `@`, `_` or `+`, and an escape sequence only one at a time. When an escape comes directly before a flag or a mark, the backward scan stops at the backslash and the token read is `n-I` or `n+`. `STANDS_BEFORE_PATH` does not match that, and `ENDS_BEFORE_PATH` needs the escape to end at the path. The hit is dropped, although the finding says these forms "stay hits". The form occurs where command output or a diff is held in a JSON string. The task prompt requires the check to fail on a tree where a committable file holds a home-directory path.

   Executed with `bash scripts/scratch-run.sh harness-runs/scratch/<probe>.mjs`, applying the finding's own snippets to a temporary copy of the module (`\n` and `\t` are a literal backslash and letter):

   ```
   form                  module today   finding 1's fix
   cc\n-I<HOME>/x        hit            silent
   cc\t-I<HOME>/x        hit            silent
   a\n+<HOME>/x          hit            silent
   a\n_<HOME>/x_         hit            silent
   ~~<HOME>/x~~          hit            silent
   ```

   The finding's other claims held in the same probe: 35 forms with 0 mismatches on the patched copy and 9 on the unchanged module, and step 3's case passing only on the patched copy. Over this repository's own tree the two versions print the same hits, so no file is affected today.
   **Class:** Wrong build
   **Failure:** If the implementer applies step 1 of finding 1 as written, then a committable file holding `cc\n-I/Users/ann/x`, with `/Users/ann` the home directory and `\n` a literal backslash and `n`, keeps that path and `scripts/check-machine-paths.sh` exits 0, where today it prints the line and exits 1.
   **Fix:** in `finding_1.md`:
   - In step 1, replace the `STANDS_BEFORE_PATH` constant with these two, and extend the comment above it to name `~~` and a mark that follows an escape:

     ```js
     const STANDS_BEFORE_PATH = /^(?:\+?-|[@_+]+$|~~$)/;
     const ESCAPE_THEN_MARK = /^[^]*(?:\\(?:[abefnrtv0]|u[0-9A-Fa-f]{4}|x[0-9A-Fa-f]{2})|\[[0-9;]*[mK])(?=[-+@_][^/]*$)/;
     ```

   - In step 1's `startsPath`, directly after `if (start === at) return true;`, add:

     ```js
     const nearby = text.slice(Math.max(0, start - 16), at);
     const afterEscape = nearby.replace(ESCAPE_THEN_MARK, '');
     if (afterEscape !== nearby && STANDS_BEFORE_PATH.test(afterEscape)) return true;
     ```

   - In step 2, add rows for these forms and for a longer path behind an escaped flag:

     ```js
     [`cc\\n-I${home}/x`, 'cc\\n-I~/x'],
     [`a\\n+${home}/x`, 'a\\n+~/x'],
     [`~~${home}/x~~`, '~~~/x~~'],
     [`cc\\n-I/mnt/backup${home}/x`, `cc\\n-I/mnt/backup${home}/x`],
     ```

   - In step 3, add `` `cc\\n-I${home}/x` `` to `loud`.
   - Correct the closing paragraph's count of forms.

   A second probe ran this logic, with the local names written inline. All five forms above were hits again, the 35 forms still had 0 mismatches, step 3's case still passed, and `cc\n-I/mnt/backup<HOME>/x`, `a\n../..<HOME>/x` and `C:\backup<HOME>/x` stayed silent. Not executed: the four new step 2 rows through the fix, only their detection by the check; and the two committed test files.
