"""
Step 2: filter FNP to the eight Bauflächen/Baugebiete NUTZUNG categories.

Both § 5 BauGB Bauflächen (coarse categories) and BauNVO Baugebiete (finer
categories) are included. Köln's FNP uses the finer BauNVO systematic in
many places, which § 5 Abs. 2 Nr. 1 BauGB explicitly permits. Excluding the
BauNVO-labelled polygons would arbitrarily drop real building land just
because Köln chose to label it more precisely.

Input:  data/raw/2018_08_Flaechennutzungsplan/FNP.shp
Output: data/processed/FNP_Bauflaechen.gpkg
"""
import os
import processing
from _qgis_env import REPO_ROOT
from qgis.core import QgsVectorLayer, QgsCoordinateReferenceSystem, QgsVectorFileWriter

RAW = os.path.join(REPO_ROOT, "data", "raw")
PROCESSED = os.path.join(REPO_ROOT, "data", "processed")

# Memoised for the same reason as step 1: step 3 imports this module, and a
# second caller should reuse the filtered layer rather than re-running it.
_RESULT = None

BAUFLAECHEN_TYPES = [
    "Wohnbaufläche",
    "Gewerbegebiet",
    "Gemischte Baufläche",
    "Sonderbaufläche mit Zweckbestimmung",
    "Industriegebiet",
    "Mischgebiet",
    "Besonderes Wohngebiet",
    "Kerngebiet",
]


def main():
    global _RESULT
    if _RESULT is not None:
        return _RESULT

    fnp_path = os.path.join(RAW, "2018_08_Flaechennutzungsplan", "FNP.shp")
    fnp = QgsVectorLayer(fnp_path, "FNP", "ogr")
    fnp.setProviderEncoding("UTF-8")
    fnp.dataProvider().setEncoding("UTF-8")
    if not fnp.isValid():
        raise RuntimeError(f"FNP failed to load from {fnp_path}")

    # FNP's .prj is Esri-style WKT with no EPSG authority tag, so QGIS
    # cannot auto-resolve it to an authid even though the projection
    # parameters (UTM zone 32, GRS80, zero datum shift) are identical to
    # EPSG:25832. Relabelling here does not reproject the data. It only
    # asserts the CRS that was already verified to match.
    if not fnp.crs().authid():
        fnp.setCrs(QgsCoordinateReferenceSystem("EPSG:25832"))

    quoted = ", ".join(f"'{v}'" for v in BAUFLAECHEN_TYPES)
    expr = f'"NUTZUNG" IN ({quoted})'

    result = processing.run(
        "native:extractbyexpression",
        {"INPUT": fnp, "EXPRESSION": expr, "OUTPUT": "memory:FNP_Bauflaechen"},
    )["OUTPUT"]
    result.setName("FNP_Bauflaechen")

    os.makedirs(PROCESSED, exist_ok=True)
    out_path = os.path.join(PROCESSED, "FNP_Bauflaechen.gpkg")
    QgsVectorFileWriter.writeAsVectorFormat(result, out_path, "UTF-8", result.crs(), "GPKG")

    area_ha = sum(f.geometry().area() for f in result.getFeatures()) / 10000.0
    print(f"FNP_Bauflaechen: {result.featureCount()} features, {area_ha:.1f} ha -> {out_path}")

    _RESULT = result
    return _RESULT


if __name__ == "__main__":
    main()
