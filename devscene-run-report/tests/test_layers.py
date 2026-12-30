"""The rule this file exists to enforce: the package is three layers, `devscene_run_report.commands`
over `devscene_run_report.render` over `devscene_run_report.records`, and an import only ever
points downward; `graphscene` is imported nowhere in it.

The rule is the two `import-linter` contracts in `devscene-run-report/pyproject.toml`,
`devscene-run-report-layers` and `devscene-run-report-no-graphscene`. Every case here runs those
committed contracts, against the real package and against planted packages that break one each,
as `devscene-flow-host/tests/test_layers.py` runs its own.

Deliberately not covered:
- An import whose module name is computed at run time, or passed to `importlib.import_module`,
  is invisible to `import-linter`; `tests/test_boundary.py` reads the constant-name form.
- Which part of the flow host the package may import: `tests/test_boundary.py`, because
  `import-linter` cannot narrow an external package.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

_PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"

_PROGRAM = (
    "import sys\n"
    "from importlinter.cli import lint_imports\n"
    "sys.exit(lint_imports(config_filename=sys.argv[1], no_cache=True, no_logo=True))\n"
)

# Each layer module imports only what its layer may.
_CLEAN_PLANT: dict[str, str] = {
    "__init__.py": "",
    "records/__init__.py": "",
    "records/core.py": "import json\n",
    "render/__init__.py": "",
    "render/page.py": "import devscene_run_report.records.core\n",
    "commands/__init__.py": "",
    "commands/cli.py": (
        "import devscene_run_report.render.page\nimport devscene_run_report.records.core\n"
    ),
}


def _lint(cwd: Path, pythonpath: Path | None) -> subprocess.CompletedProcess[str]:
    env = None
    if pythonpath is not None:
        env = dict(os.environ)
        env["PYTHONPATH"] = str(pythonpath)
    return subprocess.run(
        [sys.executable, "-c", _PROGRAM, str(_PYPROJECT)],
        cwd=cwd,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def _plant(root: Path, extra: dict[str, str]) -> Path:
    package = root / "devscene_run_report"
    for relative, source in _CLEAN_PLANT.items():
        path = package / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding="utf-8")
    for relative, line in extra.items():
        path = package / relative
        existing = path.read_text(encoding="utf-8") if path.exists() else ""
        path.write_text(existing + line + "\n", encoding="utf-8")
    return root


def test_the_real_package_keeps_both_contracts(tmp_path: Path) -> None:
    result = _lint(tmp_path, None)
    assert result.returncode == 0, result.stdout + result.stderr
    assert not (tmp_path / ".import_linter_cache").exists()


def test_a_clean_planted_package_keeps_both_contracts(tmp_path: Path) -> None:
    root = _plant(tmp_path, {})
    result = _lint(root, root)
    assert result.returncode == 0, result.stdout + result.stderr


# (planted module, added import, broken contract's name, the report's header naming the
# importing module, its chain line naming importer and imported), hand-read from a first run of
# each case. The header is matched up to `import` because the report wraps a long one there.
_VIOLATIONS: list[tuple[str, str, str, str, str]] = [
    (
        "render/page.py",
        "import devscene_run_report.commands.cli",
        "Layers import downward only: commands over render over records BROKEN",
        "devscene_run_report.render is not allowed to import",
        "- devscene_run_report.render.page -> devscene_run_report.commands.cli (l.2)\n",
    ),
    (
        "records/core.py",
        "import graphscene",
        "graphscene is never imported BROKEN",
        "devscene_run_report is not allowed to import graphscene:",
        "-   devscene_run_report.records.core -> graphscene (l.2)\n",
    ),
]


@pytest.mark.parametrize(("module", "line", "contract", "header", "chain"), _VIOLATIONS)
def test_a_planted_violation_breaks_its_contract(
    tmp_path: Path, module: str, line: str, contract: str, header: str, chain: str
) -> None:
    root = _plant(tmp_path, {module: line})
    result = _lint(root, root)
    output = result.stdout + result.stderr
    assert result.returncode != 0, (module, line, output)
    assert contract in output, (module, line, output)
    assert header in output, (module, line, output)
    assert chain in output, (module, line, output)
    assert "does not exist" not in output, (module, line, output)
    assert "include_external_packages" not in output, (module, line, output)
