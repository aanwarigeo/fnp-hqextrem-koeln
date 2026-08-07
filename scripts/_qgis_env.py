"""
Shared standalone-PyQGIS bootstrap, imported by every script in this folder.

Adjust QGIS_PREFIX below to your own QGIS installation if it differs.
Typical values:
  macOS:   /Applications/QGIS-LTR.app/Contents/MacOS
  Linux:   /usr
  Windows: C:/Program Files/QGIS 3.xx/apps/qgis

Each script in this folder is self-contained and can be read on its own.
This module only exists to avoid repeating the ~10 lines of QGIS
initialization boilerplate at the top of every file.
"""
import os
import sys

QGIS_PREFIX = os.environ.get("QGIS_PREFIX_PATH", "/Applications/QGIS-LTR.app/Contents/MacOS")

from qgis.core import QgsApplication  # noqa: E402

QgsApplication.setPrefixPath(QGIS_PREFIX, True)
qgs = QgsApplication([], False)
qgs.initQgis()

from qgis.analysis import QgsNativeAlgorithms  # noqa: E402

import processing  # noqa: E402
from processing.core.Processing import Processing  # noqa: E402

Processing.initialize()
if not QgsApplication.processingRegistry().libraryProvider("native"):
    QgsApplication.processingRegistry().addProvider(QgsNativeAlgorithms())

# Repo root = parent of this scripts/ folder, regardless of cwd
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
