### 3. The reuse header does not say that an untracked link to a device passes as a sandbox placeholder

**File:** `cli/templates/scripts/run-test-suite.sh` (the header paragraph `ONE RUN PER LABEL`) — "outside the state directory that cancel out leave the verdict reusable"

`clean_tree_commit_var` skips an untracked path when `[ -c <path> ]` holds. That test follows symbolic links, so an ordinary untracked link to `/dev/null` is also skipped. The header says the verdict is reused only when `git status` "listed nothing but sandbox placeholders", and it lists the known residuals without this one. A maintainer who relies on the header concludes that any uncommitted addition outside the state directory starts a new run. The right answer is that an untracked link to a character device does not, until it is staged or committed.

Run as a probe against the template script in a throwaway repository: after a finished run, adding an untracked link `masked.txt` to `/dev/null` returned the old verdict with no gate run. Staging that link started a fresh run, and so did committing it.

The effect is small, because such a link reaches no commit without starting a new run. That is why this is a Should Fix and asks for no code change. Refusing links in the code would also break the suites, whose placeholder stand-in is such a link (`cli/test/helpers/runner-git-shim.mjs` → `plantPlaceholder`), since a test cannot create a device without root.

**Fix:** in that header paragraph, extend the list of residuals. Replace

```
tree, is not re-run for a state-directory commit; and commits outside the
state directory that cancel out leave the verdict reusable, because the
content is the same.
```

with the text below, keeping each line's `# ` prefix and re-wrapping the paragraph to the header's width:

```
tree, is not re-run for a state-directory commit; commits outside the state
directory that cancel out leave the verdict reusable, because the content is
the same; and an untracked link to a character device reads as a placeholder,
so it keeps the verdict until it is staged or committed.
```

Change no code, and keep the paragraph title `ONE RUN PER LABEL` byte for byte, because other files cite it.
