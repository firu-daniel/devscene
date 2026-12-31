### 2. The scanner misses an outside path wrapped whole in angle brackets or followed by an ellipsis

**File:** `graphscene/tests/test_outside_citations.py` (`_outside_citations`) — "if _PLACEHOLDER.search(token):"

`_TOKEN` takes `<`, `>` and `…` into a token, and `_PLACEHOLDER` then skips any token holding one of them. That is right for `<state_dir>/x.md`, but it also skips a complete outside path that is only wrapped or followed by such a character. A probe calling `scan` on planted docstrings returned no violation for each of these:

- `See <docs/walker.md>.`
- `See [walker](<docs/walker.md>).`
- `See docs/walker.md…`

None of them holds a placeholder or a glob, so the module docstring's *"Deliberately not covered"* list does not exempt them, and clause (b) says they are flagged. The same angle-bracket form is already caught for a URL (`test_a_url_ending_in_a_document_name_is_flagged_once`).

**Fix:** unwrap a token that is one whole angle-bracketed text, as emphasis is unwrapped, and strip a trailing `…` with the trailing `.`. Add beside `_EMPHASIS`:

```python
_ENCLOSED = re.compile(r"<([^<>]+)>")
```

and in `_outside_citations` replace the lines from `token = match.group().rstrip(".")` up to, but not including, `if _PLACEHOLDER.search(token):` with:

```python
        token = match.group().rstrip(".…")
        emphasis = _EMPHASIS.fullmatch(token)
        if emphasis is not None:
            token = emphasis.group(2).rstrip(".…")
        enclosed = _ENCLOSED.fullmatch(token)
        if enclosed is not None:
            token = enclosed.group(1).rstrip(".…")
```

Add one case after `test_a_bare_outside_document_name_is_flagged`:

```python
def test_an_outside_path_in_angle_brackets_or_before_an_ellipsis_is_flagged(tmp_path: Path) -> None:
    source = '"""See <docs/walker.md>.\n\nSee docs/x.md…\n"""\n'
    _, violations = scan(_plant(tmp_path, source))
    assert violations == [
        "src/graphscene/planted.py:1: cites docs/walker.md, outside the package",
        "src/graphscene/planted.py:3: cites docs/x.md, outside the package",
    ]
```

The probe ran equivalent logic: all three forms above were flagged, `<state_dir>/x.md`, `{state_dir}/x.md`, `<name>.md`, `docs/*.md` and `<ask>` stayed unflagged, and the real package still had no violation. The new test case itself was not run.
