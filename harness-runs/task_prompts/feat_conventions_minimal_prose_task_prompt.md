## Goal

Give every agent and command that writes or reviews a conventions document the same `## Minimal prose — every line carries a rule` entry that `plugin/agents/layer-implementer.md` carries, and make the conventions reviewer grade a document against it.

Today `layer-implementer`, the one agent that never writes a conventions document, carries the full rule: the delete-the-line test, and a rule stated as a direct instruction, never the argument for it. `conventions-writer` carries only a one-line house rule. `conventions-reviewer` carries the same line only as a rule for its own findings, and none of its checks grades a document's prose. Nothing binds a hand edit. The documents grow with reasons, narrative and stacked citations. Every planner, implementer and reviewer then reads that prose on every unit before reading the code. Tightening this repository's own conventions documents by hand cut them by 16–28% without losing a rule.

## Decided

- The entry is the same one `layer-implementer` carries, not a weaker restatement. It binds `conventions-writer`, `conventions-reviewer` and the `/devscene:analyze` session that composes `.claude/CLAUDE.md`'s sections.
- `conventions-reviewer` applies it as a check that raises findings with a concrete correction, on the document pass and across the corpus. A house rule for the reviewer's own output does not count.
- A violation of the entry in a conventions document is **non-rule prose**: a sentence that is not itself a rule, such as the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it. Every reviewer that grades its findings grades non-rule prose in a conventions document as **Must Fix**.
- A hand edit to a conventions document, by a person or a general-purpose agent, is bound through the conventions document `devscene init` ships.

## Not this branch's work

- Rewriting the existing conventions documents of this repository or of any adopter.

## Done when

- `conventions-writer`, `conventions-reviewer` and `/devscene:analyze` each carry the entry, worded as `layer-implementer`'s is.
- A conventions document whose sentence argues for a rule, rather than stating it, draws a `conventions-reviewer` finding whose correction states the rule without the argument. This holds on the document pass and on the corpus pass.
- A reviewer that grades its findings grades non-rule prose in a conventions document as Must Fix.
- The conventions document `devscene init` writes for a new adopter binds a hand edit of any conventions document to the entry.

