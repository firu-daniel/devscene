### 1. The fix corrupts a longer path that contains the home directory, and the check then passes

**File:** `scripts/lib/machine-paths.mjs` (`hitOffsets`) — "const isHit = matchLength(NAME_GOES_ON, text, at + home.length) === 0;"
**Class:** Wrong behaviour
**Failure:** If the fix runs on a committable file holding `/mnt/backup/Users/ann/repo/a`, with `/Users/ann` the home directory and `/Users/ann/repo` the checkout, then the file holds `/mnt/backupa`, and the check exits 0.

`hitOffsets` tests only what follows the home directory's name, never what precedes it. The home directory in the middle of a longer path is therefore a hit, and `rewrite` replaces it there. `/mnt/backup/Users/ann/x` is not under the home directory, so the task prompt puts it outside this work (*"Paths outside the home directory"*) and requires *"the rest of each file is unchanged"*. The damage is silent: the original path is lost and nothing is left for the check to report.

Such paths are ordinary in run artifacts: macOS's `/System/Volumes/Data/Users/ann/…`, a mount or backup prefix, a `..`-climbing path, a URL, and the `a/Users/ann/…` headers `git diff --no-index` prints. No tracked file holds one today, so the damage starts with the first one a run writes. The committed suites test only names that go on **after** the home directory or the root.

This is not Finding 2 or 3 of the code review: those cover extra leading slashes and names extending the checkout's own.

**Proof.** A probe, `bash scripts/scratch-run.sh harness-runs/scratch/<probe>.mjs`, ran `scripts/fix-machine-paths.sh` in a temporary repository. It exited 0 and wrote:

```
/System/Volumes/Data<HOME>/x   =>  /System/Volumes/Data~/x
/mnt/backup<HOME>/x            =>  /mnt/backup~/x
/mnt/backup<HOME>/repo/a       =>  /mnt/backupa
<HOME>/backup<HOME>/x          =>  ~/backup~/x
<HOME>/repo/backup<HOME>/x     =>  backup~/x
../../..<HOME>/x               =>  ../../..~/x
https://example.com<HOME>/x    =>  https://example.com~/x
```

**Fix:** in a text file, count the home directory as a hit only where it starts a path. `scripts/check-eval-artifacts.sh` already applies that rule to gate 6e, through the leading class of its first pattern. Four things end in a character a path can hold and still stand before a path, so they stay hits: a flag with its value attached; a mark, as in `curl -d @<file>`, Markdown emphasis, `~~` strikethrough and an added line of a diff; an escape sequence; and a terminal colour code. A flag or a mark directly after an escape sequence or a colour code stays a hit too, as in command output held in a JSON string.

A binary file is left out of the new test. The story plan requires that *"A binary file that names the home directory is reported and never rewritten."* The byte before a whole path in one is often a length or the end of another string, so the test would hide real hits there, and no rewrite can corrupt a path in a file the fix never writes.

**Limit.** A longer path is recognised only when the character before the home directory is an ASCII letter, a digit or one of `_ . ~ @ + % } -`. After any other character the home directory is still rewritten, as it is today: `/mnt/Disk (2)<HOME>/x`, `/mnt/é<HOME>/x`, `/b/*<HOME>/x` and `$(pwd)<HOME>/x`. Do not widen the class: some of these characters also stand directly before a whole path, as in `**<HOME>/x**`, and adding them would hide real hits.

