"""Recover integer animal tables, validate independent margins and replay bounds offline."""
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import math
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = json.loads((ROOT / 'published.json').read_text())


@lru_cache(None)
def binomial_loglik(pointed, n):
    """Twice the maximized binomial log likelihood, without the constant."""
    return 2 * sum(k * math.log(k / n) for k in (pointed, n - pointed) if k)


def two_by_two(n1, n2, p1, p2):
    return binomial_loglik(p1, n1) + binomial_loglik(p2, n2) - binomial_loglik(p1 + p2, n1 + n2)


def treatment_g(n):
    a, b, c, d = n
    return two_by_two(a + b, c + d, a, c)


def compatible_margins(n1, n2, total, target, tolerance):
    values = range(max(0, total - n2), min(n1, total) + 1)
    return [k for k in values if abs(two_by_two(n1, n2, k, total-k) - target) <= tolerance]


def reconstruct(row, n, margin_tol=.005001, model_tol=.050001):
    cases = []
    for total in range(1, sum(n)):
        habitat = compatible_margins(n[0]+n[1], n[2]+n[3], total, row['g_ac'], margin_tol)
        if not habitat:
            continue
        diet = compatible_margins(n[0]+n[2], n[1]+n[3], total, row['g_bc'], margin_tol)
        for h, d in product(habitat, diet):
            # Outcome polarity is fixed by the original graph. Most kelp/kelp animals are pointed.
            for kk in range(n[0]//2 + 1, n[0]+1):
                x = [kk, h-kk, d-kk, total-h-d+kk]
                if any(not 0 <= p <= animals for p, animals in zip(x, n)):
                    continue
                g = sum(binomial_loglik(p, animals) for p, animals in zip(x, n)) - binomial_loglik(total, sum(n))
                if abs(g - row['g_ab_c']) <= model_tol:
                    cases.append(x)
    return cases


def one_cell_repairs(row, allocated):
    matches = []
    for i, old in enumerate(row['n']):
        for replacement in range(1, allocated+1):
            if replacement == old:
                continue
            n = row['n'].copy()
            n[i] = replacement
            if abs(treatment_g(n) - row['g_ab']) > .005001:
                continue
            for x in reconstruct(row, n):
                matches.append((n, x))
    return matches


def pairwise_model(n, x):
    """Fit no three-way interaction while fixing all three observed two-way margins."""
    h, d, total = x[0]+x[1], x[0]+x[2], sum(x)
    lo = max(0, h-n[1], d-n[2], h+d-total)
    hi = min(n[0], h, d, n[3]+h+d-total)
    for _ in range(55):
        k = (lo+hi)/2
        fit = [k, h-k, d-k, total-h-d+k]
        # Equality of the cross products gives the solution. A collapsed interval fixes the fit.
        if lo == hi:
            break
        lhs = fit[0]*fit[3]*(n[1]-fit[1])*(n[2]-fit[2])
        rhs = fit[1]*fit[2]*(n[0]-fit[0])*(n[3]-fit[3])
        if lhs > rhs:
            hi = k
        else:
            lo = k
    return 2*sum(obs*math.log(obs/pred) for p, e, a in zip(x, fit, n)
                 for obs, pred in ((p,e), (a-p,a-e)) if obs)


def check_eight_models(row, n, x):
    total = sum(x)
    g2 = sum(binomial_loglik(p, a) for p, a in zip(x, n)) - binomial_loglik(total, sum(n))
    g1 = g2 + treatment_g(n)
    ac = two_by_two(n[0]+n[1], n[2]+n[3], x[0]+x[1], x[2]+x[3])
    bc = two_by_two(n[0]+n[2], n[1]+n[3], x[0]+x[2], x[1]+x[3])
    models = [g1, g2, g1-ac, g1-bc, g2-ac, g2-bc, g1-ac-bc, pairwise_model(n, x)]
    assert all(abs(calculated-printed) < .050001 for calculated, printed in zip(models, row['eight_models']))
    return [round(value, 5) for value in models]


def exposure_contrast(v, a, allocated):
    # Index 2 is the same prescribed food in an eelgrass habitat for the two species.
    def endpoint_gap(i):
        return v['pointed'][i]/v['n'][i] - a['pointed'][i]/a['n'][i]
    in_kelp, in_eelgrass = endpoint_gap(0), endpoint_gap(2)
    margin = v['pointed'][2] - a['pointed'][2]
    v_missing, a_missing = allocated-v['n'][2], allocated-a['n'][2]
    ties_or_reversals = [(vp, ap) for vp in range(v_missing+1) for ap in range(a_missing+1)
                         if ap-vp >= margin]
    return {'kelp_habitat_difference_pp': 100*in_kelp, 'eelgrass_habitat_difference_pp': 100*in_eelgrass,
            'between_habitat_change_in_species_gap_pp': 100*(in_eelgrass-in_kelp),
            'minimum_initial_shape_difference_pp_for_shared_transitions_to_match_observed_eelgrass_proportions':100*abs(in_eelgrass),
            'unscored_vincta':v_missing, 'unscored_variegata':a_missing,
            'min_difference_in_missing_pointed_counts_variegata_minus_vincta_for_tie':margin,
            'min_unscored_pointed_variegata_for_tie_or_reverse':min(ap for vp,ap in ties_or_reversals),
            'max_unscored_pointed_vincta_for_tie_or_reverse':max(vp for vp,ap in ties_or_reversals),
            'number_of_possible_missing_count_pairs_for_tie_or_reverse':len(ties_or_reversals)}


def retained_rows(perturbation):
    # Move rounded paper values outwards for a conservative second run.
    v, a = (SOURCE['marking_1996'][s] for s in ('vincta', 'variegata'))
    kmin, kmax = SOURCE['setup_2001']['oldest_rows_excluded']
    return {
        'day14_upper_signed_remaining_vincta_fastest': (v['r_max']+perturbation)*(v['T_min']+perturbation-14)-kmin,
        'day14_lower_signed_remaining_variegata_all': a['L_min']*(1-14/(a['T_min']-perturbation))-kmax,
        'day35_upper_signed_remaining_vincta_all': (v['r_max']+perturbation)*(v['T_max']+perturbation-35)-kmin,
        'day35_lower_signed_remaining_variegata_slowest': (a['r_min']-perturbation)*(a['T_max']-perturbation-35)-kmax,
        'day10_lower_signed_remaining_both_species': min(z['L_min']*(1-10/(z['T_min']-perturbation))-kmax for z in (v,a))}


def calculate():
    for source in json.loads((ROOT/'sources.json').read_text()):
        assert sha256((ROOT/source['path']).read_bytes()).hexdigest() == source['file_sha256']
    setup = SOURCE['setup_2001']
    allocated = setup['cages_per_species_treatment'] * setup['snails_per_cage']
    panels = {}
    for row in SOURCE['data_2001']:
        n = row['n']
        cases = reconstruct(row, n)
        corrected = not cases
        if corrected:
            solutions = one_cell_repairs(row, allocated)
            assert len(solutions) == 1
            n, x = solutions[0]
        else:
            assert len(cases) == 1
            x = cases[0]
        assert reconstruct(row, n, margin_tol=.05, model_tol=.2) == [x]
        panels[f"{row['species']}_{row['days']}"] = {
            'printed_n':row['n'], 'n':n, 'pointed':x, 'blunt':[a-p for a,p in zip(n,x)],
            'candidate_one_cell_repair':corrected, 'g_ab_from_printed_n':treatment_g(row['n']),
            'g_ab_from_analysis_n':treatment_g(n), 'independent_eight_model_check':check_eight_models(row,n,x)}
    assert sum(sum(p['pointed'][1:]) for k,p in panels.items() if k.startswith('variegata')) == 12
    start_bounds = {str(t):exposure_contrast(panels[f'vincta_{t}'],panels[f'variegata_{t}'],allocated) for t in (14,35)}
    timed = retained_rows(.005)
    assert timed['day14_upper_signed_remaining_vincta_fastest'] < -1 and timed['day14_lower_signed_remaining_variegata_all'] > 1
    assert timed['day35_upper_signed_remaining_vincta_all'] < -1 and timed['day35_lower_signed_remaining_variegata_slowest'] > 1
    return {'2001_panels':panels, 'kelp_food_species_comparison':start_bounds,
            'signed_scoreable_pretrial_rows':retained_rows(0), 'rounded_extrema_conservative_bounds':timed,
            '1998_independent_endpoint_controls':SOURCE['data_1998']}


if __name__ == '__main__':
    report = json.dumps(calculate(), indent=2)+'\n'
    if sys.argv[1:] == ['--check']:
        assert report == (ROOT/'results.json').read_text()
        print('Verified archived source hashes, four species/time panels, 32 G statistics, and endpoint and tooth-retention bounds.')
    else:
        print(report, end='')
