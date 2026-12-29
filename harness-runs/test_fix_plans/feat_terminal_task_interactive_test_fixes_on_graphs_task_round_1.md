# Test Fix Plan: feat_terminal_task_interactive_test_fixes_on_graphs — task round 1

## Context

- **Branch:** `feat_terminal_task_interactive_test_fixes_on_graphs`
- **Test log:** `harness-runs/test_run_logs/feat_terminal_task_interactive_test_fixes_on_graphs/task_round_1.log`
- **Summary:** the typecheck gate passed; the test gate failed only on leg `13j devscene-flow-host tests`, with `486 failed, 12194 passed, 2 skipped`: 484 cases stop at `pick` over the index of a gate round that has no plan yet, and 2 compare a route table that lacks the new flow.

The 486 failing cases belong to 124 test functions. Each function has its own finding, which lists its failing cases.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop; `[ ]` markers elsewhere are informational only. Findings 1 and 2 are independent one-line edits. Finding 3 is the suspected root cause of Findings 4 to 124.

1. [x] **Finding 1** — Expect the interactive-test fix flow in the `already_passing` route table. _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Expect the interactive-test fix flow in the `park_point_landed` route table. _(layer: devscene-flow-host)_
3. [x] **Finding 3** — Refuse a missing index at `pick` only when the last commit holds it. _(layer: devscene-flow-host)_
4. [x] **Finding 4** — Let the task gates go on after an answered finding is fixed. _(layer: devscene-flow-host)_
5. [x] **Finding 5** — Round planning: a failed round passes on both routes. _(layer: devscene-flow-host)_
6. [x] **Finding 6** — Round planning: the gates' commits leave the user's files out. _(layer: devscene-flow-host)_
7. [x] **Finding 7** — Round planning: a kill at the tick of `RG`. _(layer: devscene-flow-host)_
8. [x] **Finding 8** — Task planning: a failed round passes on both routes. _(layer: devscene-flow-host)_
9. [x] **Finding 9** — Task planning: a kill at a fix waits for its gate round. _(layer: devscene-flow-host)_
10. [ ] **Finding 10** — Task gates agreement: two findings and a pass in round 2. _(layer: devscene-flow-host)_
11. [ ] **Finding 11** — Task gates agreement: a review that fails once. _(layer: devscene-flow-host)_
12. [ ] **Finding 12** — Task gates agreement: an unusable return. _(layer: devscene-flow-host)_
13. [ ] **Finding 13** — Task gates agreement: a fix with no work. _(layer: devscene-flow-host)_
14. [ ] **Finding 14** — Task gates agreement: a fix that is already passing. _(layer: devscene-flow-host)_
15. [ ] **Finding 15** — Task gates agreement: the writer's questions. _(layer: devscene-flow-host)_
16. [ ] **Finding 16** — Task gates agreement: a blocker of the writer. _(layer: devscene-flow-host)_
17. [ ] **Finding 17** — Task gates agreement: a blocker of the reviewer. _(layer: devscene-flow-host)_
18. [ ] **Finding 18** — Task gates agreement: a blocker of a finding's implementer. _(layer: devscene-flow-host)_
19. [ ] **Finding 19** — Task gates agreement: an authorised fix. _(layer: devscene-flow-host)_
20. [ ] **Finding 20** — Task gates agreement: a review that fails five times. _(layer: devscene-flow-host)_
21. [ ] **Finding 21** — Task gates agreement: one session from prompt to passed gates. _(layer: devscene-flow-host)_
22. [ ] **Finding 22** — Task gates interruptions: an uninterrupted run. _(layer: devscene-flow-host)_
23. [ ] **Finding 23** — Task gates interruptions: a session cut at an agent. _(layer: devscene-flow-host)_
24. [ ] **Finding 24** — Task gates interruptions: a headless drive killed at an agent. _(layer: devscene-flow-host)_
25. [ ] **Finding 25** — Task gates interruptions: a run killed at a commit. _(layer: devscene-flow-host)_
26. [ ] **Finding 26** — Task gates interruptions: a round a session was cut at. _(layer: devscene-flow-host)_
27. [ ] **Finding 27** — Task gates interruptions: a verdict over a user's file. _(layer: devscene-flow-host)_
28. [ ] **Finding 28** — Task gates interruptions: a round a killed drive left. _(layer: devscene-flow-host)_
29. [ ] **Finding 29** — Task gates interruptions: a stop while a round runs. _(layer: devscene-flow-host)_
30. [ ] **Finding 30** — Task gates interruptions: a stop while an agent is out. _(layer: devscene-flow-host)_
31. [ ] **Finding 31** — Task gates interruptions: three overloaded returns. _(layer: devscene-flow-host)_
32. [ ] **Finding 32** — Task gates interruptions: a question left open. _(layer: devscene-flow-host)_
33. [ ] **Finding 33** — Task gates interruptions: a run cut at the writer with an answer. _(layer: devscene-flow-host)_
34. [ ] **Finding 34** — Task gates interruptions: a refused commit. _(layer: devscene-flow-host)_
35. [ ] **Finding 35** — Task gates interruptions: a held push. _(layer: devscene-flow-host)_
36. [ ] **Finding 36** — Task gates interruptions: a workflow change. _(layer: devscene-flow-host)_
37. [ ] **Finding 37** — Task gates interruptions: a passed run started again. _(layer: devscene-flow-host)_
38. [ ] **Finding 38** — Task gates, user's changes: before the gates. _(layer: devscene-flow-host)_
39. [ ] **Finding 39** — Task gates, user's changes: while a round runs. _(layer: devscene-flow-host)_
40. [ ] **Finding 40** — Task gates, user's changes: between two fixes. _(layer: devscene-flow-host)_
41. [ ] **Finding 41** — Task gates, user's changes: in the plan's own files. _(layer: devscene-flow-host)_
42. [ ] **Finding 42** — Task gates, user's changes: a file the implementer changed too. _(layer: devscene-flow-host)_
43. [ ] **Finding 43** — Task gates, user's changes: a finding edited at a refused commit. _(layer: devscene-flow-host)_
44. [ ] **Finding 44** — Task gates, user's changes: the index edited between two fixes. _(layer: devscene-flow-host)_
45. [ ] **Finding 45** — Task gates, user's changes: a tick set by hand. _(layer: devscene-flow-host)_
46. [ ] **Finding 46** — Task gates, user's changes: what is put back after a cut. _(layer: devscene-flow-host)_
47. [ ] **Finding 47** — Task gates, user's changes: a file added to the review folder. _(layer: devscene-flow-host)_
48. [ ] **Finding 48** — Task gates, user's changes: an edit before a session takes over. _(layer: devscene-flow-host)_
49. [ ] **Finding 49** — Task gates, user's changes: an edit while an agent is out. _(layer: devscene-flow-host)_
50. [ ] **Finding 50** — Task gates, user's changes: an edited task prompt. _(layer: devscene-flow-host)_
51. [ ] **Finding 51** — Task gates, user's changes: an unsafe task prompt edit. _(layer: devscene-flow-host)_
52. [ ] **Finding 52** — Review gates agreement: two findings and a pass in round 2. _(layer: devscene-flow-host)_
53. [ ] **Finding 53** — Review gates agreement: a plan review that fails once. _(layer: devscene-flow-host)_
54. [ ] **Finding 54** — Review gates agreement: a layer review that fails twice. _(layer: devscene-flow-host)_
55. [ ] **Finding 55** — Review gates agreement: an unusable return. _(layer: devscene-flow-host)_
56. [ ] **Finding 56** — Review gates agreement: a fix closed without work. _(layer: devscene-flow-host)_
57. [ ] **Finding 57** — Review gates agreement: a reviewed fix already on the branch. _(layer: devscene-flow-host)_
58. [ ] **Finding 58** — Review gates agreement: the writer's questions. _(layer: devscene-flow-host)_
59. [ ] **Finding 59** — Review gates agreement: a blocker of the writer. _(layer: devscene-flow-host)_
60. [ ] **Finding 60** — Review gates agreement: a blocker of the plan's reviewer. _(layer: devscene-flow-host)_
61. [ ] **Finding 61** — Review gates agreement: a blocker about a fix. _(layer: devscene-flow-host)_
62. [ ] **Finding 62** — Review gates agreement: an authorised fix. _(layer: devscene-flow-host)_
63. [ ] **Finding 63** — Review gates agreement: a plan review that fails five times. _(layer: devscene-flow-host)_
64. [ ] **Finding 64** — Review gates agreement: a layer whose reviews fail five times. _(layer: devscene-flow-host)_
65. [ ] **Finding 65** — Review gates agreement: a workflow change made by hand. _(layer: devscene-flow-host)_
66. [ ] **Finding 66** — Review gates agreement: a refused commit. _(layer: devscene-flow-host)_
67. [ ] **Finding 67** — Review gates agreement: a commit that finds no work. _(layer: devscene-flow-host)_
68. [ ] **Finding 68** — Review gates agreement: a held push. _(layer: devscene-flow-host)_
69. [ ] **Finding 69** — Review gates agreement: one session from review file to passed gates. _(layer: devscene-flow-host)_
70. [ ] **Finding 70** — Review gates interruptions: an uninterrupted round. _(layer: devscene-flow-host)_
71. [ ] **Finding 71** — Review gates interruptions: a session cut at an agent. _(layer: devscene-flow-host)_
72. [ ] **Finding 72** — Review gates interruptions: a headless drive killed at an agent. _(layer: devscene-flow-host)_
73. [ ] **Finding 73** — Review gates interruptions: a fix with failed reviews. _(layer: devscene-flow-host)_
74. [ ] **Finding 74** — Review gates interruptions: a round killed at a commit. _(layer: devscene-flow-host)_
75. [ ] **Finding 75** — Review gates interruptions: a round a session was cut at. _(layer: devscene-flow-host)_
76. [ ] **Finding 76** — Review gates interruptions: a verdict over a user's file. _(layer: devscene-flow-host)_
77. [ ] **Finding 77** — Review gates interruptions: a round a killed drive left. _(layer: devscene-flow-host)_
78. [ ] **Finding 78** — Review gates interruptions: a stop while a round runs. _(layer: devscene-flow-host)_
79. [ ] **Finding 79** — Review gates interruptions: a stop while an agent is out. _(layer: devscene-flow-host)_
80. [ ] **Finding 80** — Review gates interruptions: a pause while a plan agent is out. _(layer: devscene-flow-host)_
81. [ ] **Finding 81** — Review gates interruptions: three overloaded returns. _(layer: devscene-flow-host)_
82. [ ] **Finding 82** — Review gates interruptions: a question left open. _(layer: devscene-flow-host)_
83. [ ] **Finding 83** — Review gates interruptions: a round cut at the writer with an answer. _(layer: devscene-flow-host)_
84. [ ] **Finding 84** — Review gates interruptions: a refused commit. _(layer: devscene-flow-host)_
85. [ ] **Finding 85** — Review gates interruptions: a held push. _(layer: devscene-flow-host)_
86. [ ] **Finding 86** — Review gates interruptions: a workflow change. _(layer: devscene-flow-host)_
87. [ ] **Finding 87** — Review gates row: a failure planned, fixed, reviewed and gated again. _(layer: devscene-flow-host)_
88. [ ] **Finding 88** — Review gates row: a function's failure asked and answered. _(layer: devscene-flow-host)_
89. [ ] **Finding 89** — Review gates row: earlier answers stay out of round 2. _(layer: devscene-flow-host)_
90. [ ] **Finding 90** — Review gates row: the given round beside a newer review file. _(layer: devscene-flow-host)_
91. [ ] **Finding 91** — Review gates, user's changes: before the gates. _(layer: devscene-flow-host)_
92. [ ] **Finding 92** — Review gates, user's changes: during the interactive tests. _(layer: devscene-flow-host)_
93. [ ] **Finding 93** — Review gates, user's changes: between two calls. _(layer: devscene-flow-host)_
94. [ ] **Finding 94** — Review gates, user's changes: between two fixes. _(layer: devscene-flow-host)_
95. [ ] **Finding 95** — Review gates, user's changes: when a verdict is kept. _(layer: devscene-flow-host)_
96. [ ] **Finding 96** — Review gates, user's changes: in the plan's own files. _(layer: devscene-flow-host)_
97. [ ] **Finding 97** — Review gates, user's changes: in another gate's plan. _(layer: devscene-flow-host)_
98. [ ] **Finding 98** — Review gates, user's changes: a file the implementer changed too. _(layer: devscene-flow-host)_
99. [ ] **Finding 99** — Review gates, user's changes: a finding edited at a refused commit. _(layer: devscene-flow-host)_
100. [ ] **Finding 100** — Review gates, user's changes: a fix's review edited at a refused commit. _(layer: devscene-flow-host)_
101. [ ] **Finding 101** — Review gates, user's changes: a failed review edited before the redo. _(layer: devscene-flow-host)_
102. [ ] **Finding 102** — Review gates, user's changes: the index edited between two fixes. _(layer: devscene-flow-host)_
103. [ ] **Finding 103** — Review gates, user's changes: a tick set by hand. _(layer: devscene-flow-host)_
104. [ ] **Finding 104** — Review gates, user's changes: what is put back after a cut. _(layer: devscene-flow-host)_
105. [ ] **Finding 105** — Review gates, user's changes: a file added to a review folder. _(layer: devscene-flow-host)_
106. [ ] **Finding 106** — Review gates, user's changes: an edit after a killed call. _(layer: devscene-flow-host)_
107. [ ] **Finding 107** — Review gates, user's changes: an edit before a session takes over. _(layer: devscene-flow-host)_
108. [ ] **Finding 108** — Review gates, user's changes: an edit while an agent is out. _(layer: devscene-flow-host)_
109. [ ] **Finding 109** — Review gates, user's changes: an edited input. _(layer: devscene-flow-host)_
110. [ ] **Finding 110** — Review gates, user's changes: an unsafe input edit. _(layer: devscene-flow-host)_
111. [ ] **Finding 111** — Review gates, user's changes: an input edited at a question. _(layer: devscene-flow-host)_
112. [ ] **Finding 112** — Review gates, user's changes: a newer review file. _(layer: devscene-flow-host)_
113. [ ] **Finding 113** — Review gates, user's changes: a newer review file at a question. _(layer: devscene-flow-host)_
114. [ ] **Finding 114** — Review round: a failed round's agents and the next gate round. _(layer: devscene-flow-host)_
115. [ ] **Finding 115** — Round observations: each kind of entry once. _(layer: devscene-flow-host)_
116. [ ] **Finding 116** — Round observations: the entries of every part. _(layer: devscene-flow-host)_
117. [ ] **Finding 117** — Round observations: a round taken over from a killed drive. _(layer: devscene-flow-host)_
118. [ ] **Finding 118** — Round starts: a newer file during the interactive tests. _(layer: devscene-flow-host)_
119. [ ] **Finding 119** — Round starts: a newer file during the gates. _(layer: devscene-flow-host)_
120. [ ] **Finding 120** — Round starts: a second round's gates hold nothing earlier. _(layer: devscene-flow-host)_
121. [ ] **Finding 121** — Round starts: one command to the round's end. _(layer: devscene-flow-host)_
122. [ ] **Finding 122** — Round starts: a newer round a headless run starts. _(layer: devscene-flow-host)_
123. [ ] **Finding 123** — Round starts: a finished round leaves everything committed. _(layer: devscene-flow-host)_
124. [ ] **Finding 124** — Task run: a failed round's agents and the next round. _(layer: devscene-flow-host)_

