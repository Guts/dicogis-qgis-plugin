# CHANGELOG

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this project adheres to [Semantic Versioning](https://semver.org/).

<!--

## Unreleased - YYYY-DD-mm

-->

## 1.0.0-beta5 - 2026-12-16

* build(embedded): runtime code only, without et-xmlfile by @Guts in <https://github.com/Guts/dicogis-qgis-plugin/pull/15>
* fix: leftovers of the rename to diqogis, icon URL, install docs by @Guts in <https://github.com/Guts/dicogis-qgis-plugin/pull/16>
* fix(ci): release zip without the embedded packages by @Guts in <https://github.com/Guts/dicogis-qgis-plugin/pull/14>

## 1.0.0-beta4 - 2026-12-16

* fix(security): pass the security scans of plugins.qgis.org by @Guts in <https://github.com/Guts/dicogis-qgis-plugin/pull/13>

## 1.0.0-beta3 - 2026-12-14

* rename src folder in `diqogis` to match official repository folder name

## 1.0.0-beta2 - 2026-12-14

* First release: a toolbar and a menu open the DicoGIS window inside QGIS 4.4 or later
* DicoGIS (4.3.0 at the time of the release: recurring attributes reference, fingerprint tracking, richer Excel workbook), openpyxl, et-xmlfile and pgserviceparser embedded
* End of a run in the message bar, DicoGIS's logs in the messages panel
* French translation
* Generated with the [QGIS Plugins templater](https://oslandia.gitlab.io/qgis/template-qgis-plugin/)
