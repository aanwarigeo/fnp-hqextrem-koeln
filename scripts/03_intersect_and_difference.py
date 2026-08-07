"""
Step 3: intersect Bauflächen with HQ100/HQextrem, then take the difference.

    Bau_in_HQ100     = FNP_Bauflaechen ∩ HQ100_K
    Bau_in_HQextrem  = FNP_Bauflaechen ∩ HQextrem_K
    Bau_Risikoluecke = Bau_in_HQextrem − Bau_in_HQ100

Bau_Risikoluecke is the core finding: FNP-designated building land in the
extreme-flood zone. The § 78 Abs. 1 WHG ban on designating new Baugebiete
im Aussenbereich applies only to festgesetzte Ueberschwemmungsgebiete, i.e.
HQ100, so it does not reach here. § 78b WHG does: in these Risikogebiete,
protection of life and health and avoidance of significant property damage
carry particular weight in the Abwaegung under § 1 Abs. 7 BauGB. This layer
is the spatial input to that Abwaegung, not a finding of fault in the plan.

Input:  FNP_Bauflaechen (step 2), HQ100_K / HQextrem_K (step 1)
Output: output/Bau_in_HQ100.gpkg, output/Bau_in_HQextrem.gpkg,
        output/Bau_Risikoluecke.gpkg

Self-check: 0 < Bau_Risikoluecke < Bau_in_HQextrem. Zero means the
difference ran backwards; equal to Bau_in_HQextrem means HQ100 failed to
load. This script raises on either rather than returning a wrong number.
"""
import os
import processing
from _qgis_env import REPO_ROOT
from qgis.core import QgsVectorFileWriter, QgsField
from qgis.PyQt.QtCore import QVariant

from importlib import import_module

step1 = import_module("01_clip_to_koeln")
step2 = import_module("02_filter_bauflaechen")

OUTPUT = os.path.join(REPO_ROOT, "output")

# Memoised: step 4 imports this module and step 1, and this module imports
# step 1 as well. Without the guard the clip ran twice per pipeline run.
_RESULT = None


def add_ha_field(layer):
    if layer.fields().indexOf("flaeche_ha") == -1:
        layer.dataProvider().addAttributes([QgsField("flaeche_ha", QVariant.Double)])
        layer.updateFields()
    idx = layer.fields().indexOf("flaeche_ha")
    layer.startEditing()
    for f in layer.getFeatures():
        layer.changeAttributeValue(f.id(), idx, round(f.geometry().area() / 10000.0, 4))
    layer.commitChanges()


def area_ha(layer):
    return sum(f.geometry().area() for f in layer.getFeatures()) / 10000.0


def main():
    global _RESULT
    if _RESULT is not None:
        return _RESULT

    clip_result = step1.main()
    fnp_bau_raw = step2.main()

    hq100_k = clip_result["HQ100_K"]
    hqextrem_k = clip_result["HQextrem_K"]

    # FNP_Bauflaechen carries at least one invalid geometry from the source
    # FNP shapefile, so fix it before intersecting, same reasoning as step 1.
    fnp_bau = processing.run(
        "native:fixgeometries", {"INPUT": fnp_bau_raw, "OUTPUT": "memory:FNP_Bauflaechen_fixed"}
    )["OUTPUT"]

    bau_hq100 = processing.run(
        "native:intersection",
        {"INPUT": fnp_bau, "OVERLAY": hq100_k, "INPUT_FIELDS": [], "OVERLAY_FIELDS": [],
         "OUTPUT": "memory:Bau_in_HQ100"},
    )["OUTPUT"]
    bau_hq100.setName("Bau_in_HQ100")

    bau_hqextrem = processing.run(
        "native:intersection",
        {"INPUT": fnp_bau, "OVERLAY": hqextrem_k, "INPUT_FIELDS": [], "OVERLAY_FIELDS": [],
         "OUTPUT": "memory:Bau_in_HQextrem"},
    )["OUTPUT"]
    bau_hqextrem.setName("Bau_in_HQextrem")

    bau_risikoluecke = processing.run(
        "native:difference",
        {"INPUT": bau_hqextrem, "OVERLAY": bau_hq100, "OUTPUT": "memory:Bau_Risikoluecke"},
    )["OUTPUT"]
    bau_risikoluecke.setName("Bau_Risikoluecke")

    os.makedirs(OUTPUT, exist_ok=True)
    results = {}
    for layer in (bau_hq100, bau_hqextrem, bau_risikoluecke):
        add_ha_field(layer)
        out_path = os.path.join(OUTPUT, f"{layer.name()}.gpkg")
        QgsVectorFileWriter.writeAsVectorFormat(layer, out_path, "UTF-8", layer.crs(), "GPKG")
        ha = area_ha(layer)
        print(f"{layer.name()}: {layer.featureCount()} features, {ha:.1f} ha -> {out_path}")
        results[layer.name()] = (layer, ha)

    risiko_ha = results["Bau_Risikoluecke"][1]
    hqextrem_ha = results["Bau_in_HQextrem"][1]
    print(f"\nCheck: 0 < Bau_Risikoluecke ({risiko_ha:.1f} ha) < Bau_in_HQextrem "
          f"({hqextrem_ha:.1f} ha): {0 < risiko_ha < hqextrem_ha}")
    if not (0 < risiko_ha < hqextrem_ha):
        raise RuntimeError(
            "Bau_Risikoluecke failed its sanity check: the result must be greater "
            "than zero and smaller than Bau_in_HQextrem.")

    _RESULT = {k: v[0] for k, v in results.items()}
    return _RESULT


if __name__ == "__main__":
    main()
