### 1. The sandbox record names the wrong file as the one quoting its heading

**File:** `docs/sandbox-verification.md` — "The note above keeps its heading because `plugin/instructions/main_repo_resolution.md` → `## Who may cite this` quotes it"

This sentence tells a maintainer why the dated note **2026-10-29: AN5–AN6 are owed measurements, not results, …** must keep its opening words. The list that quotes those words moved in this branch to `docs/instruction-files.md` → `## 1. Who cites each shared module`, under `plugin/instructions/main_repo_resolution.md`. The section the sentence names is now empty, so a maintainer who checks it finds no quotation and may take the heading as free to reword.

**Fix:** in that sentence only, replace

```
because `plugin/instructions/main_repo_resolution.md` → `## Who may cite this` quotes it
```

with

```
because `docs/instruction-files.md` → `## 1. Who cites each shared module` quotes it
```

Change nothing else in the paragraph: the rest is a dated measurement record.
