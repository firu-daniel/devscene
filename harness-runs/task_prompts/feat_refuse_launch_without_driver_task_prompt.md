## Goal

Change the watcher so that a headless launch or resume whose run driver cannot start is a failed launch that names the cause and its remedy, instead of starting an engine session, and so that the run can be resumed once the cause is fixed.

Today such a launch logs one line and runs the whole task, user-review round or docs catalog run in one engine session. A resume over a finished task ledger with nothing left to do goes to an engine session too, although nothing is wrong. A run recorded as `failed` cannot be resumed today: `/devscene:branch-resume` refuses it, and dropping its task prompt again is refused because the branch exists.

## Decided

- 2026-12-19: there is no fallback to an engine session. A driver that cannot start is a failed launch that names the provisioning command.
- 2026-12-24: such a run can be resumed with `/devscene:branch-resume` once the cause is fixed. Until now it went on in an engine session, so without a way back a run stopped half way would be lost over an environment that takes one command to rebuild.
- 2026-12-24: a docs catalog run launched with `phases.docs` off, and a task run whose ledger cannot be read, are failed launches too. An engine session could do nothing useful with either.
- This work is unreleased. No fallback, setting or migration keeps the old behaviour.

## Not this branch's work

- Removing what no launch reaches any more: the engine session's launch code and prompts in the watcher, the driver hand-off at a ledger entry, and the text in the plugin's commands and instructions that only such a session reads. A later branch does it.
- Resuming a run that failed for any other reason, and starting a failed GitHub job again.
- Flows started from a terminal.

## Done when

- On each engine (task run, user-review round, docs catalog run), fresh or resumed, locally or in a GitHub job, a launch whose driver cannot start runs no agent session and is recorded as `failed`.
- Its one `failed` notification and its log line name the cause and what to do about it. For a missing or incomplete environment that is the command that builds or repairs it. For a docs catalog run with `phases.docs` off it is the setting, and for a ledger that cannot be read it is the file.
- In a GitHub job, such a launch is not retried automatically.
- For a local run, once the cause is fixed, `/devscene:branch-resume` starts such a run again. It continues where it stood, or from its beginning when it had not started, and repeats no finished work.
- An answer a person had given before the refused launch is still delivered after the resume.
- Resumed before the cause is fixed, the run fails again with the same message and can still be resumed.
- `/devscene:branch-status` says that such a run was not launched, why, and how to go on.
- A task run resumed over a finished ledger with nothing left to do ends as `completed` with no agent session.
- A launch whose driver can start behaves as today, and so do parks, pauses, STOP, the kill switch, the usage gate and the stall watchdog.
- What the watcher's tests check today is still checked, on launches that take the driver. A test goes only where the behaviour it covers is gone.
- The documentation, and the message `doctor` gives for a missing environment, no longer say that a run goes to an engine session when the driver cannot start. They say that the launch fails, and how to recover.