## Must Fix

### 1. Expect the interactive-test fix flow in the `already_passing` route table
→ [finding_1.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_1.md)

### 2. Expect the interactive-test fix flow in the `park_point_landed` route table
→ [finding_2.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_2.md)

### 3. Refuse a missing index at `pick` only when the last commit holds it
→ [finding_3.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_3.md)

### 4. Let the task gates go on after an answered finding is fixed
→ [finding_4.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_4.md)

### 5. Round planning: a failed round passes on both routes
→ [finding_5.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_5.md)

### 6. Round planning: the gates' commits leave the user's files out
→ [finding_6.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_6.md)

### 7. Round planning: a kill at the tick of `RG`
→ [finding_7.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_7.md)

### 8. Task planning: a failed round passes on both routes
→ [finding_8.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_8.md)

### 9. Task planning: a kill at a fix waits for its gate round
→ [finding_9.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_9.md)

### 10. Task gates agreement: two findings and a pass in round 2
→ [finding_10.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_10.md)

### 11. Task gates agreement: a review that fails once
→ [finding_11.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_11.md)

### 12. Task gates agreement: an unusable return
→ [finding_12.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_12.md)

### 13. Task gates agreement: a fix with no work
→ [finding_13.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_13.md)

### 14. Task gates agreement: a fix that is already passing
→ [finding_14.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_14.md)

