#!/usr/bin/env bash
# Puts the web version into build-web/site, ready to be served or deployed. The
# page loads Python (Pyodide) from its CDN, and runs the same files as the desktop
#
#   ./web/build.sh
#   python3 -m http.server --directory build-web/site
set -euo pipefail
cd "$(dirname "$0")/.."

mkdir -p build-web/site
python3 - <<'END'
# always the same bytes for the same files, and without __pycache__
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

with ZipFile("build-web/site/app.zip", "w") as app:
    for path in sorted(Path("src/searchViz").rglob("*.py")):
        app.writestr(ZipInfo(str(path.relative_to("src"))), path.read_bytes(), ZIP_DEFLATED)
END
cp web/index.html build-web/site/
if [ -f web/preview.png ]; then cp web/preview.png build-web/site/; fi

ls -l build-web/site
