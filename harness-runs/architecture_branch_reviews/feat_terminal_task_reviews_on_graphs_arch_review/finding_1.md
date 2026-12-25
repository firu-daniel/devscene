### 1. Give the blocker routes of Phases B and C2 their own bullets again

**Site:** `plugin/instructions/plan_orchestration_instructions_core.md`, two places, each holding the text ``Corpus staleness bullet.- An `outcome` of `blocker` ``:

- Phase B, the list under *"Read every `branch-reviewer` return in this phase"* (near line 317).
- Phase C2, the list under *"Read every `skeptic-reviewer` return in this phase"* (near line 388).

**Rule:** `.claude/context/plugin.md` → `## What this layer is` (*"An asset's text is its behaviour"*) and `## Writing agent prose` (*"Keep every edge case"*).

**Problem.** Each list gives one bullet per route of a reviewer's return. The branch removed the sentence *"Where the fork records reports, its own step records them."* from the end of the `corpus_staleness` bullet in both lists, and the line break after it went too. The next bullet, which routes an `outcome` of `blocker` and the third unusable return to `<escalate>`, is now the tail of the `corpus_staleness` bullet. That bullet opens by saying its field *"never parks and never routes"*, so the only escalation route of the list sits inside a bullet about something that does not route. The semi-autonomous flow's session still runs both phases from this file.

This is a Should Fix: the words of the route are all still there, and it is not a layer-placement defect.

**Fix.** In both places, put a line break between `Corpus staleness bullet.` and ``- An `outcome` of `blocker` ``, so the blocker route is a list item of its own again. Change no other text, and do not restore the removed sentence.

After the fix, the Phase B lines read:

```markdown
- `` `branch-reviewer.corpus_staleness` `` is optional — … Hold its entries for `### D.2 Done summary`'s Corpus staleness bullet.
- An `outcome` of `blocker`, or the third consecutive return that fails the check (…) → `<escalate>`, naming the origin `Phase B branch-reviewer` …
```

The Phase C2 lines take the same shape, with `skeptic-reviewer` and `Phase C2 skeptic-reviewer`.

**Verification:** a search of the file for `bullet.- An` finds nothing.