### 15. Task gates agreement: the writer's questions
→ [finding_15.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_15.md)

### 16. Task gates agreement: a blocker of the writer
→ [finding_16.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_16.md)

### 17. Task gates agreement: a blocker of the reviewer
→ [finding_17.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_17.md)

### 18. Task gates agreement: a blocker of a finding's implementer
→ [finding_18.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_18.md)

### 19. Task gates agreement: an authorised fix
→ [finding_19.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_19.md)

### 20. Task gates agreement: a review that fails five times
→ [finding_20.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_20.md)

### 21. Task gates agreement: one session from prompt to passed gates
→ [finding_21.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_21.md)

### 22. Task gates interruptions: an uninterrupted run
→ [finding_22.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_22.md)

### 23. Task gates interruptions: a session cut at an agent
→ [finding_23.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_23.md)

### 24. Task gates interruptions: a headless drive killed at an agent
→ [finding_24.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_24.md)

### 25. Task gates interruptions: a run killed at a commit
→ [finding_25.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_25.md)

### 26. Task gates interruptions: a round a session was cut at
→ [finding_26.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_26.md)

### 27. Task gates interruptions: a verdict over a user's file
→ [finding_27.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_27.md)

### 28. Task gates interruptions: a round a killed drive left
→ [finding_28.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_28.md)

