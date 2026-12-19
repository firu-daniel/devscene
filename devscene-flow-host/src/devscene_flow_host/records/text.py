"""`one_line` and `encodable_line`, the flattenings a record writer applies to a value before it
writes it.

The rule: a value is flattened to one line, a carriage return and a newline each becoming one space,
so a value written into a one-line record entry or log line cannot break it. `encodable_line` also
makes it encodable: a session's JSON can carry a lone surrogate, which no UTF-8 file takes.

Deliberately not covered:
- Any other control or separator character, such as a tab or `\\u2028`: it is kept.
"""


def one_line(text: str) -> str:
    return text.replace("\r", " ").replace("\n", " ")


def encodable_line(text: str) -> str:
    """`one_line`, with each character UTF-8 cannot encode replaced by `?`."""
    return one_line(text).encode("utf-8", errors="replace").decode("utf-8")