1. In `scripts/lib/machine-paths.mjs`, after the `PATH_OPENERS` constant:

   ```js
   /** A character that, before a path's leading slash, makes it the middle of a longer path. */
   const PATH_CHARACTER = /[A-Za-z0-9_.~@+%}-]/;
   /** What is made of such characters and still stands before a path: a flag as in `-I/Users/ann/x`, a lone `@`, `_` or `+`, or `~~`. */
   const STANDS_BEFORE_PATH = /^(?:\+?-|[@_+]+$|~~$)/;
   /** Everything up to an escape sequence or a colour code that a flag or a mark follows directly, as in `\n-I/Users/ann/x`. */
   const ESCAPE_THEN_MARK =
     /^[^]*(?:\\(?:[abefnrtv0]|u[0-9A-Fa-f]{4}|x[0-9A-Fa-f]{2})|\[[0-9;]*[mK])(?=[-+@_~][A-Za-z0-9_.~@+%}-]*$)/;
   /** What ends in such a character and still stands before a path: an escape sequence or a colour code. */
   const ENDS_BEFORE_PATH = /(?:\\(?:[abefnrtv0]|u[0-9A-Fa-f]{4}|x[0-9A-Fa-f]{2})|\[[0-9;]*[mK])$/;
   ```

   Replace `hitOffsets`, its doc comment included, with:

   ```js
   /** Whether the home directory at `at` starts a path, rather than continuing one such as `/mnt/backup/Users/ann`. */
   function startsPath(text, at) {
     let start = at;
     while (start > 0 && PATH_CHARACTER.test(text[start - 1])) start -= 1;
     if (start === at) return true;
     const nearby = text.slice(Math.max(0, start - 16), at);
     const afterEscape = nearby.replace(ESCAPE_THEN_MARK, '');
     if (afterEscape !== nearby && STANDS_BEFORE_PATH.test(afterEscape)) return true;
     if (text[start - 1] !== '/' && STANDS_BEFORE_PATH.test(text.slice(start, at))) return true;
     return ENDS_BEFORE_PATH.test(text.slice(Math.max(0, at - 16), at));
   }

   /**
    * The offset of every hit in `text`. In a binary file what stands before the home directory is not
    * tested: the byte there may be a length or another string's end, and the file is never rewritten.
    */
   function* hitOffsets(text, home, binary) {
     let at = text.indexOf(home);
     while (at !== -1) {
       const isHit = matchLength(NAME_GOES_ON, text, at + home.length) === 0 && (binary || startsPath(text, at));
       if (isHit) yield at;
       at = text.indexOf(home, at + (isHit ? home.length : 1));
     }
   }
   ```

   In `filesWithHits`, the two lines that compute and yield the offsets become:

   ```js
   const binary = text.includes('\0');
   const offsets = [...hitOffsets(text, home, binary)];
   if (offsets.length > 0) yield { path, text, offsets, binary };
   ```

   `rewrite` does not change.

