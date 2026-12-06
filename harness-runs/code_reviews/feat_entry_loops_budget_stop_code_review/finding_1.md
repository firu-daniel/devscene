### 1. The loop's park bodies are Markdown documents assembled from string literals in `host/loop_exits.py`, not package-data templates

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py` (`LOOP_ESCALATION_OPENING`, `LOOP_REFUSED_OPENING`, `LOOP_CONTINUE_SECTION`; `_Actor._escalate` → "body = LOOP_ESCALATION_OPENING.format("; `_Actor._refused` → "body = LOOP_REFUSED_OPENING.format(")

**Problem.** `harness-runs/lessons.md` → *Code structure*: *"A text template a program renders (a markdown document, a prompt) ships as its own file of package data, read through the package's resource API. Never hold it as string literals joined in code; only the values substituted into it stay in code."* (taught by `feat_setup_ledger`).

This branch follows that rule for the loop's prompts: they are `host/loop_templates/implement.md`, `fix.md` and `review.md`, read through `loop_prompts.loop_template`. It breaks the rule for the loop's park bodies. `_escalate` builds the clarification question file a loop escalation writes, a Markdown document with a `## Q1 — …` section. It joins `LOOP_ESCALATION_OPENING`, optionally `LOOP_SUMMARY` and `LOOP_QUOTE`, then `LOOP_CONTINUE_SECTION`, all as code literals. `_refused` joins `LOOP_REFUSED_OPENING` and `LOOP_CONTINUE_SECTION` the same way. The pre-existing planning parks in `host/run_exits.py` were written this way before the lesson. This branch's new module is the one under review here.

Grade: the output is byte-correct, so no observable wrong result follows. Under `plugin/instructions/finding_grades.md` → `### Checklist triggers`, a lesson instance whose failure sentence cannot be completed is a Should Fix.

**Fix.** Move the two document skeletons into package data beside the prompt templates. Keep the optional blocks as values substituted into them. Every byte of the rendered bodies stays as it is today.

1. Add `devscene-flow-host/src/devscene_flow_host/host/loop_templates/escalation_park.md`. Its exact content is the five lines below, ending with one newline after the last line. The second line holds `<summary>` and `<quote>` with nothing between them, and the fourth line is empty.

   ```
   The <row> loop escalated at `<node>`, reason `<reason>`, on <unit>.
   <summary><quote>
   ## Q1 — How should the <row> loop continue?

   The walker ended this walk at the escalation above and routes nowhere past it.
   ```

2. Add `devscene-flow-host/src/devscene_flow_host/host/loop_templates/refused_park.md`, ending with one newline after the last line:

   ````
   The <row> loop walk refused a step:

   ```text
   <reason>
   ```

   ## Q1 — How should the <row> loop continue?

   The walker ended this walk at the escalation above and routes nowhere past it.
   ````

3. In `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py`, rename `_render` to `render_loop_template` (its body unchanged). Update its three call sites in `LoopPromptBuilder.__call__`. Add `ESCALATION_PARK_TEMPLATE: Final = "escalation_park.md"` and `REFUSED_PARK_TEMPLATE: Final = "refused_park.md"` beside `REVIEW_TEMPLATE`. In the module docstring's first bullet, after the sentence naming `review.md`, `implement.md` and `fix.md`, add: *"`act_on_loop_exit`'s two park bodies are `escalation_park.md` and `refused_park.md`, rendered the same way."*

4. In `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py`:
   - Delete `LOOP_ESCALATION_OPENING`, `LOOP_REFUSED_OPENING` and `LOOP_CONTINUE_SECTION`.
   - Import `ESCALATION_PARK_TEMPLATE`, `REFUSED_PARK_TEMPLATE`, `loop_template` and `render_loop_template` from `devscene_flow_host.host.loop_prompts`. The module already imports two names from there.
   - In `_escalate`, build the body as
     ```python
     quoted = self._quote(stop)
     quote = ""
     if quoted is not None:
         what, text = quoted
         quote = LOOP_QUOTE.format(node=stop.node, what=what, text=text or NOT_CAPTURED)
     summary = "" if stop.summary is None else LOOP_SUMMARY.format(summary=stop.summary)
     body = render_loop_template(
         loop_template(ESCALATION_PARK_TEMPLATE),
         {"row": row, "node": stop.node, "reason": stop.reason, "unit": unit,
          "summary": summary, "quote": quote},
     ) + "\n"
     ```
     `loop_template` drops the file's one trailing newline, so the `+ "\n"` restores the closing newline the body ends with today. The second template line's own newline is the blank line `LOOP_CONTINUE_SECTION` opened with.
   - In `_refused`, build the body as
     ```python
     body = render_loop_template(
         loop_template(REFUSED_PARK_TEMPLATE), {"row": row, "reason": refused.reason}
     ) + "\n"
     ```
   - In the module docstring, change *"and ending on `LOOP_CONTINUE_SECTION`"* to *"and ending on the `## Q1` section of `loop_templates/escalation_park.md`"*.

The existing exact-body cases in `devscene-flow-host/tests/test_loop_exits.py` assert the rendered park text, which this fix leaves byte-identical; the fix edits no test file, so it runs none, and the full suite runs in the Run gates phase.
