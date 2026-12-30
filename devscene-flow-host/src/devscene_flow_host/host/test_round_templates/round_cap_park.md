<failed> rounds of the interactive tests have failed, so the run asks before it fixes the findings of the last one. They are in this list:

Test round: <index>

To end the interactive tests instead, do this before you answer: mark `<entry>` as `[-]` in this branch's ledger, in the `flow_progress` folder of the state directory, and commit that change.

## Q1 — Should the findings be fixed and the tests run again?

Any answer has that list fixed and runs the tests that are still open once more, unless `<entry>` is marked `[-]`. If that round fails too, the run asks again.
