# DiqoGIS - DicoGIS in QGIS

[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white)](https://github.com/pre-commit/pre-commit)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Open [DicoGIS](https://github.com/Guts/DicoGIS) inside QGIS (4.4 or later): inventory the geospatial datasets of a folder tree or of PostGIS databases (CRS, geometry, fields, extent, size...), write them in an Excel workbook, JSON or ISO 19139 files, and publish them to a uData or GeoNetwork catalog.

The plugin embeds the `dicogis` Python package and the dependencies QGIS doesn't ship (openpyxl, pgserviceparser): nothing else to install. DicoGIS runs in the process of QGIS and leaves it as QGIS set it (GDAL settings, locale, translators).

- Documentation: <https://guts.github.io/dicogis-qgis-plugin/>
- DicoGIS itself (CLI, standalone application): <https://github.com/Guts/DicoGIS>

## Usage

Once installed, a **DiqoGIS** toolbar and a **Plugins > DiqoGIS** menu open the DicoGIS window. The end of a run is shown in the message bar of QGIS and the logs of DicoGIS go to the **DiqoGIS** tab of the messages panel. Publishing to GeoNetwork goes through the network classes of QGIS: proxy and authentication configurations of QGIS apply.

| Environment variable | Values | Effect |
| :------------------- | :----- | :----- |
| `DICOGIS_EMBEDDED_LIBS` | `append` (default), `prepend`, `off` | Where the embedded packages go on `sys.path`: after QGIS's packages, before them, or not at all (DicoGIS installed in the Python of QGIS) |
| `DICOGIS_DEBUG` | `true`, `false` | Debug mode, of DicoGIS and of the plugin: debug logs in the messages panel (same variable as the standalone application) |

The settings of DicoGIS itself (`DICOGIS_*` variables, `options.ini`) apply as for the standalone application, see [its documentation](https://guts.github.io/DicoGIS/).

## Development

See the [contribution guidelines](CONTRIBUTING.md) and the [development documentation](docs/development/). In short:

```sh
python -m pip install -U -r requirements/development.txt
pre-commit install
# DicoGIS and its dependencies, as the packaging embeds them
python -m pip install --no-deps --only-binary=:all: --target diqogis/embedded_external_libs -r requirements/embedded.txt
```

The plugin was generated with the [QGIS Plugin Templater](https://oslandia.gitlab.io/qgis/template-qgis-plugin/) by Oslandia.

## License

Distributed under the terms of the [`GPLv2+` license](LICENSE). DicoGIS, embedded, is under the Apache-2.0 license, openpyxl and pgserviceparser under the MIT license.
