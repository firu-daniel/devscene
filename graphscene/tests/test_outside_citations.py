"""The rule this file exists to enforce: no docstring or comment under `src/` or `tests/` cites a
file outside this package, so each one still makes sense when the package is extracted.

`scan` reads the docstrings of modules, classes, functions and async functions with `ast` and every
comment with `tokenize`, and flags (a) every web URL; (b) a path holding a `/` and ending in a file
extension; and (c) a bare file name ending in a document extension. A path or name is not flagged
when, without an optional leading `graphscene/`, it names an existing file under the package root,
`src/graphscene/` or `tests/` that lies inside the package root.

Deliberately not covered:
- A document named without a path or an extension.
- A path holding a placeholder or a glob.
- A path at the edge of a phrase emphasised with a single `*`, which reads as a glob.
- A string literal that is not a docstring, because test data names files.
- Files that are not Python.
"""

import ast
import io
import re
import tokenize
from pathlib import Path, PurePosixPath

_ROOT = Path(__file__).resolve().parents[1]

_DOCUMENT_SUFFIXES = frozenset({".md", ".markdown", ".rst", ".txt"})

_URL = re.compile(r"https?://[^\s`\"'<>]+")
_TOKEN = re.compile(r"[\w./~$<>{}*…-]+")
_PLACEHOLDER = re.compile(r"[$<>{}*…]")
_EMPHASIS = re.compile(r"(\*+)(.+)\1")
# Markers left at one edge by a bold phrase; a single `*` is left, because it may be a glob.
_EMPHASIS_EDGE = re.compile(r"^\*{2,}(?=[\w.])|(?<=\w)\.?\*{2,}$")
_ENCLOSED = re.compile(r"<([^<>]+)>")
_EXTENSION = re.compile(r"\.[A-Za-z]\w*")


def _fragments(source: str, filename: str) -> list[tuple[int, str]]:
    """Return each docstring's and comment's source text with the line it starts on, in order."""
    found: list[tuple[int, str]] = []
    for node in ast.walk(ast.parse(source, filename=filename)):
        if not isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef):
            continue
        first = node.body[0] if node.body else None
        if (
            isinstance(first, ast.Expr)
            and isinstance(first.value, ast.Constant)
            and isinstance(first.value.value, str)
        ):
            # The source text, not the value: an escaped newline would shift the line numbers.
            segment = ast.get_source_segment(source, first.value)
            assert segment is not None
            found.append((first.value.lineno, segment))
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.COMMENT:
            found.append((token.start[0], token.string))
    return sorted(found)


def _resolves(token: str, root: Path) -> bool:
    name = token.removeprefix("graphscene/")
    inside = root.resolve()
    for base in (root, root / "src" / "graphscene", root / "tests"):
        target = (base / name).resolve()
        if target.is_file() and target.is_relative_to(inside):
            return True
    return False


def _is_citation(token: str) -> bool:
    suffix = PurePosixPath(token).suffix
    if "/" in token:
        return _EXTENSION.fullmatch(suffix) is not None
    return suffix.lower() in _DOCUMENT_SUFFIXES


def _outside_citations(text: str, root: Path) -> list[tuple[int, str]]:
    """Return the offset and the token of each outside citation in `text`, in order."""
    found = [(match.start(), match.group().rstrip(".,;:)]*")) for match in _URL.finditer(text)]
    # Blanked at the same length, so a URL is not matched again as a path and offsets hold.
    without_urls = _URL.sub(lambda match: " " * len(match.group()), text)
    for match in _TOKEN.finditer(without_urls):
        token = match.group().rstrip(".…")
        emphasis = _EMPHASIS.fullmatch(token)
        if emphasis is not None:
            token = emphasis.group(2).rstrip(".…")
        token = _EMPHASIS_EDGE.sub("", token)
        enclosed = _ENCLOSED.fullmatch(token)
        if enclosed is not None:
            token = enclosed.group(1).rstrip(".…")
        if _PLACEHOLDER.search(token):
            continue
        if _is_citation(token) and not _resolves(token, root):
            found.append((match.start(), token))
    return sorted(found)


def scan(root: Path) -> tuple[list[Path], list[str]]:
    """Return the `.py` files visited and one `<path>:<line>: <what>` line per violation."""
    visited = sorted(path for top in ("src", "tests") for path in (root / top).rglob("*.py"))
    violations: list[str] = []
    for path in visited:
        where = path.relative_to(root).as_posix()
        for start, text in _fragments(path.read_text(encoding="utf-8"), str(path)):
            for offset, token in _outside_citations(text, root):
                line = start + text.count("\n", 0, offset)
                violations.append(f"{where}:{line}: cites {token}, outside the package")
    return visited, violations


def _plant(directory: Path, source: str) -> Path:
    """Plant a package under `directory` whose one source module holds `source`."""
    files = {
        "README.md": "# planted\n",
        "src/graphscene/planted.py": source,
        "src/graphscene/schemas/shape.json": "{}\n",
        "tests/test_planted.py": "",
    }
    for name, text in files.items():
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return directory


def test_an_outside_document_in_a_module_docstring_is_flagged(tmp_path: Path) -> None:
    _, violations = scan(_plant(tmp_path, '"""See `docs/walker.md`."""\n'))
    assert violations == ["src/graphscene/planted.py:1: cites docs/walker.md, outside the package"]


