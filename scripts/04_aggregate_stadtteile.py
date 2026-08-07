"""
Step 4: aggregate Bau_Risikoluecke to hectares per Stadtteil.

A Bau_Risikoluecke polygon can straddle two Stadtteil boundaries. Assigning
the whole feature to whichever district it touches would double-count or
misattribute that area. This script uses an intersection-based join:
splitting each polygon at the Stadtteil boundary first guarantees the
per-district hectares sum exactly to the citywide total.

Input:  Bau_Risikoluecke (step 3), Stadtteile (step 1)
Output: output/tabelle_risikoluecke.csv (all 86 Stadtteile, including the
        ones with zero risk area, kept in for transparency)
"""
import csv
import os
import processing
from _qgis_env import REPO_ROOT

from importlib import import_module

step1 = import_module("01_clip_to_koeln")
step3 = import_module("03_intersect_and_difference")

OUTPUT = os.path.join(REPO_ROOT, "output")


def main():
    clip_result = step1.main()
    stadtteile = clip_result["Stadtteile"]
    diff_result = step3.main()
    bau_risikoluecke = diff_result["Bau_Risikoluecke"]

    joined = processing.run(
        "native:intersection",
        {"INPUT": bau_risikoluecke, "OVERLAY": stadtteile, "INPUT_FIELDS": [],
         "OVERLAY_FIELDS": [], "OUTPUT": "memory:Bau_Risikoluecke_je_Stadtteil"},
    )["OUTPUT"]

    agg = {}
    for f in stadtteile.getFeatures():
        name = str(f["name"])
        agg[name] = {"stbezirk": str(f["stbezirk"]), "ha": 0.0, "feature_count": 0}

    for f in joined.getFeatures():
        name = str(f["name"])
        agg[name]["ha"] += f.geometry().area() / 10000.0
        agg[name]["feature_count"] += 1

    rows = sorted(
        [(name, d["stbezirk"], round(d["ha"], 2), d["feature_count"]) for name, d in agg.items()],
        key=lambda r: r[2], reverse=True,
    )

    os.makedirs(OUTPUT, exist_ok=True)
    out_path = os.path.join(OUTPUT, "tabelle_risikoluecke.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["Stadtteil", "Stadtbezirk", "Risikoluecke_ha", "Anzahl_Teilflaechen"])
        writer.writerows(rows)

    total_ha = round(sum(r[2] for r in rows), 1)
    print(f"Wrote {len(rows)} Stadtteile to {out_path}")
    print(f"Total: {total_ha} ha (must match Bau_Risikoluecke total from step 3)")
    print("\nTop 5:")
    for r in rows[:5]:
        print(" ", r)

    return rows


if __name__ == "__main__":
    main()
