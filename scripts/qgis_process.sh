#!/usr/bin/env bash
# Run QGIS processing tools without opening QGIS (macOS), e.g.
#   scripts/qgis_process.sh list
#   scripts/qgis_process.sh help native:buffer
set -euo pipefail
APP=/Applications/QGIS.app
RES=$APP/Contents/Resources/qgis
export QGIS_PREFIX_PATH=$APP QT_QPA_PLATFORM=offscreen
export PROJ_DATA=$RES/proj PROJ_LIB=$RES/proj GDAL_DATA=$RES/gdal
exec "$APP/Contents/MacOS/qgis_process" "$@"