def test_an_outside_document_in_a_class_docstring_is_flagged(tmp_path: Path) -> None:
    source = 'class Planted:\n    """See `.claude/context/x.md`."""\n'
    _, violations = scan(_plant(tmp_path, source))
    assert violations == [
        "src/graphscene/planted.py:2: cites .claude/context/x.md, outside the package"
    ]


def test_an_outside_document_in_a_function_docstring_is_flagged(tmp_path: Path) -> None:
    source = 'def planted() -> None:\n    """See docs/walker.md."""\n'
    _, violations = scan(_plant(tmp_path, source))
    assert violations == ["src/graphscene/planted.py:2: cites docs/walker.md, outside the package"]


def test_an_outside_document_in_an_async_function_docstring_is_flagged(tmp_path: Path) -> None:
    source = 'async def planted() -> None:\n    """See **docs/walker.md**."""\n'
    _, violations = scan(_plant(tmp_path, source))
    assert violations == ["src/graphscene/planted.py:2: cites docs/walker.md, outside the package"]


def test_an_outside_document_in_a_comment_is_flagged(tmp_path: Path) -> None:
    _, violations = scan(_plant(tmp_path, "import json\n\nX = 1  # see docs/walker.md\n"))
    assert violations == ["src/graphscene/planted.py:3: cites docs/walker.md, outside the package"]


def test_a_url_ending_in_a_document_name_is_flagged_once(tmp_path: Path) -> None:
    _, violations = scan(_plant(tmp_path, '"""See <https://example.invalid/docs/x.md>."""\n'))
    assert violations == [
        "src/graphscene/planted.py:1: cites https://example.invalid/docs/x.md, outside the package"
    ]


def test_an_outside_path_that_is_not_a_document_is_flagged(tmp_path: Path) -> None:
    _, violations = scan(_plant(tmp_path, '"""The cases of `cli/test/x.test.mjs`."""\n'))
    assert violations == [
        "src/graphscene/planted.py:1: cites cli/test/x.test.mjs, outside the package"
    ]


def test_a_bare_outside_document_name_is_flagged(tmp_path: Path) -> None:
    _, violations = scan(_plant(tmp_path, '"""See `ARCHITECTURE.md`."""\n'))
    assert violations == ["src/graphscene/planted.py:1: cites ARCHITECTURE.md, outside the package"]


def test_an_outside_path_in_angle_brackets_or_before_an_ellipsis_is_flagged(tmp_path: Path) -> None:
    source = '"""See <docs/walker.md>.\n\nSee docs/x.md…\n"""\n'
    _, violations = scan(_plant(tmp_path, source))
    assert violations == [
        "src/graphscene/planted.py:1: cites docs/walker.md, outside the package",
        "src/graphscene/planted.py:3: cites docs/x.md, outside the package",
    ]


def test_an_outside_path_at_the_edge_of_a_bold_phrase_is_flagged(tmp_path: Path) -> None:
    source = '"""**See docs/walker.md**\n\n**docs/x.md, the second part.**\n"""\n'
    _, violations = scan(_plant(tmp_path, source))
    assert violations == [
        "src/graphscene/planted.py:1: cites docs/walker.md, outside the package",
        "src/graphscene/planted.py:3: cites docs/x.md, outside the package",
    ]


def test_a_parent_path_to_an_existing_outside_file_is_flagged(tmp_path: Path) -> None:
    outside = tmp_path / "docs" / "x.md"
    outside.parent.mkdir()
    outside.write_text("# outside\n", encoding="utf-8")
    root = _plant(tmp_path / "package", '"""See `../docs/x.md`."""\n')
    assert (root / "../docs/x.md").is_file()
    _, violations = scan(root)
    assert violations == ["src/graphscene/planted.py:1: cites ../docs/x.md, outside the package"]


def test_a_citation_is_reported_on_its_own_line_of_a_docstring(tmp_path: Path) -> None:
    source = (
        'import json\n\n\ndef planted() -> None:\n    """One.\n\n    See `docs/x.md`.\n    """\n'
    )
    _, violations = scan(_plant(tmp_path, source))
    assert violations == ["src/graphscene/planted.py:7: cites docs/x.md, outside the package"]


def test_a_path_holding_a_placeholder_or_a_glob_is_not_flagged(tmp_path: Path) -> None:
    source = (
        '"""Writes `<state_dir>/x.md`, `{state_dir}/x.md`, `docs/*.md` and `cli/test/x.test*`."""\n'
    )
    _, violations = scan(_plant(tmp_path, source))
    assert violations == []


def test_a_clean_package_produces_no_violation(tmp_path: Path) -> None:
    source = (
        '"""See `tests/test_planted.py`, `graphscene/tests/test_planted.py`,\n'
        "`schemas/shape.json`, `README.md` and `walk.json`.\n"
        '"""\n'
        "\n"
        'DETAIL = "docs/walker.md"\n'
    )
    root = _plant(tmp_path, source)
    visited, violations = scan(root)
    assert visited == [root / "src/graphscene/planted.py", root / "tests/test_planted.py"]
    assert violations == []


def test_the_real_package_cites_nothing_outside_itself() -> None:
    visited, violations = scan(_ROOT)
    assert _ROOT / "src" / "graphscene" / "__init__.py" in visited, visited
    assert Path(__file__).resolve() in visited, visited
    assert violations == [], "\n".join(violations)
