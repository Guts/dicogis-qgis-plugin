# Manage translations

The plugin translates its own texts (menu, toolbar, settings page, error messages): the DicoGIS window brings its translations with the embedded `dicogis` package.

## Requirements

`pylupdate6` comes with PyQt6, `lrelease` and `linguist` with the Qt 6 tools. Typically on Ubuntu:

```sh
sudo apt install pyqt6-dev-tools qt6-l10n-tools qt6-tools-dev-tools
export PATH="/usr/lib/qt6/bin:$PATH"
```

## Workflow

1. Update the `.ts` files from the `.py` and `.ui` files of the plugin:

    ```sh
    pylupdate6 --no-obsolete --exclude "embedded_external_libs/*" qgis_dicogis --ts qgis_dicogis/resources/i18n/qgis_dicogis_fr.ts
    ```

1. Translate with Qt Linguist (`linguist qgis_dicogis/resources/i18n/*.ts`) or directly in the `.ts` files.

1. Compile them to test locally:

    ```sh
    lrelease qgis_dicogis/resources/i18n/*.ts
    ```

The `.qm` files aren't versioned: the packaging workflow compiles them. The plugin loads `qgis_dicogis_<language>.qm`, the language being the two first letters of the locale of QGIS. To add a language, create its `.ts` file with the first command (`--ts qgis_dicogis/resources/i18n/qgis_dicogis_<language>.ts`).
