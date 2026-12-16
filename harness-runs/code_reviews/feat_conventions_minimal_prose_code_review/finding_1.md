### 1. `C7` grades the `target: project` member's project paragraph as non-rule prose, though `(4b)` requires that paragraph to say what the project is

**File:** `plugin/agents/conventions-reviewer.md` (`## The corpus pass — what to verify`) — "C7. **Non-rule prose across the set**"
**Class:** Wrong action from operative text
**Failure:** If `conventions-reviewer` runs `C7` as written over the `target: project` member, then it raises the project paragraph's statement of what the project is and who uses it as non-rule prose ("a description of the current code") with check (18)'s correction "delete it where it stands in for no rule", and the `/devscene:analyze` session, which applies corpus findings against `.claude/CLAUDE.md` itself, deletes content `(4b)` requires that paragraph to carry.

The `C7` line runs check (18)'s test "over every member of `corpus_documents`, `role: context` members and the `target: project` member's two composed sections included". Check (18) applies the non-rule-prose definition: *"a sentence that is not itself a rule: the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it"*. Its exemptions are the document contract's required parts: the banner, the example, provenance, `## Not determined` and the kept rule block. None of them covers the project paragraph.

`plugin/commands/analyze.md` requires the project paragraph to be descriptive. Step 2 says *"the project paragraph needs what the project is, who uses it and what an agent must know before touching a file"*, and `(4b)` says *"the paragraph from what that survey says the project is and who uses it"*. A sentence such as this repository's own *"DevScene ships an autonomous software-delivery harness as two halves"* is what `(4b)` asks for, and under `C7` it is non-rule prose. The two contracts give opposite instructions for the same sentence. The writer's side never sees the conflict, because a corpus finding against `.claude/CLAUDE.md` is applied by the dispatching session itself (`plugin/agents/conventions-writer.md` → `## Scope`, "A corpus finding against the always-loaded project file is applied by the session that dispatched you"). The Gate 8 false-positive leg (`docs/development.md`, **Leg — false positive.**) expects zero findings over a correct corpus. A correct project paragraph would fail that leg.

The task prompt asks for `C7` to grade conventions documents. It does not ask for the project paragraph's required description to be graded away. The entry already binds the session that composes those sections through the general delete-the-line test.

**Fix:** in `plugin/agents/conventions-reviewer.md`, keep the `C7` paragraph on one line and keep the literal `check (18)` on it (`cli/test/minimal-prose-corpus.test.mjs` asserts both). Replace:

```
run over every member of `corpus_documents`, `role: context` members and the `target: project` member's two composed sections included; a rule restated from **another member** that owns it is `C3`, never `C7`, and a finding fires under one id.
```

with:

```
run over every member of `corpus_documents`, `role: context` members and the `target: project` member's two composed sections included; on the `target: project` member, the project paragraph's statement of what the project is and who uses it, which `${CLAUDE_PLUGIN_ROOT}/commands/analyze.md` → `(4b)` requires, is never this finding; a rule restated from **another member** that owns it is `C3`, never `C7`, and a finding fires under one id.
```

Change nothing else.

_Confirmed by reading only: this review ran no analyze session. The conflict was read from the two contracts quoted above._
