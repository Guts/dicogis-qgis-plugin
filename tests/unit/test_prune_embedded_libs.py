#! python3

"""Tests of the pruning of the embedded packages.

Usage from the repo root folder:

.. code-block:: bash

    python -m pytest tests/unit/test_prune_embedded_libs.py -v
"""

# standard
from pathlib import Path

# project
from scripts.prune_embedded_libs import prune


def _write(path: Path, content: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def test_prune_keeps_runtime_code_and_licences(tmp_path: Path) -> None:
    """Metadata, tests and caches go, code, data files and licences stay."""
    kept = [
        _write(tmp_path / "pkg" / "__init__.py"),
        _write(tmp_path / "pkg" / "bin" / "img" / "logo.png"),
        _write(tmp_path / "pkg" / "locale" / "lang_FR.xml"),
    ]
    removed = [
        _write(tmp_path / "pkg-1.0.dist-info" / "METADATA", "password: 'example'"),
        _write(tmp_path / "pkg" / "tests" / "test_pkg.py"),
        _write(tmp_path / "pkg" / "sub" / "examples" / "demo.py"),
        _write(tmp_path / "pkg" / "__pycache__" / "mod.cpython-312.pyc"),
        _write(tmp_path / "pkg" / "notebook.ipynb"),
    ]
    _write(tmp_path / "pkg-1.0.dist-info" / "licenses" / "LICENSE", "MIT")

    prune(tmp_path)

    assert all(path.exists() for path in kept)
    assert not any(path.exists() for path in removed)
    assert not (tmp_path / "pkg-1.0.dist-info").exists()
    assert (tmp_path / "LICENSES" / "pkg" / "LICENSE").read_text() == "MIT"


def test_prune_twice_changes_nothing(tmp_path: Path) -> None:
    """A second run finds nothing to remove."""
    _write(tmp_path / "pkg" / "__init__.py")
    _write(tmp_path / "pkg-1.0.dist-info" / "LICENCE.rst", "MIT")

    prune(tmp_path)

    assert prune(tmp_path) == []
    assert (tmp_path / "LICENSES" / "pkg" / "LICENCE.rst").exists()
