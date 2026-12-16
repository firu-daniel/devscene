"""The rule this file exists to enforce: the package at `src/devscene_run_report/` imports only the
standard library, itself and `devscene_flow_host.records` — never another part of the flow host,
GraphScene or any other scene — and its manifest declares `devscene-flow-host` as its one runtime
dependency.

`scan` parses every module under `src/devscene_run_report/` with `ast` and reads each `import`,
each absolute `from ... import` and each call to `importlib.import_module`, `import_module` or
`__import__` with an absolute string-constant module name (a relative one, with a leading `.` or a
non-zero constant `level`, is skipped), recognised as `devscene-flow-host/tests/test_boundary.py`
recognises one. Each import gives at most one violation, the first that applies of: (a) a scene
as its top-level name; (b) `devscene_flow_host` outside `records` — a module path whose second
segment is not `records`, a bare `import devscene_flow_host`, or `from devscene_flow_host import
<name>` with a name other than `records`; (c) any other top-level name outside the standard
library, `devscene_run_report` and `devscene_flow_host`.

Deliberately not covered:
- An import whose module name is computed at run time cannot be checked statically.
- A constant-name dynamic import the scanner does not recognise as one: an importer bound to
  another name (`from importlib import import_module as load`), a module name passed by keyword
  (`import_module(name=...)`), or `__import__` reached through a module (`builtins.__import__`).
- An attribute reached through a root (`devscene_flow_host.host` after `import
  devscene_flow_host.records`).
- `tests/` is not scanned.
"""

import ast
import sys
import tomllib
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_PACKAGE_DIR = _ROOT / "src" / "devscene_run_report"
_PYPROJECT = _ROOT / "pyproject.toml"

_SCENES = ("graphscene", "tracescene", "ragscene")
_FLOW_HOST = "devscene_flow_host"
_RECORDS = "records"

_ALLOWED = frozenset(sys.stdlib_module_names) | {"devscene_run_report", _FLOW_HOST}


def _dynamic_import_target(call: ast.Call) -> str | None:
    func = call.func
    if isinstance(func, ast.Attribute):
        is_importer = (
            func.attr == "import_module"
            and isinstance(func.value, ast.Name)
            and func.value.id == "importlib"
        )
    elif isinstance(func, ast.Name):
        is_importer = func.id in ("import_module", "__import__")
    else:
        is_importer = False
    if not is_importer or not call.args:
        return None
    first = call.args[0]
    if isinstance(first, ast.Constant) and isinstance(first.value, str):
        if first.value.startswith(".") or _relative_level(call):
            return None
        return first.value
    return None


def _relative_level(call: ast.Call) -> bool:
    level: ast.expr | None = call.args[4] if len(call.args) > 4 else None
    for keyword in call.keywords:
        if keyword.arg == "level":
            level = keyword.value
    return isinstance(level, ast.Constant) and isinstance(level.value, int) and level.value != 0


def _imported_modules(node: ast.AST) -> list[tuple[int, str]]:
    """One `(line, module)` per import; `from devscene_flow_host import a, b` is one import, named
    by its first name other than `records`."""
    if isinstance(node, ast.Import):
        return [(node.lineno, alias.name) for alias in node.names]
    if isinstance(node, ast.ImportFrom):
        if node.level != 0 or node.module is None:
            return []
        if node.module == _FLOW_HOST:
            others = [alias.name for alias in node.names if alias.name != _RECORDS]
            name = others[0] if others else _RECORDS
            return [(node.lineno, f"{_FLOW_HOST}.{name}")]
        return [(node.lineno, node.module)]
    if isinstance(node, ast.Call):
        target = _dynamic_import_target(node)
        if target is not None:
            return [(node.lineno, target)]
    return []


def _violation(module: str) -> str | None:
    segments = module.split(".")
    top = segments[0]
    if top in _SCENES:
        return f"imports {top}, a scene"
    if top == _FLOW_HOST and (len(segments) < 2 or segments[1] != _RECORDS):
        return f"imports {module}, outside {_FLOW_HOST}.{_RECORDS}"
    if top not in _ALLOWED:
        return f"imports {top}, outside the allowed set"
    return None


