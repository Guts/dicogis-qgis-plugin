#! python3

"""Translation files of the plugin.

Usage from the repo root folder:

.. code-block:: bash

    python -m pytest tests/unit/test_i18n_files.py -v
"""

# standard
import re

# project
from diqogis.__about__ import DIR_PLUGIN_ROOT


def test_translations_named_after_the_plugin_folder() -> None:
    """The plugin loads <folder>_<language>.qm, compiled from the .ts of same stem."""
    ts_files = sorted((DIR_PLUGIN_ROOT / "resources" / "i18n").glob("*.ts"))

    assert ts_files
    for ts_file in ts_files:
        assert re.fullmatch(rf"{DIR_PLUGIN_ROOT.name}_[a-z]{{2}}", ts_file.stem), (
            ts_file
        )
