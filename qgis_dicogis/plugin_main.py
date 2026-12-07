#! python3

"""Main plugin module."""

# standard
import logging
from functools import partial
from typing import TYPE_CHECKING

# PyQGIS
from qgis.core import Qgis, QgsApplication, QgsSettings
from qgis.gui import QgisInterface
from qgis.PyQt.QtCore import QCoreApplication, QLocale, Qt, QTranslator, QUrl
from qgis.PyQt.QtGui import QDesktopServices, QIcon
from qgis.PyQt.QtWidgets import QAction, QToolBar

# project
from qgis_dicogis.__about__ import (
    DIR_PLUGIN_ROOT,
    __icon_path__,
    __title__,
    __uri_homepage__,
)
from qgis_dicogis.embedded_libs import add_embedded_libs_to_path
from qgis_dicogis.gui.dlg_settings import PlgOptionsFactory
from qgis_dicogis.toolbelt import PlgLogger, PlgOptionsManager
from qgis_dicogis.toolbelt.log_handler import QgsMessageLogHandler


if TYPE_CHECKING:
    from dicogis.ui.mw_dicogis import DicoGIS


# ############################################################################
# ########## Globals ###############
# ##################################

# names of the objects added to the interface of QGIS (customization, saved state)
OBJECT_NAME_TOOLBAR: str = f"{__title__}_toolbar"
OBJECT_NAME_ACTION_OPEN: str = f"{__title__}_action_open"
OBJECT_NAME_ACTION_HELP: str = f"{__title__}_action_help"
OBJECT_NAME_ACTION_SETTINGS: str = f"{__title__}_action_settings"
OBJECT_NAME_ACTION_DOCUMENTATION: str = f"{__title__}_action_documentation"

# logger of the dicogis package, relayed to the messages panel of QGIS
DICOGIS_LOGGER_NAME: str = "dicogis"


# ############################################################################
# ########## Classes ###############
# ##################################


