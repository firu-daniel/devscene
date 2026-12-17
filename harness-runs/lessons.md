# Lessons ledger

**What this is.** One-line rules distilled from defects that got past every automated gate on a branch and were caught only by a human's hands-on review of the finished work. An agent that plans work or grades it reads this file **before it starts** — before a plan is drafted, before a review is graded — and an entry here carries the same force as a rule in one of the project's own conventions documents, so a plan that re-plans a lesson fails its review and the agent writing it checks its own draft against the ledger before handing it over. The other end of the loop is the fix step: the agent that turns a hands-on review into a fix plan is the ledger's only writer, and it appends there once per review round. The file lives in the run-artifact tree rather than beside the agent configuration so that an unattended headless run can append to it, and it is resolved against the checkout the run is executing in — never against a fixed path, or a run in a second working copy appends its lesson to the wrong branch.

**This ledger is appended to and never rewritten.** A new lesson is added as one line under the section it belongs to; a rule taught again by a second branch gains that branch in its attribution instead of being duplicated, so grep before adding; and a rule later codified into a conventions document keeps its line here with a pointer to that document appended. Nothing is edited away, reordered or truncated: the file accumulates over the whole life of the project, it is the only copy of that history, and an overwrite destroys it.

**Entry shape.** One line per lesson — the rule in the imperative, then the branches that taught it:

```markdown
- **[the rule, in one line]** _(taught by: [branch], [branch])_ — codified in [conventions document] §[section]
```

---

## Layer ownership

_The entry below is a worked example, not a lesson from this project — delete it, or replace it with the project's own first lesson._

- **A unit in the outermost layer never reaches the innermost one directly: it calls through the layer between, so the logic has one place to live and one place to be tested.** _(taught by: feat/recent_searches_panel, feat/search_result_pagination)_ — codified in the layering conventions document §Call flow

_[Add headings of your own as themes emerge — one per recurring theme — and file each new lesson under the heading it belongs to.]_

## Adopter-facing documentation

- **Every command an adopter is meant to run sits in a fenced block, one command per line; never inline it, join two with prose, or cut its block when compacting a document.** _(taught by: feat_readme_summary_compact_llms_txt)_

- **Name an adopter-facing surface with the term adopters already arrive with, never the project's own internal vocabulary: rename the prose and add an alias for the flag, and never the configuration key, tool name, check id or any other wire identifier.** _(taught by: feat_docs_catalog_retrieval)_

- **A rename declared breaking ships no compatibility path: no fallback to the old value, no repair of a file an earlier release wrote, and no sentence that names the old value or says a name changed; adopters migrate by hand.** _(taught by: chore_devscene_github_surface)_

- **A remedy never sends an adopter to a place the CLI refuses: derive the advice from the same predicate as the refusal.** _(taught by: feat_init_upgrade)_

- **When two halves ship at one version, an upgrade refuses a mismatch before writing anything; a warning after the write leaves them split.** _(taught by: feat_init_upgrade)_

- **A version-mismatch remedy moves the older half forward and never pins the newer half back.** _(taught by: feat_init_upgrade)_

## Evidence and measurement

- **A figure measured under a test stub or a fixture-sized corpus never justifies a design decision: the branch that makes the decision also ships the gate step that produces the real-shape figure, and the decision cites that step rather than the stub.** _(taught by: feat_docs_catalog_retrieval)_

- **A feature that ships as "not yet measured" ships the seam that will measure it — opt-in, off by default, behind an environment variable rather than a configuration key, so the follow-up evaluation has data to start from and an adopter who declines gains no new surface.** _(taught by: feat_docs_catalog_retrieval)_

- **A decision rule's outcome is a proposal to the maintainer, not a settled future: record the verdict and the change it names, but never write the change into other documents as pending work until the maintainer has decided to execute it.** _(taught by: feat_arm_a_real_catalog_measurement)_

- **A wall-clock figure in a document of record is never one a run measured inside its own session: record figures taken by hand, outside any headless session, on an otherwise idle machine. A plan never makes repeated in-run timing runs its acceptance evidence.** _(taught by: chore_test_suite_run_time)_

- **Attribute a measured effect to one rule family only after a control run that removes that family alone; a re-take that leaves another candidate source in place is not a control.** _(taught by: fix_linux_sandbox_sibling_glob_trio)_

- **A measurement script stores and reports every reading in full; truncation belongs to a display, never to the record a verdict is read from.** _(taught by: fix_linux_sandbox_sibling_glob_trio)_

- **When a change makes one run's sessions overlap, the run's headline time is the union of their intervals, never their sum; cost and tokens stay summed, and any summed time is labelled as such beside it.** _(taught by: feat_script_driven_planning_pilot)_

- **Grade a write probe on what reached the disk, never on the call's exit status. "Call succeeded, nothing on disk" is an outcome of its own and never reads as "refused".** _(taught by: fix_linux_sandbox_sibling_glob_trio)_