### 29. Task gates interruptions: a stop while a round runs
→ [finding_29.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_29.md)

### 30. Task gates interruptions: a stop while an agent is out
→ [finding_30.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_30.md)

### 31. Task gates interruptions: three overloaded returns
→ [finding_31.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_31.md)

### 32. Task gates interruptions: a question left open
→ [finding_32.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_32.md)

### 33. Task gates interruptions: a run cut at the writer with an answer
→ [finding_33.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_33.md)

### 34. Task gates interruptions: a refused commit
→ [finding_34.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_34.md)

### 35. Task gates interruptions: a held push
→ [finding_35.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_35.md)

### 36. Task gates interruptions: a workflow change
→ [finding_36.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_36.md)

### 37. Task gates interruptions: a passed run started again
→ [finding_37.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_37.md)

### 38. Task gates, user's changes: before the gates
→ [finding_38.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_38.md)

### 39. Task gates, user's changes: while a round runs
→ [finding_39.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_39.md)

### 40. Task gates, user's changes: between two fixes
→ [finding_40.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_40.md)

### 41. Task gates, user's changes: in the plan's own files
→ [finding_41.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_41.md)

### 42. Task gates, user's changes: a file the implementer changed too
→ [finding_42.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_42.md)

### 43. Task gates, user's changes: a finding edited at a refused commit
→ [finding_43.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_43.md)

### 44. Task gates, user's changes: the index edited between two fixes
→ [finding_44.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_44.md)

### 45. Task gates, user's changes: a tick set by hand
→ [finding_45.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_45.md)

### 46. Task gates, user's changes: what is put back after a cut
→ [finding_46.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_46.md)

### 47. Task gates, user's changes: a file added to the review folder
→ [finding_47.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_47.md)

### 48. Task gates, user's changes: an edit before a session takes over
→ [finding_48.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_48.md)

### 49. Task gates, user's changes: an edit while an agent is out
→ [finding_49.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_49.md)