class DicogisPlugin:
    def __init__(self, iface: QgisInterface) -> None:
        """Constructor.

        :param iface: An interface instance that will be passed to this class which \
        provides the hook by which you can manipulate the QGIS application at run time.
        :type iface: QgsInterface
        """
        self.iface = iface
        self.log = PlgLogger().log

        # DicoGIS: imported and opened at the first click, not when QGIS starts
        self.dicogis_window: DicoGIS | None = None
        self.dicogis_log_handler: QgsMessageLogHandler | None = None

        # translation
        # initialize the locale
        self.locale: str = QgsSettings().value("locale/userLocale", QLocale().name())[
            0:2
        ]
        locale_path = (
            DIR_PLUGIN_ROOT
            / "resources"
            / "i18n"
            / f"{DIR_PLUGIN_ROOT.name}_{self.locale}.qm"
        )
        self.log(
            message=f"Translation: {self.locale}, {locale_path}",
            log_level=Qgis.MessageLevel.NoLevel,
        )
        self.translator: QTranslator | None = None
        if locale_path.exists():
            self.translator = QTranslator()
            self.translator.load(str(locale_path.resolve()))
            QCoreApplication.installTranslator(self.translator)

    def initGui(self) -> None:
        """Set up plugin UI elements."""

        # settings page within the QGIS preferences menu
        self.options_factory = PlgOptionsFactory()
        self.iface.registerOptionsWidgetFactory(self.options_factory)

        # -- Actions
        self.action_open = QAction(
            QIcon(str(__icon_path__)),
            self.tr("Open DicoGIS"),
            self.iface.mainWindow(),
        )
        self.action_open.setObjectName(OBJECT_NAME_ACTION_OPEN)
        self.action_open.setToolTip(
            self.tr("Inventory the geospatial datasets of a folder or a database")
        )
        self.action_open.triggered.connect(self.open_dicogis)

        self.action_help = QAction(
            QgsApplication.getThemeIcon("mActionHelpContents.svg"),
            self.tr("Help"),
            self.iface.mainWindow(),
        )
        self.action_help.setObjectName(OBJECT_NAME_ACTION_HELP)
        self.action_help.triggered.connect(
            partial(QDesktopServices.openUrl, QUrl(__uri_homepage__))
        )

        self.action_settings = QAction(
            QgsApplication.getThemeIcon("console/iconSettingsConsole.svg"),
            self.tr("Settings"),
            self.iface.mainWindow(),
        )
        self.action_settings.setObjectName(OBJECT_NAME_ACTION_SETTINGS)
        self.action_settings.triggered.connect(
            lambda: self.iface.showOptionsDialog(currentPage=f"mOptionsPage{__title__}")
        )

        # -- Toolbar: named, for QGIS to save its state and for customization
        self.toolbar: QToolBar = self.iface.addToolBar(__title__)
        self.toolbar.setObjectName(OBJECT_NAME_TOOLBAR)
        self.toolbar.addAction(self.action_open)

        # -- Menu
        self.iface.addPluginToMenu(__title__, self.action_open)
        self.iface.addPluginToMenu(__title__, self.action_settings)
        self.iface.addPluginToMenu(__title__, self.action_help)

        # -- Help menu: documentation
        self.iface.pluginHelpMenu().addSeparator()
        self.action_help_plugin_menu_documentation = QAction(
            QIcon(str(__icon_path__)),
            f"{__title__} - Documentation",
            self.iface.mainWindow(),
        )
        self.action_help_plugin_menu_documentation.setObjectName(
            OBJECT_NAME_ACTION_DOCUMENTATION
        )
        self.action_help_plugin_menu_documentation.triggered.connect(
            partial(QDesktopServices.openUrl, QUrl(__uri_homepage__))
        )

        self.iface.pluginHelpMenu().addAction(
            self.action_help_plugin_menu_documentation
        )

    def tr(self, message: str) -> str:
        """Get the translation for a string using Qt translation API.

        :param message: string to be translated.
        :type message: str

        :returns: Translated version of message.
        :rtype: str
        """
        return QCoreApplication.translate(self.__class__.__name__, message)

    def unload(self) -> None:
        """Cleans up when plugin is disabled/uninstalled."""
        # -- DicoGIS window and its logs
        if self.dicogis_window is not None:
            self.dicogis_window.close()
            self.dicogis_window = None
        self._remove_dicogis_log_handler()

        # -- Clean up menu
        self.iface.removePluginMenu(__title__, self.action_open)
        self.iface.removePluginMenu(__title__, self.action_help)
        self.iface.removePluginMenu(__title__, self.action_settings)

        # -- Clean up toolbar
        self.iface.mainWindow().removeToolBar(self.toolbar)
        self.toolbar.deleteLater()

        # -- Translator of the plugin
        if self.translator is not None:
            QCoreApplication.removeTranslator(self.translator)
            self.translator = None

        # -- Clean up preferences panel in QGIS settings
        self.iface.unregisterOptionsWidgetFactory(self.options_factory)

        # remove from QGIS help/extensions menu
        if self.action_help_plugin_menu_documentation:
            self.iface.pluginHelpMenu().removeAction(
                self.action_help_plugin_menu_documentation
            )

        # remove actions
        del self.action_open
        del self.action_settings
        del self.action_help

    def open_dicogis(self) -> None:
        """Open the DicoGIS window, or bring it to the front if it's already open.

        DicoGIS is imported here, at the first click: its embedded packages are
        put on sys.path only then, and QGIS doesn't start any slower.
        """
        if self.dicogis_window is not None:
            self.dicogis_window.showNormal()
            self.dicogis_window.raise_()
            self.dicogis_window.activateWindow()
            return

        add_embedded_libs_to_path()
        try:
            from dicogis.__about__ import __version__ as dicogis_version
            from dicogis.ui.mw_dicogis import DicoGIS
        except ImportError as err:
            self.log(
                message=self.tr(
                    "DicoGIS can't be loaded: {}. The plugin package may be "
                    "incomplete, see the documentation."
                ).format(err),
                log_level=Qgis.MessageLevel.Critical,
                push=True,
            )
            return

        # the signal comes with the changes making DicoGIS fit to be hosted by QGIS
        if not hasattr(DicoGIS, "run_finished"):
            self.log(
                message=self.tr(
                    "DicoGIS {} is too old to run inside QGIS: 4.2.1 or later is needed."
                ).format(dicogis_version),
                log_level=Qgis.MessageLevel.Critical,
                push=True,
            )
            return

        self._add_dicogis_log_handler()
        self.log(
            message=f"DicoGIS {dicogis_version} ({DicoGIS.__module__})",
            log_level=Qgis.MessageLevel.Info,
        )

        # a new window each time: DicoGIS removes its translators when it closes
        window = DicoGIS(self.iface.mainWindow())
        window.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        window.setWindowFlag(Qt.WindowType.Window)
        window.run_finished.connect(self._on_run_finished)
        window.destroyed.connect(self._on_dicogis_window_destroyed)
        self.dicogis_window = window
        window.show()

    def _on_run_finished(self, message: str) -> None:
        """Tell in the message bar of QGIS that a DicoGIS run ended.

        :param message: end of run message from DicoGIS
        :type message: str
        """
        self.log(message=message, log_level=Qgis.MessageLevel.Success, push=True)

    def _on_dicogis_window_destroyed(self) -> None:
        """Forget the closed DicoGIS window: the next click opens a new one."""
        self.dicogis_window = None

    def _add_dicogis_log_handler(self) -> None:
        """Relay the logs of DicoGIS to the messages panel of QGIS, once."""
        if self.dicogis_log_handler is not None:
            return

        level = (
            logging.DEBUG
            if PlgOptionsManager.get_plg_settings().debug_mode
            else logging.INFO
        )
        self.dicogis_log_handler = QgsMessageLogHandler(tag=__title__, level=level)
        dicogis_logger = logging.getLogger(DICOGIS_LOGGER_NAME)
        dicogis_logger.addHandler(self.dicogis_log_handler)
        dicogis_logger.setLevel(level)

    def _remove_dicogis_log_handler(self) -> None:
        """Stop relaying the logs of DicoGIS."""
        if self.dicogis_log_handler is None:
            return
        logging.getLogger(DICOGIS_LOGGER_NAME).removeHandler(self.dicogis_log_handler)
        self.dicogis_log_handler = None
