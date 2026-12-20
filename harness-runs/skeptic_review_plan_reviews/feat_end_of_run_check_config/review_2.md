# Review plan meta-review — iteration 2

## Must Fix
1. **Finding 1's fix makes the check pass over a binary file that names the home directory** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_end_of_run_check_config_skeptic_review/finding_1.md`.
   The defect finding 1 reports is real, and its text forms now hold. But step 1 applies `startsPath` to binary files too. Binary formats store strings with no separator, or with a length byte before them, so the byte before a whole home path is often a letter or a digit. `startsPath` then reads the path as the middle of a longer one and drops the hit.

   The reason for `startsPath` does not apply there: the fix never rewrites a binary file, so it cannot corrupt a path in one. The story plan requires that *"A binary file that names the home directory is reported and never rewritten."* The finding does not mention binary files.

   Executed with `bash scripts/scratch-run.sh harness-runs/scratch/<probe>.mjs`, applying the finding's own snippets to a temporary copy of the module:

   ```
   committable file                                       module today       finding 1's fix
   SQLite database, row ('main', '<HOME>/x')              reported, exit 1   silent, exit 0
   Python marshal data, a 100-character <HOME>/… string   reported, exit 1   silent, exit 0
   \0main<HOME>/a\0                                       reported, exit 1   silent, exit 0
   ```

   The finding's other claims held in the same probes: 40 forms with 0 mismatches on the patched copy and 11 on the unchanged module, and step 3's case passing only on the patched copy.
   **Class:** Wrong build
   **Failure:** If the implementer applies step 1 of finding 1 as written, then `scripts/check-machine-paths.sh` prints nothing and exits 0 on a repository whose one committable file is a SQLite database holding the row `('main', '<HOME>/x')`, where today it names the file and exits 1.
   **Fix:** in `finding_1.md`:
   - In step 1, leave binary files out of the new test. `hitOffsets` takes a third parameter, `binary`, and its `isHit` line becomes:

     ```js
     const isHit = matchLength(NAME_GOES_ON, text, at + home.length) === 0 && (binary || startsPath(text, at));
     ```

     In `filesWithHits`, the two lines that compute and yield the offsets become:

     ```js
     const binary = text.includes('\0');
     const offsets = [...hitOffsets(text, home, binary)];
     if (offsets.length > 0) yield { path, text, offsets, binary };
     ```

     Say in the doc comment of `hitOffsets` that a binary file is never rewritten, and that the byte before a path in one may be a length or another string's end.
   - In step 3, also extend the case "a binary file is named without its content" with a file `packed.bin` holding `` `\0main${home}/a\0` `` and its expected line `./packed.bin: binary file names the home directory`.
   - In step 4, add to the replacement text that in a binary file the home directory is a hit whatever stands before it.
   - Update the closing probe paragraph to what is run on the changed fix.

   A second probe ran this amended logic: the 40 forms still had 0 mismatches, `\0main<HOME>/a\0` was reported with exit 1 by both scripts, and its bytes were unchanged. Not executed: the changed test files themselves.

## Should Fix
1. **Finding 1 does not say which longer paths its fix still corrupts** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_end_of_run_check_config_skeptic_review/finding_1.md`.
   Step 4 tells the reader that `$HOME` is a hit *"only where it starts a path"*. `PATH_CHARACTER` covers only some of the characters a directory name can end in, so other longer paths are still rewritten. Executed in the same probe, on the patched copy:

   ```
   /mnt/Disk (2)<HOME>/x   =>  /mnt/Disk (2)~/x
   /mnt/é<HOME>/x          =>  /mnt/é~/x
   /b/*<HOME>/x            =>  /b/*~/x
   $(pwd)<HOME>/x          =>  $(pwd)~/x
   ```

   Some of these characters also stand directly before a whole path, as in `**<HOME>/x**`, so adding them all would hide real hits. The fix does not make these forms worse than today.
   **Fix:** in `finding_1.md`, name this limit beside step 1, and have step 4's sentence say that a longer path is left alone when the character before the home directory is an ASCII letter, a digit or one of `_ . ~ @ + % } -`, apart from the flags, marks and escapes step 1 lets through.
