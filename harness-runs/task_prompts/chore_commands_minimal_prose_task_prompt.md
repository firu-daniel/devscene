## Goal

Revise every file under `plugin/commands/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files (`## Minimal prose — every line carries a rule`): cut every line no named reader needs, and restate as a direct instruction any rule that is carried by its argument.

The bar only binds text a change writes, so prose that predates it has never been checked against it. Files already in good shape stay as they are: a file left unchanged is a valid outcome, and no cut is made just to show progress.



## Decided

- A test that pins a phrase this branch cuts changes with the cut, unless the phrase is a literal another file quotes.

## Constraints

- Behaviour does not change: every instruction, fact and edge case a reader needs to act stays, reworded or not.
- Every literal another file quotes or cites stays byte-identical: wire strings, return-field names, sentinel lines, and every heading cited as `file → ## Heading`.

## Not this branch's work

- Prose in any other plugin directory, and in the conventions documents and templates outside `plugin/`.

## Done when

- The type check and the whole test suite pass.
- Every string, field name and cited heading another file quotes from the files in scope is still present in them, byte-identical.
- The branch's task plan names every file in scope, either with its cuts or as kept unchanged.

