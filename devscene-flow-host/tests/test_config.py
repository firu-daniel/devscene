"""The rule this file exists to enforce: `read_config` reads `stateDir`, `scriptsDir` and `phases`
from `devscene.config.json` as the bash walker's readers do (`hr_config_dir` / `hr_state_dir`,
`hr_scripts_dir`, `hr_phase_enabled`), reads `defaultBranch` as a string, `layers` into
`LayerConfig` values in order, `commands.typecheck` and `commands.devServer` as written or `None`,
`docs.root` with no trailing `/` or `None`, `projectName` and `parity.referenceName` as written or
`None`, `qa.portSeed` or `3001`, and raises `RecordError` with one exact line for each record it
cannot read.

Every case plants its configuration under `tmp_path`; every expected value is written from the
rules in the task plan, never taken from `read_config`'s output.

Deliberately not covered:
- An `OSError` other than a missing file, which propagates unwrapped: no portable way to plant
  one under `tmp_path`.
"""

import dataclasses
from pathlib import Path

import pytest

from devscene_flow_host.records.config import HarnessConfig, LayerConfig, read_config
from devscene_flow_host.records.errors import RecordError


def _plant(root: Path, text: str) -> Path:
    (root / "devscene.config.json").write_text(text, encoding="utf-8")
    return root


def _plant_bytes(root: Path, data: bytes) -> Path:
    (root / "devscene.config.json").write_bytes(data)
    return root


def test_a_full_configuration_is_read(tmp_path: Path) -> None:
    root = _plant(
        tmp_path,
        '{"defaultBranch": "main", "stateDir": "harness-runs/", "scriptsDir": "scripts/",'
        ' "phases": {"parity": true, "qa": false}}',
    )
    config = read_config(root)
    assert config.state_dir == "harness-runs"
    assert config.scripts_dir == "scripts"
    assert dict(config.phases) == {"parity": True, "qa": False, "docs": False}
    assert list(config.phases) == ["parity", "qa", "docs"]


def test_an_absent_state_dir_takes_the_default(tmp_path: Path) -> None:
    assert read_config(_plant(tmp_path, '{"defaultBranch": "main"}')).state_dir == "devscene"


def test_a_state_dir_of_only_slashes_takes_the_default(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "stateDir": "/"}')
    assert read_config(root).state_dir == "devscene"


def test_every_trailing_slash_is_stripped(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "stateDir": "a//"}')
    assert read_config(root).state_dir == "a"


def test_absent_phases_are_all_off(tmp_path: Path) -> None:
    config = read_config(_plant(tmp_path, '{"defaultBranch": "main"}'))
    assert dict(config.phases) == {"parity": False, "qa": False, "docs": False}


def test_a_non_boolean_phase_is_unresolvable(tmp_path: Path) -> None:
    config = read_config(_plant(tmp_path, '{"defaultBranch": "main", "phases": {"qa": "yes"}}'))
    assert dict(config.phases) == {"parity": False, "qa": None, "docs": False}


@pytest.mark.parametrize(
    "text",
    [
        '{"defaultBranch": "main", "phases": []}',
        '{"defaultBranch": "main", "phases": null}',
        '{"defaultBranch": "main", "phases": "x"}',
    ],
)
def test_phases_that_are_not_an_object_are_all_off(tmp_path: Path, text: str) -> None:
    config = read_config(_plant(tmp_path, text))
    assert dict(config.phases) == {"parity": False, "qa": False, "docs": False}


def test_a_null_phase_is_off(tmp_path: Path) -> None:
    config = read_config(_plant(tmp_path, '{"defaultBranch": "main", "phases": {"qa": null}}'))
    assert dict(config.phases) == {"parity": False, "qa": False, "docs": False}


def test_a_null_state_dir_takes_the_default(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "stateDir": null}')
    assert read_config(root).state_dir == "devscene"


def test_a_missing_file_is_a_record_error(tmp_path: Path) -> None:
    with pytest.raises(RecordError) as error:
        read_config(tmp_path)
    assert str(error.value) == f"no devscene.config.json at {tmp_path}"


def test_bytes_that_are_not_utf8_are_not_valid_json(tmp_path: Path) -> None:
    root = _plant_bytes(tmp_path, b'{"stateDir": "\xff"}')
    with pytest.raises(RecordError) as error:
        read_config(root)
    assert str(error.value) == f"{tmp_path / 'devscene.config.json'}: not valid JSON"


def test_text_that_is_not_json_is_not_valid_json(tmp_path: Path) -> None:
    root = _plant(tmp_path, "x")
    with pytest.raises(RecordError) as error:
        read_config(root)
    assert str(error.value) == f"{tmp_path / 'devscene.config.json'}: not valid JSON"


