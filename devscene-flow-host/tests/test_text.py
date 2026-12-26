"""The rule this file exists to enforce: `records/text.py` → `one_line` turns each carriage return
and each newline into one space, and returns a string with neither, a tab included, unchanged;
`encodable_line` does the same and replaces each character UTF-8 cannot encode by `?`.

Every expected value is a literal written from that rule, never taken from the code under test.

Deliberately not covered:
- The callers that flatten a value before writing it: their own suites.
"""

from devscene_flow_host.records.text import encodable_line, one_line


def test_a_carriage_return_and_a_newline_each_become_one_space() -> None:
    assert one_line("a\r\nb") == "a  b"


def test_every_line_break_in_a_value_is_flattened() -> None:
    assert one_line("a\nb\rc") == "a b c"


def test_a_value_with_no_line_break_comes_back_unchanged() -> None:
    assert one_line("a\tb c") == "a\tb c"


def test_an_encodable_line_is_flat_and_replaces_only_lone_surrogates() -> None:
    assert encodable_line("é \ud83d\n\U0001f600\udc80") == "é ? \U0001f600?"