2. In `cli/test/fix-machine-paths.test.mjs`, add these rows to `forms` in the case "every form is rewritten, the check passes afterwards, and a second run changes nothing":

   ```js
   [`/mnt/backup${home}/x`, `/mnt/backup${home}/x`],
   [`/mnt/backup${root}/a`, `/mnt/backup${root}/a`],
   [`/mnt/@${home}/x`, `/mnt/@${home}/x`],
   [`../../..${home}/x`, `../../..${home}/x`],
   [`https://example.com${home}/x`, `https://example.com${home}/x`],
   [`\${DIR}${home}/x`, `\${DIR}${home}/x`],
   [`${home}/backup${home}/x`, `~/backup${home}/x`],
   [`${root}/backup${home}/x`, `backup${home}/x`],
   [`${home}${home}/x`, `~${home}/x`],
   [`-I${home}/include`, '-I~/include'],
   [`curl -d @${home}/x`, 'curl -d @~/x'],
   [`_${home}/x_`, '_~/x_'],
   [`+${home}/x`, '+~/x'],
   [`+-I${home}/include`, '+-I~/include'],
   [`one\\n${home}/x`, 'one\\n~/x'],
   [`\x1b[1;32m${home}/x`, '\x1b[1;32m~/x'],
   [`cc\\n-I${home}/x`, 'cc\\n-I~/x'],
   [`a\\n+${home}/x`, 'a\\n+~/x'],
   [`~~${home}/x~~`, '~~~/x~~'],
   [`cc\\n-I/mnt/backup${home}/x`, `cc\\n-I/mnt/backup${home}/x`],
   [`a\\n- mnt${home}/x`, `a\\n- mnt${home}/x`],
   ```

3. In `cli/test/check-machine-paths.test.mjs`, add a case beside "a longer directory name that starts with the home directory is silent":

   ```js
   test('a longer path that contains the home directory is silent, and a flag, an escape or a lone mark before it is not', async (t) => {
     const { home, root } = await scratchRepo(t);
     const loud = [
       `-I${home}/x`,
       `one\\n${home}/x`,
       `cc\\n-I${home}/x`,
       `curl -d @${home}/x`,
       `_${home}/x_`,
       `+${home}/x`,
     ];
     await writeTree(root, {
       'names.txt': `/mnt/backup${home}/x\n../..${home}/x\n`,
       'loud.txt': loud.map((line) => `${line}\n`).join(''),
     });

     assertHits(
       await runCheck(root, home),
       loud.map((line, index) => `./loud.txt:${index + 1}:${line}`),
     );
   });
   ```

   Replace the case "a binary file is named without its content" with:

   ```js
   test('a binary file is named without its content, whatever stands before the home directory in it', async (t) => {
     const { home, root } = await scratchRepo(t);
     await writeTree(root, { 'image.bin': `\0\n${home}/a\0`, 'packed.bin': `\0main${home}/a\0` });

     assertHits(await runCheck(root, home), [
       './image.bin: binary file names the home directory',
       './packed.bin: binary file names the home directory',
     ]);
   });
   ```

4. In `docs/development.md`, the paragraph opening **What 6a counts as a hit.**, replace its first sentence, the one opening "The running user's `$HOME`", with:

   ```
   The running user's `$HOME`, only where it starts a path and the directory name ends there: with a home of `/home/ada`, `/home/ada/notes` is a hit, and `/home/adam` and `/mnt/backup/home/ada` are not. A longer path is left alone when the character before the home directory is an ASCII letter, a digit or one of `_ . ~ @ + % } -`, unless that character belongs to a flag such as `-I`, a mark such as a lone `@`, an escape sequence or a colour code; after any other character the home directory is a hit. In a binary file it is a hit whatever stands before it.
   ```

A second probe, run the same way, took the snippets above from this file, applied step 1 to a temporary copy of the module and ran both scripts over it. Step 2's rows and every form the suite holds today: 40 forms, 0 mismatches, the check exited 0 afterwards, and a second fix changed nothing. The unchanged module gets 11 of them wrong. Step 3's two cases, run with stand-ins for the suite's helpers, passed on the patched copy; the unchanged module fails the first and passes the second, which guards the binary exception. On the patched copy both scripts named `packed.bin`'s content with exit 1 and its bytes were unchanged. The four forms under **Limit** were rewritten the same by both versions. Over this repository's own tree the two versions print the same output. Not executed: the two changed test files themselves.

**Deviations from plan:**

- **Steps 1 and 4 are left to the `general` layer.** The `cli` layer did steps 2 and 3 only; `scripts/lib/machine-paths.mjs` and `docs/development.md` are outside its path.
- **Evidence downgrade: the two changed suites do not pass in this checkout yet.** `npm test --workspace cli -- test/fix-machine-paths.test.mjs test/check-machine-paths.test.mjs test/main-anchor-isolation.test.mjs test/no-container-home-paths.test.mjs` fails two cases until step 1 lands: "every form is rewritten, the check passes afterwards, and a second run changes nothing" and "a longer path that contains the home directory is silent, and a flag, an escape or a lone mark before it is not". The claim that they pass rests on a probe, `bash scripts/scratch-run.sh harness-runs/scratch/<probe>.mjs`, which ran both suites in a temporary copy: 18 of 18 passed with step 1's snippets applied, and the same two cases failed with the unchanged module. The `general` layer reruns both suites after step 1.
- **The downgrade above is closed.** The `general` layer did steps 1 and 4 as written, then ran the same `npm test` command in this checkout: 21 tests, 21 passed, the two cases named above among them.
