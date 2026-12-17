### 3. Two parentheticals now sit back to back in the skeptic's **Parity leg.**

**File:** `plugin/agents/skeptic-reviewer.md` (check 2, **Parity leg.** bullet): "do not attach a footer claiming parity) (for example, an external-call host built"

Task 3 replaced the old standalone sentence `(Real escapes: …)` with a parenthetical example, and placed it straight after the bullet's existing parenthetical. The bullet now ends `… (so the fix may need a matching change on the reference side — call that out; do not attach a footer claiming parity) (for example, an external-call host built from the short spelling of \`<deploy_project_id>\` where the runtime host needs its fully-qualified form).` Task 3 → **Deviations from plan:** records this as *"punctuation only and can be reverted"*. Two groups like `) (` in a row are hard to parse, and the reader may attach the example to the footer clause instead of to the parity-leg rule. The rule itself is unchanged.

**Fix:** in `plugin/agents/skeptic-reviewer.md`, in the **Parity leg.** bullet, change

```markdown
do not attach a footer claiming parity) (for example, an external-call host built from the short spelling of `<deploy_project_id>` where the runtime host needs its fully-qualified form).
```

to

```markdown
do not attach a footer claiming parity). Example: an external-call host built from the short spelling of `<deploy_project_id>` where the runtime host needs its fully-qualified form.
```

Change nothing else in the bullet. `<deploy_project_id>` stays spelled byte for byte. This fix edits no test file, so it runs no test.
