"""`one_line`, the flattening a record writer applies to a value before it writes it.

The rule: a value is flattened to one line, a carriage return and a newline each becoming one space,
so a value written into a one-line record entry or log line cannot break it.

Deliberately not covered:
- Any other control or separator character, such as a tab or `\\u2028`: it is kept.
"""


def one_line(text: str) -> str:
    return text.replace("\r", " ").replace("\n", " ")
