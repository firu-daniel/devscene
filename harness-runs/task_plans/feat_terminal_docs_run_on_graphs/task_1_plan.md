### Task 1 — Read an agent's return out of an `Agent` tool result

**Goal:** Give the flow host a function that turns the text a terminal session got back from its `Agent` tool into the same `NodeResult` and return document a headless session's stream gives.

**Where this task stops.** It reads text and judges it. Launching nothing, storing nothing and printing nothing: Task 3 calls it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/agent_reply.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/session_stream.py`
- `devscene-flow-host/tests/test_agent_reply.py` (new)
- `devscene-flow-host/tests/test_session_stream.py`

**Work:**

- [ ] `session_stream.py`: move clauses 6 to 10 of `_classify` (the last fenced `json` block, one JSON object, the return schema, a non-empty `outcome`, `Completed` with its `findings_file` detail) into a public `judge_return(text: object, contract: AgentContract, cwd: Path) -> tuple[NodeResult, Mapping[str, object] | None]`, and have `_classify` call it. Every reason text stays as it is, so a headless session is judged exactly as before.
- [ ] `agent_reply.py`: `unwrap_agent_result(text: str) -> str` takes the reply out of the whole `Agent` result, by the form `plugin/instructions/agent_return_contract.md` → `## Reading a return` point 1 gives and `cli/templates/scripts/prompt-injection-screen.sh` → `pis_unwrap_vlines` already reads. Before the reply: whole-line `<tools-used-before-summary>…</tools-used-before-summary>` elements, at column 0 or indented by two spaces; at most one line opening `[harness: subagent output matched instruction-shaped pattern(s): `, indented by two spaces; blank lines among them; then a column-0 line opening `[Subagent hand-back]`. The reply is the lines after it with two leading spaces removed. After the reply: a column-0 `agentId: ` line and a `<usage>` block. When no notice preceded the frame, the reply's first non-blank line may be that notice, and it is dropped. A text with no frame is the reply as it stands.
- [ ] `agent_reply.py`: `judge_agent_result(text, contract, cwd) -> AgentReading`, a frozen dataclass of `result`, `return_document` and `reply`. An empty or blank text is `Failed("undelivered", "the agent returned nothing")`. A text with no return block that holds one of `session_stream.OVERLOAD_MARKERS` is `Failed("undelivered", …)` with that reason on one line. Anything else is `judge_return`'s over the reply, after each `<\` whose next character is not `"`, `/` or `\` has its backslash doubled, because Claude Code rewrites a control tag that way in a handed-back reply. `reply` is the unwrapped reply, with nothing doubled.
- [ ] `agent_reply.py`: a module docstring that states this under *"The rule:"*, says that no bash reader but the screen script's reads this form, and lists what is left out: a session's tool list and usage, which an `Agent` result does not carry.
- [ ] `test_agent_reply.py`: literal samples, never built by the code under test. A bare reply; a framed reply with its trailer; tools-used lines at both indents; the notice before the frame and as the reply's first line; two blocks, where the last one counts; prose after the block, which is `infra`; a schema failure; a neutralized `<\` inside a string value, whose value keeps both characters; a relative `findings_file` resolved against `cwd`; an API 529 text; an empty text; and a valid return whose prose mentions `Overloaded`, which is `Completed`.

**Deviations from plan:**

- `session_stream.py` also makes `return_block` public and moves clause 4's marker test and reason into `overload_failure`, so `agent_reply.py` shares both instead of repeating them. Every reason text is unchanged.
- **Assumption:** a text whose frame is present but whose shape is otherwise wrong (column-0 text in the reply, text after the trailer) is left as it stands, as `pis_unwrap_vlines` does, so it is judged `infra`. Reversible: one function decides it.
- **Assumption:** a framed result whose reply is blank is `undelivered` like an empty text. Reversible: one condition decides it.

**Verification:**

- For one return block, `judge_agent_result` over a framed result and `judge_session` over a stream carrying that block give equal `result` and equal `return_document`, asserted in `test_agent_reply.py`.
- The existing cases of `test_session_stream.py` pass with no expected value changed, and one new case calls `judge_return` directly.
- Each new test file opens with a docstring stating the rule it exists to enforce.