- **When a check moves to reading a field one producer writes, the same change makes every path that stands in for that producer (a probe's setup, a fixture helper) write the field too.** _(taught by: fix_linux_detached_gate_run)_

- **Before a strict parser accepts text a host tool adds to a result, check every position the tool can put it and whether the tool also rewrites the payload; recorded runs prove only the placements they captured.** _(taught by: fix_injection_verdict_tools_used_prefix)_

## Unattended control loops

- **A process that turns off a shared switch another actor can turn on must check the enabling condition again after switching it off, and switch it back on if needed, so an enable that races its check is never undone.** _(taught by: feat_remote_execution_github_actions)_

- **Every automatic retry in an unattended path is bounded by a count or a deadline. When the bound is reached, send exactly one notification naming the error and the manual way on, then stop retrying.** _(taught by: feat_remote_execution_github_actions)_

- **State held only in an expiring store (an artifact, a cache) must be reported plainly as expired when it expires, and never treated as absent or as a fresh start.** _(taught by: feat_remote_execution_github_actions)_

- **A new execution environment must state, for every configurable phase, whether that phase runs there. A phase switched off in this repository is not thereby unsupported for every adopter.** _(taught by: feat_remote_execution_github_actions)_

- **A recovery for an unattended run's failure covers every execution mode the failure reaches, the local watcher and the remote job alike. Leaving a mode out is a question to the user before the plan ships, never a documented residual.** _(taught by: fix_linux_sandbox_deny_placeholders)_

- **An opt-in switch for a run behaviour whose benefit holds in every execution mode is one every mode reads, such as a committed configuration key, and any machine-specific path it needs is derived at run time from where the run already loads it, never configured.** _(taught by: feat_script_driven_planning_pilot)_

- **An unattended driver retries a unit's infrastructure-class failure (a stall, a crashed or unresolved session) alone and a bounded number of times before parking; only a failure the agent itself reported parks at once.** _(taught by: feat_script_driven_planning_pilot)_

- **A failed deterministic step (a commit, a ledger flip) parks so that answering it re-runs that step alone, with the park raised by that step and never fed to an agent as a ruling; it never re-enters its loop at the first step.** _(taught by: feat_graphscene_function_nodes)_

- **A resume decision checks the saved walk for a parked step before it reads the ledger as "all done": a tick that rides a commit does not mean the steps after that commit have run.** _(taught by: feat_commit_push_tick)_

- **A script that edits a file before an operation it can be interrupted in restores the edit on INT, TERM and HUP as well as on refusal, but only while the operation has provably not landed.** _(taught by: feat_commit_push_tick)_

- **A park the run cannot honour on resume is not a park: an outcome the next drive would refuse again fails the run instead of offering a re-run.** _(taught by: feat_commit_push_tick)_

- **A park is left only by its answer: a resume decision never re-runs or drops an unanswered park, whatever the ledger says; it stops as still parked and runs nothing.** _(taught by: feat_commit_push_tick)_

- **A unit's tick never lands without its work: a commit requires work unless the run knows every layer of the unit closed without any, an unknown history (a resumed step in a new job) counts as work owed, and a no-work refusal redoes the unit instead of parking at the commit.** _(taught by: feat_entry_loops_budget_stop)_

- **An answered park is archived only once the unit it rules on has landed: a park or a pause that re-runs that unit leaves the answer where the re-run reads it.** _(taught by: feat_phase_a_implementation)_


## Trust checks

- **When a trust check meets a file an actor outside your control creates on every run, accept only its provably inert shape (regular, empty, not a link, its enabling setting off) and keep refusing every other shape; never widen to "present is fine".** _(taught by: fix_linux_sandbox_sibling_glob_trio)_

- **Never drop a protection because another route "can already" reach the same target until that route is measured, and close every route the drop opens, file tools included, before relying on downstream checks.** _(taught by: fix_linux_sandbox_sibling_glob_trio)_

- **An unsandboxed script takes its mode and the path of every trust input from a record the session cannot write, such as the run registry, and never from the argument's shape or an environment variable.** _(taught by: fix_linux_detached_gate_run)_

- **Refuse what an unattended run must never do in every execution mode, local and job alike; never gate that refusal on the one mode whose credential happens to be unable to do it.** _(taught by: fix_run_job_credential_exposure)_

## Remote and branch-scoped operations

- **A command scoped to one branch reads and writes that branch's state only: never create a working copy, record or sync for any other branch as a side effect.** _(taught by: feat_forge_run_triggers)_

- **Act on remote state where it lives: when the remote accepts an action directly, send it there, and never build a local copy, record or relay just to forward it.** _(taught by: feat_forge_run_triggers)_

- **A script that creates a temporary working copy or branch removes it on every exit path, success and failure alike, and never removes one it did not create.** _(taught by: feat_forge_run_triggers)_

- **Never refuse a person's input because a run is in flight when that input stays stored where it was given: accept it, say when it will be acted on, and have the run's end pick it up, so nobody has to watch for the run to finish and resubmit.** _(taught by: feat_forge_run_control)_

- **A collector fired by one event gathers every pending item from every authorised author since the last consumed point, and deduplicates by the ids earlier rounds recorded. It never takes only the item or the actor that fired it.** _(taught by: feat_forge_run_control)_

- **Let an input's type or state decide only whether it triggers an action, never whether its text is kept: collect what every authorised person wrote, under any state, and let the non-triggering kinds ride along with the next triggered action.** _(taught by: feat_forge_run_control)_

## Ports and parallel implementations

- **A client-visible divergence from the implementation being ported is justified only by a task-prompt exclusion or an entry-point deferred-work marker naming what reverts it; a test-file comment or a code comment is never an exclusion basis.** _(taught by: feat_docs_retrieval_python_backend)_

- **When code deliberately produces an edge value (a lone surrogate, NaN, an oversize integer), add a case that carries it through every transport's serializer to the client, not only through the producing function.** _(taught by: feat_docs_retrieval_python_backend)_

- **A shim that makes one engine read a shared contract as another engine does lists the constructs it supports and refuses every other one, naming where it occurs. It never passes an unhandled construct through untranslated.** _(taught by: feat_graphscene_graph_model)_

- **Before code consumes a field of another component's type, read how that type's existing consumers use it, and test with the values its producer actually emits; never infer a field's meaning from its name or feed it a literal stand-in.** _(taught by: feat_flow_host_claude_executor)_

- **Name a ported limit by what the new code measures, never by the original's concern it resembles: a deadline on a run's total time is a run timeout, and inactivity is detected only by the component that sees the activity.** _(taught by: feat_graphscene_execution_rules)_

- **A port keeps every output the original produced, and keeps it when the original produced it: live log lines, narration lines and observations included. Moving an output from live to end-of-session, or dropping one, is a divergence the task prompt must name.** _(taught by: feat_planning_driver_python_cutover)_

## Tests and tree guards

- **Register a tree guard only when its test can be run by the single-file command of every layer whose files its `covers` glob matches. A test in another runner's package stays in that package's suite and is never registered as a guard over other layers' paths.** _(taught by: feat_planning_driver_python_cutover)_

- **A static check guarding a "must route to X" rule fails when the guarded outcome routes anywhere else or is missing, never only when it reaches X wrongly.** _(taught by: feat_commit_push_tick)_

- **When a test suite would otherwise wait out a real retry backoff, read that backoff from a test-only environment override capped at the production value, and have the end-to-end suites set the override to 0.** _(taught by: feat_planning_driver_python_cutover)_

## Agent prose

- **State a new behaviour once, in the section that decides it, and cite it from everywhere else; never re-walk in prose the cases that other arms or sections already route.** _(taught by: fix_run_gates_answered_park_resume, feat_structured_outputs_unit_loop)_ — codified in `.claude/context/plugin.md` §Writing agent prose

- **When an agent definition has to give back words to hold its word count, cut restatement or rationale, never a definition or edge case the agent acts on.** _(taught by: fix_run_gates_answered_park_resume)_

- **Keep a machine-read contract the model never acts on, such as a JSON schema only a script or test validates, in a plugin file outside the agent definition. The definition carries only the prose the agent writes from, and a static check holds that prose to the file.** _(taught by: feat_structured_planning_agent_outputs)_

- **A shared instruction module carries only what its runtime reader acts on. Authoring rules for maintainers live in a maintainer-facing document outside the plugin.** _(taught by: feat_structured_planning_agent_outputs)_

- **A value a script or graph may route on (an outcome, a key, an id) is one token with no space; when it is carried over from an old literal, keep the literal's words and drop its spacing.** _(taught by: feat_structured_outputs_unit_loop)_

- **When a change makes agent definitions state one rule in two places, such as a checklist and a table, the same change ships the static check that holds the two aligned.** _(taught by: feat_must_fix_definition)_

- **Read a block several files carry as their own copies against the minimal-prose bar like any other text: a copy elsewhere is a reason to make the same change in every copy, never a reason to keep the sentence.** _(taught by: chore_writer_agents_minimal_prose)_

- **A plan that keeps a sentence under the minimal-prose bar names the reader who would reach the wrong answer without it; "shared", "pinned" or "never edit" is not a reason.** _(taught by: chore_writer_agents_minimal_prose)_

- **Never declare a `## Resolved values` token the file's body does not use: drop the row instead of adding a sentence saying it is unused.** _(taught by: chore_writer_agents_minimal_prose)_

## Code structure

- **A text template a program renders (a markdown document, a prompt) ships as its own file of package data, read through the package's resource API. Never hold it as string literals joined in code; only the values substituted into it stay in code.** _(taught by: feat_setup_ledger)_

_Written by `autonomous-sdlc-harness init`, and yours from there on: a re-run never touches a ledger that already exists._