### 50. Task gates, user's changes: an edited task prompt
→ [finding_50.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_50.md)

### 51. Task gates, user's changes: an unsafe task prompt edit
→ [finding_51.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_51.md)

### 52. Review gates agreement: two findings and a pass in round 2
→ [finding_52.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_52.md)

### 53. Review gates agreement: a plan review that fails once
→ [finding_53.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_53.md)

### 54. Review gates agreement: a layer review that fails twice
→ [finding_54.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_54.md)

### 55. Review gates agreement: an unusable return
→ [finding_55.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_55.md)

### 56. Review gates agreement: a fix closed without work
→ [finding_56.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_56.md)

### 57. Review gates agreement: a reviewed fix already on the branch
→ [finding_57.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_57.md)

### 58. Review gates agreement: the writer's questions
→ [finding_58.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_58.md)

### 59. Review gates agreement: a blocker of the writer
→ [finding_59.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_59.md)

### 60. Review gates agreement: a blocker of the plan's reviewer
→ [finding_60.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_60.md)

### 61. Review gates agreement: a blocker about a fix
→ [finding_61.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_61.md)

### 62. Review gates agreement: an authorised fix
→ [finding_62.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_62.md)

### 63. Review gates agreement: a plan review that fails five times
→ [finding_63.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_63.md)

### 64. Review gates agreement: a layer whose reviews fail five times
→ [finding_64.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_64.md)

### 65. Review gates agreement: a workflow change made by hand
→ [finding_65.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_65.md)

### 66. Review gates agreement: a refused commit
→ [finding_66.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_66.md)

### 67. Review gates agreement: a commit that finds no work
→ [finding_67.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_67.md)

### 68. Review gates agreement: a held push
→ [finding_68.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_68.md)

### 69. Review gates agreement: one session from review file to passed gates
→ [finding_69.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_69.md)

### 70. Review gates interruptions: an uninterrupted round
→ [finding_70.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_70.md)

### 71. Review gates interruptions: a session cut at an agent
→ [finding_71.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_71.md)

### 72. Review gates interruptions: a headless drive killed at an agent
→ [finding_72.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_72.md)

### 73. Review gates interruptions: a fix with failed reviews
→ [finding_73.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_73.md)

### 74. Review gates interruptions: a round killed at a commit
→ [finding_74.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_74.md)

### 75. Review gates interruptions: a round a session was cut at
→ [finding_75.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_75.md)

### 76. Review gates interruptions: a verdict over a user's file
→ [finding_76.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_76.md)

### 77. Review gates interruptions: a round a killed drive left
→ [finding_77.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_77.md)

### 78. Review gates interruptions: a stop while a round runs
→ [finding_78.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_78.md)

### 79. Review gates interruptions: a stop while an agent is out
→ [finding_79.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_79.md)

### 80. Review gates interruptions: a pause while a plan agent is out
→ [finding_80.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_80.md)

### 81. Review gates interruptions: three overloaded returns
→ [finding_81.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_81.md)

### 82. Review gates interruptions: a question left open
→ [finding_82.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_82.md)

### 83. Review gates interruptions: a round cut at the writer with an answer
→ [finding_83.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_83.md)

### 84. Review gates interruptions: a refused commit
→ [finding_84.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_84.md)

### 85. Review gates interruptions: a held push
→ [finding_85.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_85.md)

### 86. Review gates interruptions: a workflow change
→ [finding_86.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_86.md)

### 87. Review gates row: a failure planned, fixed, reviewed and gated again
→ [finding_87.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_87.md)

### 88. Review gates row: a function's failure asked and answered
→ [finding_88.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_88.md)

### 89. Review gates row: earlier answers stay out of round 2
→ [finding_89.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_89.md)

### 90. Review gates row: the given round beside a newer review file
→ [finding_90.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_90.md)

### 91. Review gates, user's changes: before the gates
→ [finding_91.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_91.md)

### 92. Review gates, user's changes: during the interactive tests
→ [finding_92.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_92.md)

### 93. Review gates, user's changes: between two calls
→ [finding_93.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_93.md)

### 94. Review gates, user's changes: between two fixes
→ [finding_94.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_94.md)

### 95. Review gates, user's changes: when a verdict is kept
→ [finding_95.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_95.md)

### 96. Review gates, user's changes: in the plan's own files
→ [finding_96.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_96.md)

### 97. Review gates, user's changes: in another gate's plan
→ [finding_97.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_97.md)

### 98. Review gates, user's changes: a file the implementer changed too
→ [finding_98.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_98.md)

### 99. Review gates, user's changes: a finding edited at a refused commit
→ [finding_99.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_99.md)

### 100. Review gates, user's changes: a fix's review edited at a refused commit
→ [finding_100.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_100.md)

### 101. Review gates, user's changes: a failed review edited before the redo
→ [finding_101.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_101.md)

### 102. Review gates, user's changes: the index edited between two fixes
→ [finding_102.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_102.md)

### 103. Review gates, user's changes: a tick set by hand
→ [finding_103.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_103.md)

