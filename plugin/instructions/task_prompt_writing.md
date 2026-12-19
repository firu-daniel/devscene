# Writing a task prompt

How to write the task prompt that starts a harness run, whether it is dropped now or stored for later (an issue, a ticket, a file).

## Resolved values

| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |

## What, never how

The prompt says what the run should produce. How to produce it belongs to the run's planning phase. Leave out any suggested approach, mechanism, suspected cause or place to look, even one you have checked.

For each fact you are about to add, ask whether the run would find it by reading the repository. If it would, leave it out.

## The sections

Only the goal is mandatory. Add another section only when you have real content for it; never add one to fill the structure. Keep this order.

| Section | What it holds |
|---|---|
| `## Goal` | Opens with one plain sentence saying what the branch must deliver, starting with a verb: "Add…", "Fix…", "Remove…", "Change… so that…". Then, only where it helps, a short paragraph on the current behaviour (usual for a bug) or on why it matters. |
| `## Decided` | Decisions the user has made, and history that changes what the run should do and is not visible in the code, such as how an earlier run failed. |
| `## Leads` | Facts only web research can establish, already checked. |
| `## Constraints` | Real limits the run would otherwise break. |
| `## Not this branch's work` | Real exclusions, where the run could reasonably take the work on. |
| `## Done when` | Always last, and wanted whenever there is something to check: a list of conditions on behaviour that the run itself can prove before the branch is merged. |

- **The goal is stated, never left to be inferred** from a problem description.
- **The goal reads as work to do.** Never describe the finished state in the present tense: "The settings screen has a search field" reads as if the field already exists.
- **No sequence notes in the goal** ("this follows X", "comes before Y"). A dependency that changes what the run must do goes in `## Decided` or `## Constraints`, stated as that effect.
- **`## Decided` and `## Constraints` never carry a "how" the user did not decide.** Do not turn something you checked into a "must".
- **A case that must hold is a `## Done when` condition**, not a lead. A check that needs the merged branch, a real run or a person is not a condition: report it to the user instead.

## What the run cannot reach

A run reads this repository and nothing else. It cannot open the web, the issue tracker or this conversation.

- **Web facts:** check them now and write the fact itself under `## Leads`, without its URL. Never ask the run to look one up or re-check it. If you cannot check one, tell the user it is unchecked and leave it out.
- **Other work:** name it by branch name or merged title, which `git log` can find, never by a bare issue or pull request number.
- **Files under `.claude/`:** an unattended run cannot write them, and no run runs `/devscene:analyze`. Leave such a change out and report it as a step for the user after the merge.

## What stays out

- Where the work lands: no "work lands in `<directory>`" and no "edit this repository only". The run works out the scope.
- The branch name. Propose one beside the prompt, formed as `${CLAUDE_PLUGIN_ROOT}/commands/branch-prompt.md` → `## Steps`, step 2, describes.

## A prompt the user wrote

Free text is valid. Text with no section title, or text before the first one, is the goal, and a title may be inline (`Decided: …`). Do not report such a prompt as malformed or restructure it unless asked.

## Example

```markdown
## Goal

Add a search field to the settings screen that filters the visible settings as the user types.

Today a user scrolls the whole list to find one setting.

## Decided

- Search matches setting titles only, not their descriptions.

## Done when

- Typing text leaves only the settings whose title contains it, ignoring case.
- Clearing the field brings every setting back.
- A search with no match shows an empty state.
```

## Where the prompt is saved

Take the first that applies:

1. The place the user or the caller named.
2. The place and title format your saved memories or this project's own documents give for task prompts.
3. Neither: show the draft in your reply and ask the user where to save it. Once they answer, save it there and, if you have a persistent memory, record the place for next time.

Never save a prompt into `<state_dir>/autonomous_inbox/`: a file there starts a run. When the user wants the run started now, `/devscene:branch-prompt` is the route.