def test_a_top_level_that_is_not_an_object_is_a_record_error(tmp_path: Path) -> None:
    root = _plant(tmp_path, "[]")
    with pytest.raises(RecordError) as error:
        read_config(root)
    assert str(error.value) == f"{tmp_path / 'devscene.config.json'}: not a JSON object"


@pytest.mark.parametrize("text", ["{}", '{"defaultBranch": ""}', '{"defaultBranch": null}'])
def test_a_missing_default_branch_is_a_record_error(tmp_path: Path, text: str) -> None:
    root = _plant(tmp_path, text)
    with pytest.raises(RecordError) as error:
        read_config(root)
    assert str(error.value) == f"{tmp_path / 'devscene.config.json'}: no defaultBranch"


def test_the_default_branch_is_read(tmp_path: Path) -> None:
    assert read_config(_plant(tmp_path, '{"defaultBranch": "main"}')).default_branch == "main"


def test_a_default_branch_that_is_not_a_string_is_a_record_error(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": 5}')
    with pytest.raises(RecordError) as error:
        read_config(root)
    assert str(error.value) == f"{tmp_path / 'devscene.config.json'}: defaultBranch is not a string"


def test_a_state_dir_that_is_not_a_string_is_a_record_error(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "stateDir": 3}')
    with pytest.raises(RecordError) as error:
        read_config(root)
    assert str(error.value) == f"{tmp_path / 'devscene.config.json'}: stateDir is not a string"


@pytest.mark.parametrize(
    "text", ['{"defaultBranch": "main"}', '{"defaultBranch": "main", "scriptsDir": null}']
)
def test_an_absent_or_null_scripts_dir_takes_the_default(tmp_path: Path, text: str) -> None:
    assert read_config(_plant(tmp_path, text)).scripts_dir == "devscene-scripts"


def test_every_trailing_slash_is_stripped_from_scripts_dir(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "scriptsDir": "tools/scripts/"}')
    assert read_config(root).scripts_dir == "tools/scripts"


def test_a_scripts_dir_of_only_slashes_takes_the_default(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "scriptsDir": "//"}')
    assert read_config(root).scripts_dir == "devscene-scripts"


def test_a_scripts_dir_that_is_not_a_string_is_a_record_error(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "scriptsDir": ["x"]}')
    with pytest.raises(RecordError) as error:
        read_config(root)
    assert str(error.value) == f"{tmp_path / 'devscene.config.json'}: scriptsDir is not a string"


def test_a_layers_list_reads_into_layer_configs_in_order(tmp_path: Path) -> None:
    root = _plant(
        tmp_path,
        '{"defaultBranch": "main", "layers": ['
        '{"name": "cli", "path": "cli", "conventions": ".claude/context/cli.md"},'
        ' {"name": "general", "path": ".", "conventions": ".claude/context/conventions.md"}]}',
    )
    assert read_config(root).layers == (
        LayerConfig(name="cli", path="cli", conventions=".claude/context/cli.md"),
        LayerConfig(name="general", path=".", conventions=".claude/context/conventions.md"),
    )


def test_an_absent_layers_key_reads_no_layers(tmp_path: Path) -> None:
    assert read_config(_plant(tmp_path, '{"defaultBranch": "main"}')).layers == ()


@pytest.mark.parametrize(
    "entry",
    [
        '"cli"',
        '{"name": "cli", "path": "cli"}',
        '{"name": "cli", "path": "cli", "conventions": 3}',
    ],
)
def test_a_malformed_layer_entry_is_a_record_error(tmp_path: Path, entry: str) -> None:
    root = _plant(
        tmp_path,
        '{"defaultBranch": "main", "layers": ['
        '{"name": "general", "path": ".", "conventions": "c.md"}, ' + entry + "]}",
    )
    with pytest.raises(RecordError) as error:
        read_config(root)
    assert (
        str(error.value)
        == "devscene.config.json: layers[1] is not a {name, path, conventions} object"
    )


def test_a_layers_value_that_is_not_an_array_is_a_record_error(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "layers": {}}')
    with pytest.raises(RecordError) as error:
        read_config(root)
    assert str(error.value) == "devscene.config.json: layers is not an array"


def test_the_typecheck_command_is_read_as_written(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "commands": {"typecheck": " <none> "}}')
    assert read_config(root).typecheck_command == " <none> "


@pytest.mark.parametrize(
    "text",
    [
        '{"defaultBranch": "main"}',
        '{"defaultBranch": "main", "commands": {"test": "t"}}',
        '{"defaultBranch": "main", "commands": {"typecheck": null}}',
        '{"defaultBranch": "main", "commands": "typecheck"}',
    ],
)
def test_an_unset_typecheck_command_is_none(tmp_path: Path, text: str) -> None:
    assert read_config(_plant(tmp_path, text)).typecheck_command is None


def test_a_typecheck_command_that_is_not_a_string_is_a_record_error(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "commands": {"typecheck": ["x"]}}')
    with pytest.raises(RecordError) as error:
        read_config(root)
    assert str(error.value) == (
        f"{tmp_path / 'devscene.config.json'}: commands.typecheck is not a string"
    )


def test_the_dev_server_command_and_the_port_seed_are_read(tmp_path: Path) -> None:
    root = _plant(
        tmp_path,
        '{"defaultBranch": "main", "commands": {"devServer": "bash s.sh"},'
        ' "qa": {"portSeed": 4100}}',
    )
    config = read_config(root)
    assert (config.dev_server_command, config.qa_port_seed) == ("bash s.sh", 4100)


def test_a_dev_server_command_that_is_not_a_string_is_a_record_error(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "commands": {"devServer": 3}}')
    with pytest.raises(RecordError) as error:
        read_config(root)
    assert str(error.value) == (
        f"{tmp_path / 'devscene.config.json'}: commands.devServer is not a string"
    )


@pytest.mark.parametrize(
    "text",
    [
        '{"defaultBranch": "main"}',
        '{"defaultBranch": "main", "qa": null}',
        '{"defaultBranch": "main", "qa": {}}',
        '{"defaultBranch": "main", "qa": {"portSeed": "4100"}}',
        '{"defaultBranch": "main", "qa": {"portSeed": true}}',
    ],
)
def test_an_unset_dev_server_is_none_and_an_unusable_port_seed_the_default(
    tmp_path: Path, text: str
) -> None:
    config = read_config(_plant(tmp_path, text))
    assert (config.dev_server_command, config.qa_port_seed) == (None, 3001)


@pytest.mark.parametrize("value", ["docs/reference", "docs/reference/"])
def test_the_docs_root_is_read_with_no_trailing_slash(tmp_path: Path, value: str) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "docs": {"root": "' + value + '"}}')
    assert read_config(root).docs_root == "docs/reference"