### 104. Review gates, user's changes: what is put back after a cut
→ [finding_104.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_104.md)

### 105. Review gates, user's changes: a file added to a review folder
→ [finding_105.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_105.md)

### 106. Review gates, user's changes: an edit after a killed call
→ [finding_106.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_106.md)

### 107. Review gates, user's changes: an edit before a session takes over
→ [finding_107.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_107.md)

### 108. Review gates, user's changes: an edit while an agent is out
→ [finding_108.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_108.md)

### 109. Review gates, user's changes: an edited input
→ [finding_109.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_109.md)

### 110. Review gates, user's changes: an unsafe input edit
→ [finding_110.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_110.md)

### 111. Review gates, user's changes: an input edited at a question
→ [finding_111.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_111.md)

### 112. Review gates, user's changes: a newer review file
→ [finding_112.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_112.md)

### 113. Review gates, user's changes: a newer review file at a question
→ [finding_113.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_113.md)

### 114. Review round: a failed round's agents and the next gate round
→ [finding_114.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_114.md)

### 115. Round observations: each kind of entry once
→ [finding_115.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_115.md)

### 116. Round observations: the entries of every part
→ [finding_116.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_116.md)

### 117. Round observations: a round taken over from a killed drive
→ [finding_117.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_117.md)

### 118. Round starts: a newer file during the interactive tests
→ [finding_118.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_118.md)

### 119. Round starts: a newer file during the gates
→ [finding_119.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_119.md)

### 120. Round starts: a second round's gates hold nothing earlier
→ [finding_120.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_120.md)

### 121. Round starts: one command to the round's end
→ [finding_121.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_121.md)

### 122. Round starts: a newer round a headless run starts
→ [finding_122.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_122.md)

### 123. Round starts: a finished round leaves everything committed
→ [finding_123.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_123.md)

### 124. Task run: a failed round's agents and the next round
→ [finding_124.md](feat_terminal_task_interactive_test_fixes_on_graphs_task_round_1/finding_124.md)

## Not fixable on this branch

None.

## Source failures

Gate `typecheck` exited 0. Gate `test` exited 1 on one leg, `13j devscene-flow-host tests`. Every failure below is **new this round**: it is the first round, with no earlier log. The number in brackets is the count of failing cases; the finding file names them.

`devscene-flow-host/tests/test_run_gates_agreement.py`

- `test_already_passing_closes_a_finding_here_and_escalates_in_every_loop_flow` (1) — Finding 1
- `test_a_landed_park_point_advances_in_every_loop_flow_and_here` (1) — Finding 2

`devscene-flow-host/tests/test_terminal_gates_row.py`

- `test_a_fail_is_planned_revised_fixed_and_gated_again_one_agent_a_call` (1) — Finding 3
- `test_a_findings_answer_reaches_its_implementer_and_is_used_by_its_commit` (1) — Finding 4

`devscene-flow-host/tests/test_round_planning_run.py`

- `test_a_failed_round_is_planned_fixed_and_passed_on_both_routes` (2) — Finding 5
- `test_the_commits_of_the_gates_leave_the_users_files_out` (2) — Finding 6
- `test_a_kill_at_the_tick_of_rg` (2) — Finding 7

`devscene-flow-host/tests/test_task_planning_run.py`

- `test_a_failed_round_is_planned_fixed_and_passed_on_both_routes` (1) — Finding 8
- `test_a_kill_at_a_fix_waits_for_its_own_gate_round` (1) — Finding 9

`devscene-flow-host/tests/test_terminal_gates_agreement.py`

- `test_a_fail_two_findings_and_a_pass_in_round_2` (2) — Finding 10
- `test_a_review_that_fails_once` (1) — Finding 11
- `test_an_unusable_return_is_tried_again` (1) — Finding 12
- `test_a_fix_with_no_work_is_done_again` (1) — Finding 13
- `test_a_fix_that_is_already_passing` (1) — Finding 14
- `test_the_writers_questions` (1) — Finding 15
- `test_a_blocker_of_the_writer` (1) — Finding 16
- `test_a_blocker_of_the_reviewer` (1) — Finding 17
- `test_a_blocker_of_a_findings_implementer` (1) — Finding 18
- `test_nothing_to_fix_and_a_fix_is_authorised` (1) — Finding 19
- `test_a_review_that_fails_five_times` (1) — Finding 20
- `test_one_session_goes_from_the_task_prompt_to_the_passed_gates` (2) — Finding 21

`devscene-flow-host/tests/test_terminal_gates_interruptions.py`

