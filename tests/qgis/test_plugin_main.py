#! python3

"""The plugin in QGIS: its toolbar, its actions and the DicoGIS window.

DicoGIS itself is replaced by a fake window, except in the last test, which opens
the real one when it's installed or embedded.
"""

# standard library
import importlib.util
import logging
import sys
from types import ModuleType

# 3rd party
import pytest
from qgis.core import Qgis
from qgis.PyQt.QtCore import QCoreApplication, QEvent, pyqtSignal
from qgis.PyQt.QtWidgets import QMainWindow, QToolBar

# project
from qgis_dicogis import plugin_main
from qgis_dicogis.embedded_libs import add_embedded_libs_to_path
from qgis_dicogis.plugin_main import (
    DICOGIS_LOGGER_NAME,
    OBJECT_NAME_ACTION_HELP,
    OBJECT_NAME_ACTION_OPEN,
    OBJECT_NAME_ACTION_SETTINGS,
    OBJECT_NAME_TOOLBAR,
    DicogisPlugin,
)


# ############################################################################
# ########## Fakes and fixtures ####
# ##################################


class FakeDicoGIS(QMainWindow):
    """Stands for dicogis.ui.mw_dicogis.DicoGIS."""

    run_finished = pyqtSignal(str)


class OldFakeDicoGIS(QMainWindow):
    """A DicoGIS older than 4.2.1: no run_finished signal."""


def fake_dicogis(
    monkeypatch: pytest.MonkeyPatch, window_class: type[QMainWindow] | None
) -> None:
    """Make `import dicogis.ui.mw_dicogis` give window_class, or fail if None."""
    monkeypatch.setattr(plugin_main, "add_embedded_libs_to_path", lambda: False)
    about = ModuleType("dicogis.__about__")
    about.__version__ = "4.2.1"
    monkeypatch.setitem(sys.modules, "dicogis", ModuleType("dicogis"))
    monkeypatch.setitem(sys.modules, "dicogis.__about__", about)
    monkeypatch.setitem(sys.modules, "dicogis.ui", ModuleType("dicogis.ui"))
    if window_class is None:
        # None in sys.modules: the import raises ImportError
        monkeypatch.setitem(sys.modules, "dicogis.ui.mw_dicogis", None)
    else:
        module = ModuleType("dicogis.ui.mw_dicogis")
        module.DicoGIS = window_class
        monkeypatch.setitem(sys.modules, "dicogis.ui.mw_dicogis", module)


def delete_closed_windows() -> None:
    """Process the deleteLater() of the windows closed (WA_DeleteOnClose)."""
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


@pytest.fixture
def plugin(qgis_iface):
    """The plugin, its interface loaded, unloaded after the test."""
    qgis_iface.messageBar().clear_messages()
    plg = DicogisPlugin(qgis_iface)
    plg.initGui()
    yield plg
    plg.unload()
    delete_closed_windows()


# ############################################################################
# ########## Tests #################
# ##################################


def test_objects_named(plugin: DicogisPlugin, qgis_iface):
    """Toolbar and actions have an objectName, for QGIS's saved state and
    interface customization."""
    toolbar = qgis_iface.mainWindow().findChild(QToolBar, OBJECT_NAME_TOOLBAR)
    assert toolbar is plugin.toolbar
    assert plugin.action_open in toolbar.actions()
    assert plugin.action_open.objectName() == OBJECT_NAME_ACTION_OPEN
    assert plugin.action_help.objectName() == OBJECT_NAME_ACTION_HELP
    assert plugin.action_settings.objectName() == OBJECT_NAME_ACTION_SETTINGS


def test_dicogis_not_imported_when_loaded(plugin: DicogisPlugin):
    """QGIS starts without importing DicoGIS: only the first click does."""
    assert plugin.dicogis_window is None
    assert plugin.dicogis_log_handler is None


def test_open_without_dicogis(
    plugin: DicogisPlugin, qgis_iface, monkeypatch: pytest.MonkeyPatch
):
    fake_dicogis(monkeypatch, None)

    plugin.open_dicogis()

    assert plugin.dicogis_window is None
    assert qgis_iface.messageBar().get_messages(Qgis.MessageLevel.Critical)


def test_open_too_old_dicogis(
    plugin: DicogisPlugin, qgis_iface, monkeypatch: pytest.MonkeyPatch
):
    fake_dicogis(monkeypatch, OldFakeDicoGIS)

    plugin.open_dicogis()

    assert plugin.dicogis_window is None
    messages = qgis_iface.messageBar().get_messages(Qgis.MessageLevel.Critical)
    assert any("4.2.1" in message for message in messages)


def test_single_window(
    plugin: DicogisPlugin, qgis_iface, monkeypatch: pytest.MonkeyPatch
):
    """A click brings the open window to the front, a click after it was closed
    opens a new one."""
    fake_dicogis(monkeypatch, FakeDicoGIS)

    plugin.open_dicogis()
    window = plugin.dicogis_window
    assert isinstance(window, FakeDicoGIS)
    assert window.parent() is qgis_iface.mainWindow()
    assert window.isVisible()

    plugin.open_dicogis()
    assert plugin.dicogis_window is window

    window.close()
    delete_closed_windows()
    assert plugin.dicogis_window is None

    plugin.open_dicogis()
    assert plugin.dicogis_window is not None


def test_run_finished_in_message_bar(
    plugin: DicogisPlugin, qgis_iface, monkeypatch: pytest.MonkeyPatch
):
    fake_dicogis(monkeypatch, FakeDicoGIS)
    plugin.open_dicogis()

    plugin.dicogis_window.run_finished.emit("12 datasets described")

    messages = qgis_iface.messageBar().get_messages(Qgis.MessageLevel.Success)
    assert any("12 datasets described" in message for message in messages)


def test_dicogis_logs_relayed_then_removed(
    plugin: DicogisPlugin, monkeypatch: pytest.MonkeyPatch
):
    fake_dicogis(monkeypatch, FakeDicoGIS)
    plugin.open_dicogis()
    handler = plugin.dicogis_log_handler

    assert handler in logging.getLogger(DICOGIS_LOGGER_NAME).handlers

    plugin.unload()
    assert handler not in logging.getLogger(DICOGIS_LOGGER_NAME).handlers
    assert plugin.dicogis_window is None
    # the fixture unloads too
    plugin.initGui()


def test_real_dicogis_opens(plugin: DicogisPlugin):
    """The real DicoGIS window, embedded or installed, opens inside QGIS."""
    # skipped only when DicoGIS is neither embedded nor installed: once it's there,
    # failing to import it is what this test is meant to catch
    add_embedded_libs_to_path()
    if importlib.util.find_spec("dicogis") is None:
        pytest.skip("DicoGIS neither embedded nor installed")

    plugin.open_dicogis()

    assert plugin.dicogis_window is not None
    assert plugin.dicogis_window.isVisible()
