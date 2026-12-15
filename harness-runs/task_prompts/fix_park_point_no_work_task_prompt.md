## Goal

Fix the unit loop so that a park-point unit whose change is already on the branch tip lands its readiness tick without parking on `no_work`.

Today such a unit loops and parks. The implementer checks `HEAD`, finds the person's change there, changes no file and returns `implemented`, as `layer-implementer`'s contract tells it to. That contract says the commit step then "lands the readiness index alone". But the commit is made with `--require-work`, so the wrapper refuses the index-only commit, the commit node returns `no_work`, the unit is redone from `pick` with the same result, and the run parks asking how the A loop should continue. The question gives the person no way forward.

## Decided

- Keep the guarantee `--require-work` gives, which came with `feat_commit_push_tick`: a resumed walk never ticks a unit whose work was lost. Only a park-point unit whose change has landed may commit without a work file.
- Give that case its own implementer outcome, beside `prohibited` and `already_passing`, rather than reusing `implemented`. Settle the name in planning; `waiting_answer` and `waiting_user_owed` were suggested.
- This covers both park-point kinds the plans produce: a workflow park point (`### Workflow change (applied by hand)`), and a maintainer-step park such as a re-lock, a provisioning step, a symlink or a file mode, which task prompts ask for with "park and name the exact command".
- 2026-12-15: a maintainer-step park point is this repository's own case. No plan-writer marker or other adopter-facing rule is added for it, and the host does not try to tell a park point from an ordinary unit; the risk that an implementer closes an ordinary unit with the new outcome is accepted.
- How the gap showed up: in `refactor_python_workspace_layout`, Task 3 ("Re-lock park point: the workspace's root uv.lock is committed on the branch") parked on its maintainer step as planned. After the maintainer committed the lock and answered, the unit returned `implemented` twice, the commit found no work file both times, and the run parked again. The maintainer got past it by running the commit wrapper's `--unit task` form by hand without `--require-work` and answering the second park. That route is a workaround, not the fix.

## Done when

- A workflow park point whose stated change is on `HEAD` closes with its readiness entry ticked, and no `no_work` park is raised.
- A maintainer-step park point whose change is on `HEAD` closes the same way.
- A park point whose change is not on `HEAD` still parks with the request naming the person's step, as today.
- An ordinary unit that reports `implemented` with no work file still gets `no_work`.
- A drive resumed past `pick` still requires work for the unit it re-enters.