- `test_an_uninterrupted_run_ends_whole` (1) — Finding 22
- `test_a_session_cut_at_an_agent_is_taken_up` (12) — Finding 23
- `test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session` (12) — Finding 24
- `test_a_run_killed_at_a_commit_is_taken_up` (12) — Finding 25
- `test_a_round_a_session_was_cut_at_is_started_once` (4) — Finding 26
- `test_a_verdict_over_a_users_file_is_taken_again_after_a_cut_at_the_writer` (1) — Finding 27
- `test_a_round_a_killed_headless_drive_left_is_started_once` (2) — Finding 28
- `test_a_stop_placed_while_a_round_runs_asks_its_processes_to_end` (6) — Finding 29
- `test_a_stop_placed_while_an_agent_is_out_commits_nothing_of_its_step` (5) — Finding 30
- `test_three_overloaded_returns_stop_the_run_and_the_step_is_done_again` (2) — Finding 31
- `test_a_question_left_open_is_asked_again_until_it_is_answered` (7) — Finding 32
- `test_a_run_cut_at_the_writer_with_an_answer_is_taken_up` (4) — Finding 33
- `test_a_refused_commit_is_made_once_answered` (4) — Finding 34
- `test_a_held_push_is_asked_about_until_it_goes_through` (4) — Finding 35
- `test_a_workflow_change_is_asked_about_until_it_is_there` (1) — Finding 36
- `test_a_passed_run_started_again_leaves_a_later_steps_files_alone` (1) — Finding 37

`devscene-flow-host/tests/test_terminal_gates_users_changes.py`

- `test_changes_made_before_the_gates_stay_as_the_user_has_them` (2) — Finding 38
- `test_changes_made_while_a_round_runs_stay_as_the_user_has_them` (2) — Finding 39
- `test_changes_made_between_two_fixes_stay_as_the_user_has_them` (2) — Finding 40
- `test_a_change_in_the_plans_own_files_is_asked_about_while_it_stands` (14) — Finding 41
- `test_a_file_the_implementer_changed_too_is_asked_about_once` (6) — Finding 42
- `test_a_finding_edited_at_a_refused_commit_is_asked_about_once_then_committed_as_it_is` (2) — Finding 43
- `test_the_plans_index_edited_between_two_fixes_is_asked_about_before_the_next` (2) — Finding 44
- `test_a_tick_set_by_hand_is_taken_back` (2) — Finding 45
- `test_only_what_came_after_the_hand_out_is_put_back_after_a_cut` (8) — Finding 46
- `test_a_file_added_to_the_review_folder_after_a_cut_goes_into_the_plans_commit` (2) — Finding 47
- `test_an_edit_made_before_a_session_takes_over_is_put_back` (4) — Finding 48
- `test_an_edit_made_while_an_agent_is_out_goes_into_the_commit_that_takes_the_file` (4) — Finding 49
- `test_an_edit_of_the_task_prompt_is_screened_and_committed_alone` (8) — Finding 50
- `test_an_unsafe_edit_of_the_task_prompt_ends_the_run` (2) — Finding 51

`devscene-flow-host/tests/test_terminal_review_gates_agreement.py`

- `test_a_fail_two_findings_and_a_pass_in_round_2` (2) — Finding 52
- `test_a_plan_review_that_fails_once` (1) — Finding 53
- `test_a_layer_review_that_fails_twice` (1) — Finding 54
- `test_an_unusable_return_is_tried_again` (1) — Finding 55
- `test_a_fix_closed_without_work_is_recorded_in_its_commit` (2) — Finding 56
- `test_a_reviewed_fix_already_on_the_branch_lands_with_its_review` (1) — Finding 57
- `test_the_writers_questions` (1) — Finding 58
- `test_a_blocker_of_the_writer` (1) — Finding 59
- `test_a_blocker_of_the_plans_reviewer` (1) — Finding 60
- `test_a_blocker_about_a_fix_is_answered_to_that_fix_alone` (2) — Finding 61
- `test_nothing_to_fix_and_a_fix_is_authorised` (1) — Finding 62
- `test_a_plan_review_that_fails_five_times` (1) — Finding 63
- `test_a_layer_whose_reviews_fail_five_times` (1) — Finding 64
- `test_a_workflow_change_made_by_hand` (1) — Finding 65
- `test_a_refused_commit_is_made_again` (2) — Finding 66
- `test_a_commit_that_finds_no_work_has_its_fix_done_again` (1) — Finding 67
- `test_a_held_push` (2) — Finding 68
- `test_one_session_goes_from_the_review_file_to_the_passed_gates` (4) — Finding 69

`devscene-flow-host/tests/test_terminal_review_gates_interruptions.py`

- `test_an_uninterrupted_round_ends_whole` (1) — Finding 70
- `test_a_session_cut_at_an_agent_is_taken_up` (16) — Finding 71
- `test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session` (16) — Finding 72
- `test_a_fix_with_failed_reviews_starts_again_from_its_first_layer` (4) — Finding 73
- `test_a_round_killed_at_a_commit_is_taken_up` (12) — Finding 74
- `test_a_round_a_session_was_cut_at_is_started_once` (4) — Finding 75
- `test_a_verdict_over_a_users_file_is_taken_again_after_a_cut_at_the_writer` (1) — Finding 76
- `test_a_round_a_killed_headless_drive_left_is_started_once` (2) — Finding 77
- `test_a_stop_placed_while_a_round_runs_asks_its_processes_to_end` (6) — Finding 78
- `test_a_stop_placed_while_an_agent_is_out_commits_nothing_of_its_step` (12) — Finding 79
- `test_a_pause_placed_while_an_agent_of_the_plan_is_out_commits_nothing` (4) — Finding 80
- `test_three_overloaded_returns_stop_the_round_and_the_step_is_done_again` (4) — Finding 81
- `test_a_question_left_open_is_asked_again_until_it_is_answered` (9) — Finding 82
- `test_a_round_cut_at_the_writer_with_an_answer_is_taken_up` (4) — Finding 83
- `test_a_refused_commit_is_made_once_answered` (4) — Finding 84
- `test_a_held_push_is_asked_about_until_it_goes_through` (4) — Finding 85
- `test_a_workflow_change_is_asked_about_until_it_is_there` (1) — Finding 86

