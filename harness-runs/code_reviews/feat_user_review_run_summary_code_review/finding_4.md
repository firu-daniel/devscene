### 4. A test call in `remote-deliver.test.mjs` lost the space after its title

**File:** `cli/test/remote-deliver.test.mjs` — "and print no no-summary line',async (t) => {"

Renaming the test dropped the space between the title argument and `async`. Every other `test(` call in the file has it. This is style only; the test runs.

**Fix:** change

```js
and print no no-summary line',async (t) => {
```

to

```js
and print no no-summary line', async (t) => {
```
