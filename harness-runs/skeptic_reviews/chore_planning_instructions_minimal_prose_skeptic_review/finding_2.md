### 2. The credentials guard's header quotes a sentence this branch deleted

**File:** `plugin/hooks/allow-qa-credentials-read.sh` (header comment, **WHY IT EXISTS, AND WHOSE READ IT IS.**) — "keys or pass them in"

**Second file:** `docs/guard-verification.md` → `### 3.8 Recorded as changing no decision` (the table's last row, "the spellings `typos` flagged in three guards' header comments")

**Grade:** Should Fix. It is a code comment, and the guard's behaviour is unaffected.

**Problem:** The header supports its claim that only the interactive-test agent reads the credentials file by quoting `instructions/qa_test_instructions.md`:

```bash
# file named by `qa.credentialsPath`. The flow that dispatches it does not —
# `instructions/qa_test_instructions.md` states that flow "does **not** parse the
# keys or pass them in" — so there are not two sides to this read. Nor does the
```

At `origin/dev` that file held the quoted words, in its **Where `test_credentials` come from.** paragraph. This branch rewrote the paragraph, which now reads "The qa-tester reads them itself. Never read them, check for them or pass them." The quote therefore resolves nowhere. The claim it supports is still true.

**Why it was missed:** the scope register's search looked for the shared sentences the branch planned to change, and this quote is not one of them.

**Fix:**

1. In those header lines only, replace the quotation with the current wording:

   ```bash
   # file named by `qa.credentialsPath`. The flow that dispatches it does not —
   # `instructions/qa_test_instructions.md` tells that flow "Never read them, check
   # for them or pass them" — so there are not two sides to this read. Nor does the
   ```

   Change no executable line.

2. `.claude/context/plugin.md` → `## Guards, the shared library and the helper scripts` requires a record in `docs/guard-verification.md` for a change to any guard. Add this row at the end of the table in `### 3.8 Recorded as changing no decision`:

   ```markdown
   | `allow-qa-credentials-read.sh`'s header quotation of `instructions/qa_test_instructions.md`, whose quoted sentence no longer exists — replaced with that file's current wording, "Never read them, check for them or pass them" | comment text only, at constant line count; `git diff -U0` of the guard against the branch base shows only `#` lines, so no decision, fork count or latency figure is re-taken |
   ```

**Verification:**

- `git diff -U0 --merge-base origin/dev -- plugin/hooks/allow-qa-credentials-read.sh` shows changed `#` lines only, with as many added as removed.
- `git grep -n "keys or pass them in" -- plugin` prints nothing.
- `git grep -n "header quotation of" -- docs/guard-verification.md` prints the new row, inside the `### 3.8` table.