`devscene-flow-host/tests/test_terminal_review_gates_row.py`

- `test_a_fail_is_planned_fixed_reviewed_and_gated_again_one_agent_a_call` (1) — Finding 87
- `test_a_functions_failure_is_asked_answered_and_gone_on_from` (2) — Finding 88
- `test_an_answer_of_the_task_run_or_of_round_1_is_in_no_prompt_of_round_2` (1) — Finding 89
- `test_the_given_round_is_worked_on_beside_a_newer_review_file` (1) — Finding 90

`devscene-flow-host/tests/test_terminal_review_gates_users_changes.py`

- `test_changes_made_before_the_gates_stay_as_the_user_has_them` (2) — Finding 91
- `test_changes_made_during_the_interactive_tests_stay_as_the_user_has_them` (2) — Finding 92
- `test_changes_made_between_two_calls_stay_as_the_user_has_them` (2) — Finding 93
- `test_changes_made_between_two_fixes_stay_as_the_user_has_them` (2) — Finding 94
- `test_a_verdict_is_kept_while_no_file_outside_the_state_directory_changed` (14) — Finding 95
- `test_a_change_in_the_plans_own_files_is_asked_about_while_it_stands` (14) — Finding 96
- `test_a_change_in_another_gates_plan_is_not_asked_about` (4) — Finding 97
- `test_a_file_the_implementer_changed_too_is_asked_about_once` (6) — Finding 98
- `test_a_finding_edited_at_a_refused_commit_is_asked_about_once_then_committed_as_it_is` (2) — Finding 99
- `test_a_fixs_review_edited_at_a_refused_commit_is_asked_about_once_then_committed_as_it_is` (2) — Finding 100
- `test_a_failed_review_edited_before_its_fix_is_done_again_is_asked_about_before_the_commit` (2) — Finding 101
- `test_the_plans_index_edited_between_two_fixes_is_asked_about_before_the_next` (2) — Finding 102
- `test_a_tick_set_by_hand_is_taken_back` (2) — Finding 103
- `test_only_what_came_after_the_hand_out_is_put_back_after_a_cut` (12) — Finding 104
- `test_a_file_added_to_a_review_folder_after_a_cut_goes_into_the_commit` (4) — Finding 105
- `test_an_edit_made_after_a_killed_call_is_put_back` (6) — Finding 106
- `test_an_edit_made_before_a_session_takes_over_is_put_back` (6) — Finding 107
- `test_an_edit_made_while_an_agent_is_out_goes_into_the_commit_that_takes_the_file` (8) — Finding 108
- `test_an_edited_input_is_screened_and_committed_alone` (30) — Finding 109
- `test_an_unsafe_edit_of_an_input_ends_the_round` (6) — Finding 110
- `test_an_input_edited_at_a_question_between_two_fixes_is_screened_with_the_answer` (6) — Finding 111
- `test_a_newer_review_file_changes_nothing` (8) — Finding 112
- `test_a_newer_review_file_dropped_at_a_question_is_screened_and_left_alone` (2) — Finding 113

`devscene-flow-host/tests/test_terminal_review_round.py`

- `test_a_failed_rounds_agents_go_out_one_by_one_and_the_next_gate_round_passes` (1) — Finding 114

`devscene-flow-host/tests/test_terminal_round_observations.py`

- `test_each_kind_of_entry_is_in_the_rounds_file_once` (11) — Finding 115
- `test_a_round_has_the_entries_of_every_part_and_the_sessions_note` (2) — Finding 116
- `test_a_round_a_session_took_over_from_a_killed_drive_has_every_entry_once` (1) — Finding 117

`devscene-flow-host/tests/test_terminal_round_starts.py`

- `test_a_newer_review_file_dropped_during_the_interactive_tests_waits_for_the_rounds_end` (2) — Finding 118
- `test_a_newer_review_file_dropped_during_the_gates_waits_for_the_rounds_end` (12) — Finding 119
- `test_a_second_rounds_gates_hold_nothing_of_the_task_runs_or_of_the_first_rounds` (2) — Finding 120
- `test_one_command_goes_from_the_review_file_to_the_rounds_end` (8) — Finding 121
- `test_a_newer_round_a_headless_run_starts_has_its_own_statistics_and_observations` (1) — Finding 122
- `test_a_finished_round_leaves_everything_it_wrote_committed` (2) — Finding 123

`devscene-flow-host/tests/test_terminal_task_run.py`

- `test_a_failed_rounds_agents_go_out_one_by_one_and_the_next_round_passes` (1) — Finding 124
