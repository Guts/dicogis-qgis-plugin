# Contributing Guidelines

First off, thanks for considering to contribute to this project!

These are mostly guidelines, not rules. Use your best judgment, and feel free to propose changes to this document in a pull request.

## Git hooks

We use git hooks through [pre-commit](https://pre-commit.com/) to enforce and automatically check some "rules". Please install them (`pre-commit install`) before to push any commit.

See the relevant configuration file: `.pre-commit-config.yaml`.

## Code Style

Make sure your code *roughly* follows [PEP-8](https://www.python.org/dev/peps/pep-0008/) and keeps things consistent with the rest of the code:

- docstrings: [sphinx-style](https://sphinx-rtd-tutorial.readthedocs.io/en/latest/docstrings.html#the-sphinx-docstring-format) is used to write technical documentation.
- formatting and sorted imports: [ruff format](https://docs.astral.sh/ruff/formatter/), line length 88.
- static analysis: [ruff](https://docs.astral.sh/ruff/) with the rules of `pyproject.toml`. `ruff check --fix` fails on what it can't fix: fix the code, or add a `# noqa: <rule>` with the reason when a rule is bypassed on purpose.
- QGIS-specific checks: [flake8-qgis](https://github.com/GispoCoding/flake8-qgis) (`QGS1` to `QGS4` rules: no `qgis._core`, no `iface` outside the plugin class, no deprecated Qt/QGIS API).
- security: [bandit](https://bandit.readthedocs.io/), the tool plugins.qgis.org runs on every uploaded version.
- Qt 6: the [PyQGIS 4 checker](https://github.com/qgis/pyqgis4-checker) runs in CI (`.github/workflows/linter.yml`).

Run everything the CI runs with `pre-commit run --all-files`.

## Embedded packages

The plugin embeds DicoGIS and the dependencies QGIS doesn't ship (`requirements/embedded.txt`), installed at packaging time in `diqogis/embedded_external_libs/` (ignored by git) and put on `sys.path` when DicoGIS is first opened. To get them in a development copy of the plugin:

```sh
python -m pip install --no-deps --only-binary=:all: --target diqogis/embedded_external_libs -r requirements/embedded.txt
```

At packaging time, `scripts/prune_embedded_libs.py` keeps only their runtime code: it removes the metadata folders (`*.dist-info`), tests, examples, docs and caches, and keeps their licences in `diqogis/embedded_external_libs/LICENSES/`.

`QGIS_DICOGIS_EMBEDDED_LIBS` sets where they go on `sys.path`: `append` (default, the packages already installed in QGIS's Python win), `prepend` (the embedded ones win) or `off` (DicoGIS installed in QGIS's Python, for instance with `pip install -e` of a DicoGIS clone).

## Security scans of plugins.qgis.org

plugins.qgis.org blocks a version as soon as [its scanner](https://github.com/qgis/QGIS-Plugins-Website/blob/master/qgis-app/plugins/security_scanner.py) reports anything from bandit or detect-secrets, embedded packages included. It reads the configuration files found in the zip: here `.bandit`, kept at the root of the repository, which excludes the third-party packages embedded as they are published (openpyxl, et_xmlfile), whose false positives aren't ours to annotate. DicoGIS stays scanned: it justifies its own with `# nosec` comments. The bandit git hook reads it too (`--ini=.bandit`).

No `.secrets.baseline` is needed since the metadata of the embedded packages is pruned (pgserviceparser's README, in its `METADATA`, held an example password). If one becomes necessary, generate it from the folder where the zip was extracted, review it, set `is_secret` to `false` on each entry, and ship it like `.bandit`.

CI copies `.bandit` into the plugin folder and adds it to the zip with `--asset-path`, on `package` and `release` alike: a release without it would be scanned without it. Then it replays both scans on the zip with `scripts/plugins_qgis_org_scan.sh`, before any release. Locally, with the embedded packages installed and pruned as above:

```sh
python -m pip install -r requirements/packaging.txt
cp .bandit diqogis/
qgis-plugin-ci package 0.0.0 --allow-uncommitted-changes --asset-path diqogis/.bandit
scripts/plugins_qgis_org_scan.sh diqogis.0.0.0.zip
```
