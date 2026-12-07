#! python3

"""Python packages embedded in the plugin: DicoGIS and what QGIS doesn't ship.

They're installed in `embedded_external_libs/` when the plugin is packaged
(`requirements/embedded.txt`) and put on `sys.path` when DicoGIS is first opened,
not when QGIS loads the plugin. No QGIS import here: tested without QGIS.
"""

# ############################################################################
# ########## Libraries #############
# ##################################

# standard library
import logging
import os
import sys
from enum import StrEnum
from pathlib import Path

# project
from qgis_dicogis.__about__ import DIR_PLUGIN_ROOT


# ############################################################################
# ########## Globals ###############
# ##################################

DIR_EMBEDDED_LIBS: Path = DIR_PLUGIN_ROOT / "embedded_external_libs"
ENV_EMBEDDED_LIBS: str = "QGIS_DICOGIS_EMBEDDED_LIBS"

logger = logging.getLogger(__name__)


# ############################################################################
# ########## Classes ###############
# ##################################


class EmbeddedLibsMode(StrEnum):
    """Where the embedded packages go on `sys.path`."""

    # after the packages of QGIS's Python: those already installed win
    APPEND = "append"
    # before them: the embedded versions win, for the whole QGIS process
    PREPEND = "prepend"
    # not at all: DicoGIS and its dependencies are installed in QGIS's Python
    OFF = "off"


# ############################################################################
# ########## Functions #############
# ##################################


def embedded_libs_mode(value: str | None = None) -> EmbeddedLibsMode:
    """Read the mode from its value or the environment variable.

    :param value: mode, QGIS_DICOGIS_EMBEDDED_LIBS if None
    :type value: str | None

    :return: the mode, APPEND when unset or unknown
    :rtype: EmbeddedLibsMode
    """
    if value is None:
        value = os.getenv(ENV_EMBEDDED_LIBS, EmbeddedLibsMode.APPEND)

    try:
        return EmbeddedLibsMode(value.strip().lower())
    except ValueError:
        logger.warning(
            f"Unknown value for {ENV_EMBEDDED_LIBS}: {value!r}, expected one of "
            f"{', '.join(EmbeddedLibsMode)}. Using {EmbeddedLibsMode.APPEND}."
        )
        return EmbeddedLibsMode.APPEND


def add_embedded_libs_to_path(
    mode: EmbeddedLibsMode | None = None, folder: Path = DIR_EMBEDDED_LIBS
) -> bool:
    """Put the folder of the embedded packages on `sys.path`, once.

    :param mode: where to put it, read from the environment if None
    :type mode: EmbeddedLibsMode | None
    :param folder: folder of the embedded packages
    :type folder: Path

    :return: True if the folder is on `sys.path` after the call
    :rtype: bool
    """
    if mode is None:
        mode = embedded_libs_mode()

    if mode is EmbeddedLibsMode.OFF:
        return False

    if not folder.is_dir():
        logger.warning(
            f"No embedded packages in {folder}: DicoGIS and its dependencies must "
            "be installed in the Python of QGIS."
        )
        return False

    folder_str = str(folder)
    if folder_str in sys.path:
        return True

    if mode is EmbeddedLibsMode.PREPEND:
        sys.path.insert(0, folder_str)
    else:
        sys.path.append(folder_str)
    logger.debug(f"Embedded packages ({mode}): {folder_str}")
    return True
