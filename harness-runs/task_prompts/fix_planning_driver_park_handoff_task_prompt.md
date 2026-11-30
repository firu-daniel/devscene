The first real local run of script-driven planning on the Python driver (`devscene-planning-driver`, after #495/#496) went on a throwaway branch, `feat_config_unset_verb`, on 2026-11-30. These steps behaved as intended: a prompt-injection screen park, an edit and resume, the writer's own question park, a PAUSE dropped while the writer ran (the driver committed `Plan round 0 partial` and stopped with `next step: dispatch architecture_review plan_review`), the resume into both reviewers, round-0 convergence, and the hand-off into implementation.

Three findings came out of it. Part of #426's follow-ups. What each finding states about the run was observed during that test and is established fact.

## 1. Each park question is written twice

The writer's park, `question_2.md` (raised by `task-plan-writer (script-driven planning)`), carried each question's full text twice: once in the `## Q<k> — <text>` heading, then again as the section's body.

```
## Q1 — How should `npx devscene config unset <key>` treat a key that devscene.config.json must carry? … Which one?

How should `npx devscene config unset <key>` treat a key that devscene.config.json must carry? … Which one?
```

All three questions repeated this way. The prompt-injection screen's park in the same run (`question_1.md`) did not: its heading was a short decision line and the detail sat in the body.

**Leads:** the driver's ask park is written in `devscene-flow-host/src/devscene_flow_host/host/run_exits.py`, from the writer's return document's `questions`. The bash pilot's `pd_ask_park` (before #495) is the reference behaviour. Possibly the return carries one string per question, and the writer uses it both as the heading and as the body. Check what the channel format (`plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format`) expects for the heading, and whether the return schema has a separate short title.

## 2. An answered pair consumed before a pause is not archived at hand-off

1. The run parked on `question_2.md`, the answer `answer_2.md` was written, and the next launch's driver attached it to writer #2, which received it between the untrusted-data markers.
2. PAUSE was then honoured after that writer. A later launch resumed the walk, ran the reviewers, converged and handed off. The watcher logged:

```
2026-11-30T13:46:21 [watcher] planning driver handed off 'feat_config_unset_verb' (archived the answered pair(s) it consumed: none); launching the engine session
```

`question_2.md` and `answer_2.md` were still at the top level of the clarification directory after the engine session paused; only pair 1 (the screen park) was under `answered/`. The pair was consumed by the launch that paused, and the launch that handed off consumed nothing, so neither archived it.

The engine session did not visibly misuse it: it noted `answer_2 was screened` and went on to implementation. But a top-level answered pair is what a writer's Override 2(a), G.0 and the Phase D digest read, so a later writer dispatch could be handed it again.

**Leads:** the archiving is the watcher's, from the driver's `consumed:` stdout at hand-off (`autonomous-watcher.sh` → `planning_driver_run`). Possibly the consumed set has to be carried across a `stopped: pause` exit, either kept with the walk or archived at the pause the way `classify_run_exit` archives an engine session's pairs. Check what the bash pilot did with a pair consumed before a pause, and whether a park (`stopped: park`) has the same gap.

## 3. The engine session after hand-off calls its launch "resuming a parked run"

The engine session the watcher launched after the hand-off began with:

```
💬 Resuming a parked run: planning is done (P0, P1 and P3 are checked; answer_2 was screened), so next comes the implementation half.
```

The launch was the driver's hand-off, not a resume after a park. The last park had been answered two launches earlier, and a pause sat in between. The session then did the right thing, so this is a label, not a wrong action. It may show that the hand-off's fresh-launch prompt, or something the session reads (the registry record's resume fields, or the top-level answered pair from finding 2), presents the hand-off as a park resume.

**Leads:** what the session read to call it that. Possibly the same top-level `answer_2.md` as finding 2, in which case fixing 2 removes it. Otherwise look at the prompt `spawn_engine` gives the engine session after `planning_driver_run` returns 0.
