## Goal

Make the driver's `fixable: 0` park on the Run gates row always name the round and the test fix plan index of the plan the writer just committed, including when that index still reads as pending an answer. The user's answer then reaches that plan.

Today, when the committed index still reads as pending an answer, the park names the round before it (round 0 on round 1) and that round's index. The answer is paired with the wrong index, and the next answer-mode write never gets it.

## Done when

Each is shown by a test on this branch that drives the Run gates graph with a stubbed launcher and stubbed agents:

- An answer-mode write on round 1 that returns `fixable` `0` without the `Park answer consumed:` line never raises a park naming round 0 or another round's index, and does not repeat the write without end.
- With an earlier answered park of the same round naming the index path, a `fixable: 0` park still names that round and its index.
- The answer to a `fixable: 0` park reaches the next answer-mode write on the index the park named.
- The ordinary `fixable: 0` park, with no answer pending, names the same round and index as before, on round 1 and on a later round.