@pytest.mark.parametrize(
    "text",
    [
        '{"defaultBranch": "main"}',
        '{"defaultBranch": "main", "docs": null}',
        '{"defaultBranch": "main", "docs": "docs"}',
        '{"defaultBranch": "main", "docs": {}}',
        '{"defaultBranch": "main", "docs": {"root": null}}',
        '{"defaultBranch": "main", "docs": {"root": 3}}',
        '{"defaultBranch": "main", "docs": {"root": ""}}',
        '{"defaultBranch": "main", "docs": {"root": "/"}}',
    ],
)
def test_an_unset_or_unusable_docs_root_is_none(tmp_path: Path, text: str) -> None:
    assert read_config(_plant(tmp_path, text)).docs_root is None


def test_the_project_name_is_read(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "projectName": "Notes App"}')
    assert read_config(root).project_name == "Notes App"


@pytest.mark.parametrize(
    "text",
    [
        '{"defaultBranch": "main"}',
        '{"defaultBranch": "main", "projectName": null}',
        '{"defaultBranch": "main", "projectName": ""}',
        '{"defaultBranch": "main", "projectName": 3}',
    ],
)
def test_an_unset_or_unusable_project_name_is_none(tmp_path: Path, text: str) -> None:
    assert read_config(_plant(tmp_path, text)).project_name is None


def test_the_reference_name_is_read(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "parity": {"referenceName": "the old app"}}')
    assert read_config(root).reference_name == "the old app"


@pytest.mark.parametrize(
    "text",
    [
        '{"defaultBranch": "main"}',
        '{"defaultBranch": "main", "parity": null}',
        '{"defaultBranch": "main", "parity": [{"referenceName": "the old app"}]}',
        '{"defaultBranch": "main", "parity": {}}',
        '{"defaultBranch": "main", "parity": {"referenceName": null}}',
        '{"defaultBranch": "main", "parity": {"referenceName": ""}}',
        '{"defaultBranch": "main", "parity": {"referenceName": 3}}',
    ],
)
def test_an_unset_or_unusable_reference_name_is_none(tmp_path: Path, text: str) -> None:
    assert read_config(_plant(tmp_path, text)).reference_name is None


def test_a_malformed_end_of_run_checks_list_does_not_break_the_read(tmp_path: Path) -> None:
    root = _plant(tmp_path, '{"defaultBranch": "main", "endOfRunChecks": [{"check": "/a"}, 3]}')
    assert read_config(root).default_branch == "main"


def test_the_config_is_frozen_and_its_phases_cannot_be_assigned(tmp_path: Path) -> None:
    config: HarnessConfig = read_config(_plant(tmp_path, '{"defaultBranch": "main"}'))
    with pytest.raises(dataclasses.FrozenInstanceError):
        config.phases = {}  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        config.default_branch = "other"  # type: ignore[misc]
    with pytest.raises(TypeError):
        config.phases["qa"] = True  # type: ignore[index]
