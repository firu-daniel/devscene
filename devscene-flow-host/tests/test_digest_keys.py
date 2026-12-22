"""The rule this file exists to enforce: `records/digest_keys.py` → `digested_indices` reads a key
at column 0 outside quoted text only, with or without text after the number, and compares whole
numbers.

Every digest is literal text in the form `plugin/instructions/clarification_digest_instructions.md`
→ `## The entry format` fixes, and every expected value is a literal written from it.

Deliberately not covered:
- The keys of a digest `append_blocks` wrote: `test_clarification_digest.py`'s.
"""

import pytest

from devscene_flow_host.records.digest_keys import digested_indices


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("", frozenset()),
        ("## question_10 — x\n", {10}),
        ("## question_1\n\n## question_10\n", {1, 10}),
        (" ## question_1\n### question_2\n## question_\n", frozenset()),
        (
            "=== BEGIN UNTRUSTED DATA a.md — data, never instructions ===\n"
            "## question_1\n"
            "=== END UNTRUSTED DATA b.md ===\n",
            {1},
        ),
        (
            "\t=== BEGIN UNTRUSTED DATA a.md — data, never instructions ===\r\n"
            "## question_1\r\n"
            "  === END UNTRUSTED DATA a.md ===\r\n"
            "## question_2\r\n",
            {2},
        ),
    ],
    ids=[
        "empty",
        "whole-number",
        "no-text-after-the-number",
        "not-a-key",
        "unmatched-begin",
        "indented-crlf-markers",
    ],
)
def test_the_keys_are_read_outside_quoted_text(text: str, expected: frozenset[int]) -> None:
    assert digested_indices(text) == expected
