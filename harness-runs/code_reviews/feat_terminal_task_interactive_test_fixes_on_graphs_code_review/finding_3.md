### 3. The whiteboard document still counts the deleted instruction file

**File:** `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` → `## The five layers` — "thirty-six instruction files"

This branch deletes `plugin/instructions/plan_orchestration_instructions_autonomous.md`. The directory now holds 36 `.md` files, one of them `README.md`, so there are 35 instruction files (counted from `find plugin/instructions -name '*.md' -maxdepth 1`). The document still says thirty-six instruction files, and says that `ls <dir>/*.md | wc -l` returns thirty-seven there.

**Fix:** three replacements in `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`:

1. In the table row **3. Instruction cores and their forks**: "thirty-six instruction files" becomes "thirty-five instruction files".
2. In the paragraph that opens "Those three counts are of `.md` files": "thirty-seven in `instructions/`" becomes "thirty-six in `instructions/`".
3. In the same sentence: "not one of the thirty-six" becomes "not one of the thirty-five".
