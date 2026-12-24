### 3. `LIBRARY_SOURCE` lost the space after its `=`

**File:** `cli/test/python-service.test.mjs` (`LIBRARY_SOURCE`) — "const LIBRARY_SOURCE =join("

The change added `GIT_LIBRARY_SOURCE` above this line and dropped the space after `=` in the existing declaration. It is the only declaration in the file written this way, and the line did not need to change at all. Behaviour is unaffected.

**Fix:** restore the line to what it was:

```js
const LIBRARY_SOURCE = join(WORKSPACE_ROOT, 'scripts', 'lib', 'harness-run-lib.sh');
```
