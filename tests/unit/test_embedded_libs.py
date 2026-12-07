#! python3

"""Embedded packages put on sys.path (no QGIS needed)."""

# standard library
import sys
from pathlib import Path

# 3rd party
import pytest

# project
from qgis_dicogis.embedded_libs import (
    ENV_EMBEDDED_LIBS,
    EmbeddedLibsMode,
    add_embedded_libs_to_path,
    embedded_libs_mode,
)


@pytest.fixture
def clean_sys_path(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """sys.path restored after the test."""
    path = list(sys.path)
    monkeypatch.setattr(sys, "path", path)
    return path


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("append", EmbeddedLibsMode.APPEND),
        (" PREPEND ", EmbeddedLibsMode.PREPEND),
        ("off", EmbeddedLibsMode.OFF),
        ("whatever", EmbeddedLibsMode.APPEND),
    ],
)
def test_mode_from_value(value: str, expected: EmbeddedLibsMode):
    assert embedded_libs_mode(value) is expected


def test_mode_from_environment(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv(ENV_EMBEDDED_LIBS, raising=False)
    assert embedded_libs_mode() is EmbeddedLibsMode.APPEND
    monkeypatch.setenv(ENV_EMBEDDED_LIBS, "prepend")
    assert embedded_libs_mode() is EmbeddedLibsMode.PREPEND


def test_append_once(tmp_path: Path, clean_sys_path: list[str]):
    assert add_embedded_libs_to_path(EmbeddedLibsMode.APPEND, tmp_path)
    assert add_embedded_libs_to_path(EmbeddedLibsMode.APPEND, tmp_path)
    assert sys.path[-1] == str(tmp_path)
    assert sys.path.count(str(tmp_path)) == 1


def test_prepend(tmp_path: Path, clean_sys_path: list[str]):
    assert add_embedded_libs_to_path(EmbeddedLibsMode.PREPEND, tmp_path)
    assert sys.path[0] == str(tmp_path)


def test_off_or_missing_folder(tmp_path: Path, clean_sys_path: list[str]):
    before = list(sys.path)
    assert not add_embedded_libs_to_path(EmbeddedLibsMode.OFF, tmp_path)
    assert not add_embedded_libs_to_path(EmbeddedLibsMode.APPEND, tmp_path / "no")
    assert sys.path == before
