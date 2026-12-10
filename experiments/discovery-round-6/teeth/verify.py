"""Recompute the site and starting-state comparison and enumerate cage allocations."""
from itertools import combinations
import json
from pathlib import Path
from math import comb

BASE = Path(__file__).resolve().parent


def read(name):
    return json.loads((BASE / name).read_text())


def cage_bound(cages, switched_vincta, stable_variegata):
    # With no cage IDs, the set of stable L. variegata can occupy any subset
    # of the ten cages. Relabel cages so initially blunt L. vincta occupy 0..k-1.
    # Other L. variegata can be switched or missing in the remaining slots.
    eligible = set(range(switched_vincta))
    possible = [len(eligible.intersection(subset))
                for subset in combinations(range(cages), stable_variegata)]
    return min(possible), max(possible), len(possible)


def run():
    data, teeth = read("lacuna.json"), read("wentletraps.json")
    totals = [[0] * 4 for _ in data["groups"]]
    cage_bounds, diatoms = {}, None
    for diet in data["treatments"]:
        if "inconsistent_series_index" in diet:
            diatoms = diet
            continue
        for dst, src in zip(totals, diet["series"]):
            for i, count in enumerate(src):
                dst[i] += count
        fb, pp, var = diet["series"]
        assert fb[0] == fb[3] == pp[0] == pp[3] == var[1] == var[3] == 0
        cage_bounds[diet["diet"]] = cage_bound(data["cages_per_diet"], fb[2], var[0])

    assert totals == [[0, 21, 17, 0], [0, 39, 1, 0], [27, 0, 10, 0]]
    min_discordance = sum(x[0] for x in cage_bounds.values())
    max_discordance = sum(x[1] for x in cage_bounds.values())
    assert (min_discordance, max_discordance) == (7, 17)
    independently_assigned = teeth["references"]
    aureum = [x["teeth_half_row"] for x in independently_assigned if x["species"] == "E. aureum"]
    large_au = teeth["australian"][-1]
    same_size = min(independently_assigned, key=lambda ref: abs(large_au["shell_mm"] - ref["shell_mm"]))
    # This is a comparison of the observed reference ranges, not a species classifier.
    assert (same_size["shell_mm"], same_size["teeth_half_row"]) == (16, 59)
    return {
        "consistent_arms":list(cage_bounds),
        "non_diatom_columns":data["columns"],
        "non_diatom_source_totals":dict(zip(data["groups"], totals)),
        "four_diet_total_vincta":sum(totals[0])+sum(totals[1]),
        "fraction_changing_by_site":[totals[i][2] / sum(totals[i]) for i in (0, 1)],
        "both_sites_initially_blunt_vincta_switched":[totals[0][2]+totals[1][2],sum(r[0]+r[2] for r in totals[:2])],
        "both_sites_initially_pointed_vincta_switched":[sum(r[3] for r in totals[:2]), sum(r[1]+r[3] for r in totals[:2])],
        "false_bay_starting_blunt_switch_counts":{name:[row[2],row[0]+row[2]]
                                                for name,row in (("vincta",totals[0]),("variegata",totals[2]))},
        "cage_checks_per_diet_min_max_and_allocations":cage_bounds,
        "discordant_initially_blunt_cage_pairs_vincta_switches_min_max":[min_discordance,max_discordance],
        "discordant_initially_blunt_cage_pairs_variegata_only_max":0,
        "possible_stable_variegata_cage_sets_per_treatment":[comb(data["cages_per_diet"],diet["series"][2][0]) for diet in data["treatments"] if diet is not diatoms],
        "diatom_false_bay_vincta_counts":{"implied_by_study_total":data["study_wide_final_counts"][0]-sum(totals[0]),"sum_of_plotted_bars":sum(diatoms["series"][0]),"stated_baseline_total":8,"count_repeatedly_changing_in_prose":2},
        "reported_multiple_switches_diatoms":{"vincta":2,"variegata":2},
        "australian_large_shell_mm":large_au["shell_mm"],
        "australian_large_teeth_per_half_row":large_au["teeth_half_row"],
        "aureum_observed_bounds_and_excess":[min(aureum),max(aureum),large_au["teeth_half_row"]-max(aureum)],
        "nearest_reference":same_size["species"], "nearest_reference_size_mm":same_size["shell_mm"],
        "nearest_reference_count_difference":large_au["teeth_half_row"]-same_size["teeth_half_row"]
    }


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
