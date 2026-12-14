## Goal

Change the task-plan writer, the task-plan reviewer, the layer implementer and the branch reviewer so that agent, command and instruction files are written as direct instructions to the agent that reads them, and descriptive prose is stopped before it is merged.

On `feat_improvement_observations_driver`, one task added a 339-word section to a plugin instruction file. Most of it described what a script does, which no reader of the file acts on. A hand edit cut it to three instructions and the few facts they need. The plan had caused it: the task listed the script's behaviour as what the file "must describe", and the implementer followed the task. No review on that branch reported it.

## Decided

- **Task-plan writer:** a task that changes an agent, command or instruction file plans only what that file's reader must do, and the facts the reader needs to do it. How a script or another component behaves is background for the implementer, not text for the file. Where that behaviour needs recording, it belongs in developer documentation or in the code.
- **Task-plan reviewer:** it reports a task that asks for descriptive text no reader of the target file acts on.
- **Layer implementer:** the bar for instruction and command files rises to the one agent definitions already have: state the rule as a direct instruction, without the argument for it. Background facts in a task are not text to copy into the file.
- **Branch reviewer:** it reports text added to these files that no reader acts on, naming the text and what should replace it, if anything.
- **Severity:** both reviewers report these findings as Must Fix, because prose in these files keeps growing.
- Facts a reader needs to apply an instruction correctly stay, and so does every edge case. No word count, line budget or ratio is introduced.

## Not this branch's work

- Rewriting existing agent, command or instruction files that are wordy today.
- Documentation written for people, code comments, and run artifacts such as plans and reviews.

## Done when

- Each of the four agent definitions states its part of the rule above, once, as a direct instruction.
- No remaining text in the plugin allows an instruction or command file a looser bar than an agent definition.
- Both reviewer definitions grade such a finding Must Fix, and no severity rule elsewhere in the plugin grades it lower.
- The four definitions do not contradict one another on which files the rule covers or on what may stay in them.
- The text this branch adds to the plugin meets the rule itself.


