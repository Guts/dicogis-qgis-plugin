#! python3

"""Keep only the runtime code of the packages embedded in the plugin.

`pip install --target` brings the metadata of each package (`*.dist-info`), and some
packages ship their tests, examples or docs: useless inside QGIS, they weigh in the zip
and get scanned by plugins.qgis.org (pgserviceparser's README, in its METADATA, holds an
example password). Their licences are kept apart, in `LICENSES/<distribution>/`, as their
terms ask.

Usage: python scripts/prune_embedded_libs.py diqogis/embedded_external_libs
"""

# standard
import shutil
import sys
from pathlib import Path


# folders that no embedded package needs at runtime
PRUNED_FOLDER_NAMES: frozenset[str] = frozenset(
    {"__pycache__", "docs", "examples", "test", "tests"}
)
PRUNED_FILE_SUFFIXES: frozenset[str] = frozenset({".ipynb", ".pyc", ".pyi"})
LICENSE_PREFIXES: tuple[str, ...] = ("copying", "licence", "license", "notice")


def keep_licenses(dist_info: Path, licenses_folder: Path) -> list[Path]:
    """Copy the licence files of a distribution out of its metadata folder.

    :param dist_info: `<name>-<version>.dist-info` folder
    :param licenses_folder: folder receiving a subfolder per distribution
    :return: copied files
    """
    distribution = dist_info.name.removesuffix(".dist-info").rsplit("-", 1)[0]
    copied: list[Path] = []
    for path in sorted(dist_info.rglob("*")):
        if path.is_file() and path.name.lower().startswith(LICENSE_PREFIXES):
            target = licenses_folder / distribution / path.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            copied.append(target)
    return copied


def prune(libs_folder: Path) -> list[Path]:
    """Remove what isn't runtime code from the embedded packages.

    :param libs_folder: folder where the packages were installed with `pip --target`
    :return: removed files and folders
    """
    removed: list[Path] = []
    for dist_info in sorted(libs_folder.glob("*.dist-info")):
        keep_licenses(dist_info, libs_folder / "LICENSES")
        shutil.rmtree(dist_info)
        removed.append(dist_info)

    # deepest first, so that a pruned folder is never walked after its removal
    for path in sorted(
        libs_folder.rglob("*"), key=lambda p: len(p.parts), reverse=True
    ):
        if path.is_dir() and path.name in PRUNED_FOLDER_NAMES:
            shutil.rmtree(path)
            removed.append(path)
        elif path.is_file() and path.suffix in PRUNED_FILE_SUFFIXES:
            path.unlink()
            removed.append(path)
    return removed


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    if not folder.is_dir():
        sys.exit(f"No folder {folder}.")
    for removed_path in prune(folder):
        print(f"Removed {removed_path}")  # noqa: T201 - command-line output
