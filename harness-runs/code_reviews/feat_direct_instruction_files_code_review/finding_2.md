### 2. The new suite still passes when `finding_grades.md` lowers the grade

**File:** `cli/test/direct-instruction-corpus.test.mjs` — `checkTriggerRow`, `TRIGGER_ROWS` and `DRIFT_CASES`; the only check that reaches the grading file is the `WORDING_FILES` entry "'plugin/instructions/finding_grades.md',"

The suite's header says it enforces that "every reviewer that grades a breach grades it alike". The grade is also stated in `plugin/instructions/finding_grades.md`, which every reviewer grades by: two rows under `## Calibration`, and the exception in one bullet under `## Never a Must Fix on its own`. The suite checks only that one line of that file holds the two shared phrases. It checks neither the grade, the class, the second row nor the exception.

A probe run through `scripts/scratch-run.sh` edited the text in memory three ways: each calibration row lowered to Should Fix, and the bullet's exception removed. The suite's wording check, reproduced in the probe, still passed all three times. Checking each line as a whole line inside its section found it once in the current file and zero times after each edit.

This is a Should Fix because the tree is correct today; only a later edit would go unnoticed.

**Fix:** in `cli/test/direct-instruction-corpus.test.mjs`:

1. Beside the other path constants, add `const GRADES = 'plugin/instructions/finding_grades.md';` and use `GRADES` as the last entry of `WORDING_FILES` in place of the literal.

2. Replace the `TRIGGER_ROWS` constant with a list that carries the section heading:

```js
const IMPLEMENTER_ADDS_ROW =
  '| A change adds text to an agent, command or instruction file beyond what its reader must do, the facts it needs to do that, and every edge case. | Must Fix, **Broken contract**: "If <reader> loads <file>, then it reads <quoted text>, which changes nothing it does." |';
const TASK_ASKS_ROW =
  '| A task asks for such text. | Must Fix, **Wrong build**: "If the implementer follows <task>, then <file> gains <quoted text>, which changes nothing its reader does." |';
const FALSE_SENTENCE_BULLET =
  '- A sentence that only describes the project and has become false, including a stale count, unless the change adds it to an agent, command or instruction file.';
/** `[rel, heading, line]`: `line` must be a whole line under `heading`. */
const GRADE_LINES = [
  ...PARAGRAPH_FILES.map((rel) => [rel, TRIGGERS_HEADING, PROSE_VOLUME_ROW]),
  [PLAN_REVIEWER, TRIGGERS_HEADING, PLAN_ROW],
  [GRADES, '## Calibration', IMPLEMENTER_ADDS_ROW],
  [GRADES, '## Calibration', TASK_ASKS_ROW],
  [GRADES, '## Never a Must Fix on its own', FALSE_SENTENCE_BULLET],
];
```

3. Replace `checkTriggerRow` with:

```js
function checkGradeLine(rel, text, heading, expected) {
  let inSection = false;
  let found = 0;
  for (const line of text.split('\n')) {
    if (/^#{1,6} /.test(line)) inSection = line === heading;
    else if (inSection && line === expected) found += 1;
  }
  assert.equal(found, 1, `${rel}: expected one line "${expected}" under "${heading}", found ${found}`);
}
```

4. Replace the loop over `TRIGGER_ROWS` with:

```js
for (const [rel, heading, line] of GRADE_LINES) {
  test(`${rel} states its grade under ${heading}: ${line.slice(0, 60)}`, () => {
    checkGradeLine(rel, read(rel), heading, line);
  });
}
```

5. In `DRIFT_CASES`, in the two "a triggers row moved out of its section" cases, call `checkGradeLine(file, text, TRIGGERS_HEADING, row)` and set the message to `` `${rel}: expected one line "${row}" under "${TRIGGERS_HEADING}", found 0` ``. Then append these cases:

```js
  ...[
    ['a lowered grade for added text', '## Calibration', IMPLEMENTER_ADDS_ROW, 'Must Fix', 'Should Fix'],
    ['a lowered grade for a task asking for such text', '## Calibration', TASK_ASKS_ROW, 'Must Fix', 'Should Fix'],
    [
      'a dropped exception',
      '## Never a Must Fix on its own',
      FALSE_SENTENCE_BULLET,
      ', unless the change adds it to an agent, command or instruction file',
      '',
    ],
  ].map(([title, heading, line, from, to]) => ({
    title,
    rel: GRADES,
    edit: (text) => replaceOnce(text, line, replaceOnce(line, from, to)),
    check: (file, text) => checkGradeLine(file, text, heading, line),
    message: `${GRADES}: expected one line "${line}" under "${heading}", found 0`,
  })),
```

Verify with the edited file alone: `npm test --workspace cli -- test/direct-instruction-corpus.test.mjs`.
