"""
Step 1: dissolve Stadtteile into a Köln boundary, clip HQ100/HQextrem to it.

HQ100 and HQextrem are NRW-wide (294 MB / 337 MB covering the whole state).
Intersecting either directly against FNP would hang QGIS. They must be
clipped to Köln first. This is a prerequisite, not an optimization.

The raw HQ100 shapefile contains at least one invalid geometry (feature
2679), which makes native:clip abort under QGIS's default "abort on
invalid feature" setting. Geometries are fixed both before AND after the
clip: before, because the source has a known-invalid feature; after,
because a clip operation can occasionally introduce slivers of its own.

Input:  data/raw/Stadtteil/, data/raw/HQ100-.../, data/raw/HQextrem-.../
Output: data/processed/HQ100_K.gpkg, data/processed/HQextrem_K.gpkg

Self-check: HQextrem_K area must exceed HQ100_K area. An extreme flood
covers more ground. If it does not, the two source files are swapped, and
this script raises rather than letting a reversed result through.
"""
import os
import processing
from _qgis_env import REPO_ROOT
from qgis.core import QgsVectorLayer, QgsVectorFileWriter

RAW = os.path.join(REPO_ROOT, "data", "raw")
PROCESSED = os.path.join(REPO_ROOT, "data", "processed")

# Clipping the two NRW-wide flood layers is by far the most expensive step in
# the pipeline. Step 4 imports both this module and step 3, and step 3 imports
# this one too, so an un-memoised main() ran the whole clip twice for a single
# `python3 04_aggregate_stadtteile.py`. Same output, double the runtime.
_RESULT = None


def load(name, path):
    layer = QgsVectorLayer(path, name, "ogr")
    layer.setProviderEncoding("UTF-8")
    layer.dataProvider().setEncoding("UTF-8")
    if not layer.isValid():
        raise RuntimeError(f"Layer '{name}' failed to load from {path}")
    return layer


def main():
    global _RESULT
    if _RESULT is not None:
        return _RESULT

    stadtteile = load("Stadtteile", os.path.join(RAW, "Stadtteil", "Stadtteil.shp"))
    hq100 = load("HQ100", os.path.join(
        RAW, "HQ100-Ueberschwemmungsgrenzen_EPSG25832_Shape",
        "ueberflutungsgrenzen_mittlere_wahrscheinlichkeit.shp"))
    hqextrem = load("HQextrem", os.path.join(
        RAW, "HQextrem-Ueberschwemmungsgrenzen_EPSG25832_Shape",
        "ueberflutungsgrenzen_niedrige Wahrscheinlichkeit.shp"))

    os.makedirs(PROCESSED, exist_ok=True)

    koeln_grenze = processing.run(
        "native:dissolve", {"INPUT": stadtteile, "FIELD": [], "OUTPUT": "memory:Koeln_Grenze"}
    )["OUTPUT"]

    results = {}
    for name, raw_layer in [("HQ100", hq100), ("HQextrem", hqextrem)]:
        prefixed = processing.run(
            "native:fixgeometries", {"INPUT": raw_layer, "OUTPUT": "memory:prefixed"}
        )["OUTPUT"]
        clipped = processing.run(
            "native:clip", {"INPUT": prefixed, "OVERLAY": koeln_grenze, "OUTPUT": "memory:clipped"}
        )["OUTPUT"]
        fixed = processing.run(
            "native:fixgeometries", {"INPUT": clipped, "OUTPUT": f"memory:{name}_K"}
        )["OUTPUT"]
        fixed.setName(f"{name}_K")

        out_path = os.path.join(PROCESSED, f"{name}_K.gpkg")
        QgsVectorFileWriter.writeAsVectorFormat(fixed, out_path, "UTF-8", fixed.crs(), "GPKG")

        area_ha = sum(f.geometry().area() for f in fixed.getFeatures()) / 10000.0
        print(f"{name}_K: {fixed.featureCount()} features, {area_ha:.1f} ha -> {out_path}")
        results[name] = (fixed, area_ha)

    hq100_ha = results["HQ100"][1]
    hqextrem_ha = results["HQextrem"][1]
    print(f"\nCheck: HQextrem_K ({hqextrem_ha:.1f} ha) > HQ100_K ({hq100_ha:.1f} ha): "
          f"{hqextrem_ha > hq100_ha}")
    if hqextrem_ha <= hq100_ha:
        raise RuntimeError("HQ100_K and HQextrem_K may be swapped; HQextrem_K is not larger.")

    _RESULT = {"Koeln_Grenze": koeln_grenze, "Stadtteile": stadtteile,
               "HQ100_K": results["HQ100"][0], "HQextrem_K": results["HQextrem"][0]}
    return _RESULT


if __name__ == "__main__":
    main()
