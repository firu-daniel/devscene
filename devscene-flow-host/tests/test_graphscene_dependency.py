"""The rule this file exists to enforce: the workspace's one lock follows every member. This
package's environment imports the checkout's own GraphScene, the `graphscene/` workspace member of
this very checkout; the checkout root's `uv.lock` resolves GraphScene from that member, and records
for every member the root `pyproject.toml` lists exactly the runtime dependencies, and their
version specifiers, that member's `pyproject.toml` declares.

Deliberately not covered:
- Resolved dependency versions: the lock pins them, and only a re-lock moves them.
- Extras and environment markers on a member's requirements.
- A member's `dev` group: it never reaches the shipped environment.
"""

import re
import tomllib
from pathlib import Path

import graphscene

from requirement_names import dependency_name

_REQUIREMENT = re.compile(r"([A-Za-z0-9][A-Za-z0-9._-]*)\s*(?:\[[^\]]*\])?\s*([^;]*)")


def _specifier_set(text: str) -> frozenset[str]:
    return frozenset(part.replace(" ", "") for part in text.split(",") if part.strip())


def _declared_requirement(requirement: str) -> tuple[str, frozenset[str]]:
    match = _REQUIREMENT.match(requirement.strip())
    if match is None:
        raise ValueError(f"unparseable dependency: {requirement!r}")
    return dependency_name(match.group(1)), _specifier_set(match.group(2))


_ROOT = Path(__file__).resolve().parents[1]
_CHECKOUT = Path(__file__).resolve().parents[2]
_PYPROJECT = _ROOT / "pyproject.toml"
_LOCK = _CHECKOUT / "uv.lock"
_WORKSPACE = _CHECKOUT / "pyproject.toml"

_RELOCK = "bash scripts/python-service.sh --package devscene-flow-host lock"


def _lock_entries(name: str) -> list[dict[str, object]]:
    lock = tomllib.loads(_LOCK.read_text(encoding="utf-8"))
    return [entry for entry in lock["package"] if entry["name"] == name]


def test_graphscene_imports_from_this_checkouts_sibling() -> None:
    expected = _CHECKOUT / "graphscene" / "src" / "graphscene" / "__init__.py"
    assert Path(graphscene.__file__).resolve() == expected


def test_the_manifest_sources_graphscene_from_the_workspace() -> None:
    sources = tomllib.loads(_PYPROJECT.read_text(encoding="utf-8"))["tool"]["uv"]["sources"]
    assert sources["graphscene"] == {"workspace": True}


def test_the_lock_resolves_graphscene_from_the_workspace_member() -> None:
    entries = _lock_entries("graphscene")
    assert len(entries) == 1, f"uv.lock has no single graphscene entry; re-lock: {_RELOCK}"
    assert entries[0]["source"] == {"editable": "graphscene"}, f"re-lock: {_RELOCK}"


def test_the_lock_records_every_members_declared_dependencies() -> None:
    workspace = tomllib.loads(_WORKSPACE.read_text(encoding="utf-8"))["tool"]["uv"]["workspace"]
    for member in workspace["members"]:
        manifest = _CHECKOUT / member / "pyproject.toml"
        project = tomllib.loads(manifest.read_text(encoding="utf-8"))["project"]
        entries = _lock_entries(project["name"])
        assert len(entries) == 1, f"uv.lock has no single {member} entry; re-lock: {_RELOCK}"
        metadata = entries[0]["metadata"]
        assert isinstance(metadata, dict)
        locked = {
            (dependency_name(item["name"]), _specifier_set(item.get("specifier", "")))
            for item in metadata.get("requires-dist", [])
        }
        declared = {_declared_requirement(item) for item in project.get("dependencies", [])}
        assert locked == declared, (
            f"uv.lock is stale against {member}'s manifest; re-lock: {_RELOCK}"
        )
