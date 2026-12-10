"""Replay the host audit, the within-ribbon comparison and the citation intersection."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from statistics import mean


BASE = Path(__file__).resolve().parent


def read_json(name):
    return json.loads((BASE / name).read_text())


def derive():
    audit = read_json("observations.json")
    focus = audit["focal"]
    australian = audit["great_barrier_reef"]
    bins = [item["count"] for item in australian["size_bins"]]
    assert bins == [8, 9, 9]
    intermediate = australian["intermediate_with_both_forms"]
    assert 0 < intermediate <= bins[1]

    teeth = read_json("figure.json")["teeth"]
    rows = {}
    for row in (1, 7, 28):
        pair = [tooth for tooth in teeth if tooth["row"] == row]
        assert [tooth["side_in_drawing"] for tooth in pair] == ["left", "right"]
        rows[row] = {
            "teeth_with_denticles": sum(tooth["denticles"] for tooth in pair),
            "projected_chords_px": [math.dist(tooth["apical_tip_xy"], tooth["base_xy"]) for tooth in pair]
        }
    assert [rows[row]["teeth_with_denticles"] for row in rows] == [2, 2, 0]
    old, new = (mean(rows[row]["projected_chords_px"]) for row in (1, 28))
    # Each of two endpoints can move by sqrt(3^2 + 3^2) pixels.
    error = 2 * math.hypot(3, 3)

    cites_88 = {w["id"] for w in read_json("sources/citing-88.json")}
    cites_05 = {w["id"] for w in read_json("sources/citing-05.json")}
    direct_link = [entry["site"] for entry in focus if entry["attached_live_snail"]]
    assert direct_link == ["West Malta, August 2008"]
    return {
        "focal_attached_living_snail_locations_in_checked_sources": direct_link,
        "australian_snails_total": sum(bins), "intermediate_size_snails": bins[1],
        "intermediate_same_ribbon_observations": intermediate,
        "transition_fraction_in_middle_size_bin": intermediate / bins[1],
        "figure_only_individuals": 1, "figure_rows": rows,
        "mean_projected_chord_ratio_28_over_1": new / old,
        "endpoint_sensitivity_ratio_bounds": [(new-error)/(old+error), (new+error)/(old-error)],
        "openalex_citing_list_sizes": [len(cites_88), len(cites_05)],
        "openalex_shared_citing_works": sorted(cites_88 & cites_05)
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--original-scan", type=Path,
                   help="Optionally verify the downloaded Page & Willan PDF by SHA-256")
    args = p.parse_args()
    for entry in read_json("sources.json"):
        if entry.get("file") and entry.get("original_pdf_pages_one_based"):
            assert hashlib.sha256((BASE / entry["file"]).read_bytes()).hexdigest() == entry["sha256"]
    if args.original_scan:
        expected = read_json("sources.json")[0]["sha256"]
        assert hashlib.sha256(args.original_scan.read_bytes()).hexdigest() == expected
    print(json.dumps(derive(), indent=2))
