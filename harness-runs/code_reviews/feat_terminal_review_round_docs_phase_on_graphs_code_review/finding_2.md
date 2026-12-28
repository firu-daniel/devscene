### 2. `docs_phase_instructions.md` gains a sentence that tells its reader nothing

**File:** `plugin/instructions/docs_phase_instructions.md` (`### The document dispatch`) — "Every token has the value stated above."
**Class:** Broken contract
**Failure:** If `docs-writer` loads `plugin/instructions/docs_phase_instructions.md`, then it reads "Every token has the value stated above.", which changes nothing it does.

The branch cut this file to the five dispatch blocks and what their tokens stand for. The list under `## Loop`, headed "The tokens of the four blocks below:", already defines every token of the document block. The sentence under `### The document dispatch` only repeats that the list applies. An instruction file carries only what its reader acts on (`plugin/instructions/finding_grades.md` → `## Calibration`), and no instruction needs to replace this sentence.

**Fix:** delete the line "Every token has the value stated above." and the blank line after it, so that one blank line stands between the heading and its fenced block:

````markdown
### The document dispatch

```
mode: update
````

Leave the heading and the fenced block byte for byte as they are: both docs graphs name the heading in `promptSource`, and the flow host cuts the prompt from the block.
