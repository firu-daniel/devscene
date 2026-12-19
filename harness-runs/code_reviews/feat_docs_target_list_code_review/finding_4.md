### 4. The diff-base guard no longer covers the docs phase's commands

**File:** `cli/test/diff-base-corpus.test.mjs` (`BARE_PATTERNS`, `DIFF_SITE`)

The suite holds every end-of-branch range in `plugin/**/*.md` to `origin/<default_branch>`, and every file that runs one to the verbatim fallback sentence. Both patterns match only ranges that end in `HEAD`. This branch rewrote the docs phase's ranges to end in `<end>` and added two `git log … --not origin/<default_branch>` commands, so neither test sees `plugin/instructions/docs_phase_instructions.md` any more. Dropping `origin/` from one of its four commands, or deleting its fallback sentence, now passes. The suite's own header still names that file as its `RED ONCE (fallback-sentence)` case. A probe confirmed that today's `DIFF_SITE` does not select the file and that the pattern below does.

**Fix:** widen the patterns:

```js
const BARE_PATTERNS = [
  /(?<!origin\/)<default_branch>\.\.\.?(?:HEAD|<end>)/g,
  /--not <default_branch>/g,
  /diff_base: <default_branch>/g,
];

const DIFF_SITE = /git (diff|log)\b[^\n`]*(origin\/<default_branch>|<diff_base>)\.\.\.?(HEAD|<end>)/;
```

Change nothing else in the file. Run it alone with `npm test --workspace cli -- test/diff-base-corpus.test.mjs`.
