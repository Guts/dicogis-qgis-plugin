#!/usr/bin/env bash
# Replays on a packaged plugin the blocking security scans of plugins.qgis.org,
# which refuses a version as soon as bandit or detect-secrets reports anything.
# See https://github.com/qgis/QGIS-Plugins-Website/blob/master/qgis-app/plugins/security_scanner.py
#
# Usage: scripts/plugins_qgis_org_scan.sh diqogis.*.zip
#
# Like the site, bandit reads the .bandit file shipped in the zip (excluded paths)
# and detect-secrets the .secrets.baseline. Here, the scan also fails on any finding
# missing from the baseline, which the site doesn't check.

set -euo pipefail

# tests disabled by default on plugins.qgis.org (severity "info")
BANDIT_SKIPPED_TESTS="${BANDIT_SKIPPED_TESTS:-B109,B404,B410,B411}"

zip_path="$(realpath "$1")"
extracted_dir="$(mktemp -d)"
trap 'rm -rf "$extracted_dir" "$extracted_dir.secrets.json"' EXIT
unzip -q "$zip_path" -d "$extracted_dir"
cd "$extracted_dir"

# a zip without its embedded packages would pass the scans and break in QGIS
if ! compgen -G "*/embedded_external_libs/dicogis/__init__.py" > /dev/null; then
    echo "DicoGIS isn't embedded in the zip."
    exit 1
fi

echo "::group::bandit"
bandit -r . --quiet --skip "$BANDIT_SKIPPED_TESTS"
echo "::endgroup::"

echo "::group::detect-secrets"
baseline="$(find . -name .secrets.baseline -print -quit)"
if [[ -z "$baseline" ]]; then
    echo "No .secrets.baseline in the zip."
    exit 1
fi
detect-secrets scan --all-files --exclude-files 'metadata\.txt' \
    --exclude-files '\.secrets\.baseline' --disable-plugin IPPublicDetector . \
    > "$extracted_dir.secrets.json"
python3 - "$baseline" "$extracted_dir.secrets.json" <<'EOF'
import json
import sys


def secrets(report: str) -> set[tuple[str, str]]:
    with open(report, encoding="utf-8") as file:
        results = json.load(file)["results"]
    return {(s["filename"], s["hashed_secret"]) for f in results.values() for s in f}


new_secrets = secrets(sys.argv[2]) - secrets(sys.argv[1])
for filename, _ in sorted(new_secrets):
    print(f"Potential secret missing from the baseline: {filename}")
sys.exit(bool(new_secrets))
EOF
echo "No secret outside the baseline."
echo "::endgroup::"
