### Task 7 — Count a fix's failed reviews from its review files

**Goal:** Work out, from files alone, how many reviews of a layer of the open fix have failed since the last answered limit question.

**Depends on:** Task 5, whose `check_review_limit` function calls `review_limit(entry, layer_position)` and reads `None` as room left and a text as a spent limit.

The layer reviewer saves `review_<n>.md` in `<state_dir>/user_review_fix_plan_point_reviews/<branch>_fix_plan/item_<K>/`. What the count can rely on:

- Every layer of the fix writes to the same folder. A file's first line names its layer: `# <layer> review — <heading> — iteration <n>`.
- A review failed exactly when its file has a line `## Must Fix`. These files carry no verdict line.
- The folder name has no round number, so an earlier round's files for the same `<K>` sit there too. Those are committed. The open fix's are not, because they are committed only with the fix. So only files `HEAD` does not hold count.

**Where this task stops.** Reading the answered questions is Task 9's. This task takes the starting point as a callable `answered_after(unit: str, layer: str) -> int`: the highest review number an answered limit question named for that fix and layer, or `-1`. Writing the question is Task 12's; it uses this task's line format.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/item_reviews.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/review_limit.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/layer_reviews.py` (new)
- `devscene-flow-host/tests/test_item_reviews.py`, `test_review_limit.py`, `test_layer_reviews.py` (new)

**Work:**

- [ ] `records/item_reviews.py`: `uncommitted_reviews(repo_root, folder)` gives the review numbers on disk whose file `HEAD` does not hold, ascending (`records/git_tracked.py` → `committed_files`). `failed_layer_reviews(repo_root, folder, layer, layers)` gives, as `(number, repo-relative path)`, those of them that failed and whose first line does not name another layer of `layers`. A failed file with an unreadable title therefore counts for every layer, so a badly titled file can never reset a limit.
- [ ] `records/review_limit.py`: the line `Review limit: <layer> — <review file path>`, with `review_limit_line(layer, file)` and `parse_review_limit(text) -> tuple[str, int] | None`, the layer and the file's number. The layer is cut at the last ` — `.
- [ ] `host/layer_reviews.py`: `LayerReviews(row, *, repo_root, state_dir, branch, cap, answered_after)`. `spent(entry, position)` is the `review_limit` callable: a text naming the fix, the layer and the latest failed file once at least `cap` failed reviews are numbered above `answered_after`, else `None`. The fix is named by `park_unit(row, entry)`.
- [ ] `LayerReviews.latest(entry, layer)` is the path of the layer's latest failed uncommitted review, or `None`, counted or not. `LayerReviews.last_failed` is the `FailedReview(unit, layer, file)` that the last spent answer or the last `record(entry, layer, file)` call gave, else `None`.
- [ ] Tests over a planted git repository: four and five failures; an earlier round's committed files ignored; two layers in one folder; a failed file with no usable title; a count that starts again above an answered number, for that layer only; `last_failed` after each way it is set.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_item_reviews.py`, and the same for the two other new suites, pass.
- `cap` is a parameter everywhere; no module here spells `5`.