def scan(package_dir: Path) -> tuple[list[Path], list[str]]:
    """Return the `.py` files visited and one `<path>:<line>: <what>` line per violation."""
    visited: list[Path] = []
    violations: list[str] = []
    for path in sorted(package_dir.rglob("*.py")):
        visited.append(path)
        where = path.relative_to(package_dir).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            for line, module in _imported_modules(node):
                what = _violation(module)
                if what is not None:
                    violations.append(f"{where}:{line}: {what}")
    return visited, violations


def _plant(directory: Path, source: str) -> Path:
    directory.mkdir()
    (directory / "__init__.py").write_text(source, encoding="utf-8")
    return directory


def _single(tmp_path: Path, name: str, source: str) -> list[str]:
    _, violations = scan(_plant(tmp_path / name, source))
    return violations


def test_a_clean_module_produces_no_violation(tmp_path: Path) -> None:
    source = (
        "import json\n"
        "from . import sibling\n"
        "import devscene_run_report.render\n"
        "from devscene_flow_host.records.config import read_config\n"
        "from devscene_flow_host.records import config\n"
        "from devscene_flow_host import records\n"
    )
    package = _plant(tmp_path / "clean", source)
    visited, violations = scan(package)
    assert visited == [package / "__init__.py"]
    assert violations == []


def test_rule_a_flags_a_scene(tmp_path: Path) -> None:
    cases = {
        "static": ("import graphscene\n", "__init__.py:1: imports graphscene, a scene"),
        "from": ("from tracescene import x\n", "__init__.py:1: imports tracescene, a scene"),
        "dynamic": (
            'from importlib import import_module\n\nimport_module("ragscene")\n',
            "__init__.py:3: imports ragscene, a scene",
        ),
    }
    for name, (source, expected) in cases.items():
        assert _single(tmp_path, name, source) == [expected], name


def test_rule_b_flags_the_flow_host_outside_records(tmp_path: Path) -> None:
    cases = {
        "from_host": (
            "from devscene_flow_host.host.observations import one_line\n",
            "__init__.py:1: imports devscene_flow_host.host.observations, "
            "outside devscene_flow_host.records",
        ),
        "static_commands": (
            "import devscene_flow_host.commands.run_reports\n",
            "__init__.py:1: imports devscene_flow_host.commands.run_reports, "
            "outside devscene_flow_host.records",
        ),
        "bare": (
            "import devscene_flow_host\n",
            "__init__.py:1: imports devscene_flow_host, outside devscene_flow_host.records",
        ),
        "from_root": (
            "from devscene_flow_host import host\n",
            "__init__.py:1: imports devscene_flow_host.host, outside devscene_flow_host.records",
        ),
        "dynamic": (
            'import importlib\n\nimportlib.import_module("devscene_flow_host.host")\n',
            "__init__.py:3: imports devscene_flow_host.host, outside devscene_flow_host.records",
        ),
    }
    for name, (source, expected) in cases.items():
        assert _single(tmp_path, name, source) == [expected], name


def test_rule_c_flags_a_name_outside_the_allowed_set(tmp_path: Path) -> None:
    violations = _single(tmp_path, "rule_c", "import json\nfrom yaml import safe_load\n")
    assert violations == ["__init__.py:2: imports yaml, outside the allowed set"]


def test_a_relative_dynamic_import_is_not_flagged(tmp_path: Path) -> None:
    sources = {
        "dotted": 'import importlib\n\nimportlib.import_module(".render", __package__)\n',
        "positional_level": '__import__("render", globals(), None, [], 1)\n',
        "keyword_level": '__import__("render", globals(), level=1)\n',
    }
    for name, source in sources.items():
        assert _single(tmp_path, name, source) == [], name


def test_the_real_package_stays_inside_its_boundary() -> None:
    visited, violations = scan(_PACKAGE_DIR)
    assert _PACKAGE_DIR / "__init__.py" in visited, visited
    assert violations == [], "\n".join(violations)


def test_the_flow_host_is_the_one_declared_dependency() -> None:
    project = tomllib.loads(_PYPROJECT.read_text(encoding="utf-8"))["project"]
    assert project["dependencies"] == ["devscene-flow-host"]
