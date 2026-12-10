# Feather stars on revisited Mediterranean trawl grounds

At one southern Tyrrhenian ground, survey crews recorded *Leptometra phalangium* in 9 of 12 sampled years spanning 2011–2024. At two Spanish mainland grounds about 12 km apart, the species appeared in 10 of 11 sampled years at each from 2012 to 2022. The same species had been reported much earlier in these regions. These records quantify repeat catches at particular grounds. A trawl follows a track, and successive catches can represent recruitment or recolonization as well as continued local occupancy. [Year-by-year records for all eight endpoint-positive grounds](intermediate.json) · [Source release](https://doi.org/10.2905/ef36af5d-eb4e-4a9f-9513-82a877fe71fe)

## Was the feather star caught deeper in the east?

The public JRC tables yielded 9,822 unique valid MEDITS hauls at mean depths of 80–500 m from 2008 to 2024. Exactly 507 hauls recorded the focal species by name with positive weight or count. The year span available varies by country. We froze the time split, depth bands and eligibility before examining the basin-wide catches. Each area needed at least ten surveyed tows in each of four depth bands plus five positive tows across at least two years in each period. Five Spanish and Italian survey areas qualified. No eastern area qualified. The basin-wide gradient therefore remains unresolved. [Frozen design](design.json) · [All areas and recording-effort sensitivities](depth.json)

| Survey area | Positive / surveyed, 2008–15 | Positive / surveyed, 2016–24 | Median capture depth, early → late | Standardized deep / shelf detection rate, early → late |
|---|---:|---:|---:|---:|
| Balearics, Spain 5 | 28/230 | 18/234 | 160 → 159.5 m | 0.60 → 0.39 |
| Northern mainland Spain 6 | 56/415 | 95/457 | 112.5 → 116 m | 0.10 → 0.20 |
| Southern Tyrrhenian, Italy 10 | 23/290 | 20/278 | 153 → 172 m | 0.15 → 0.10 |
| Sardinia, Italy 11 | 31/409 | 27/418 | 151 → 120.5 m | 0.24 → 0.12 |
| Southern Adriatic, Italy 18 | 17/242 | 73/239 | 119 → 120.5 m | 0.00 → 0.37 |

Each period's depth ratio gives equal weight to two bands on either side of 200 m (80–<120, 120–<200, 200–<350, 350–500 m). All ten ratios favor shelf catches. Equal weighting of geographic cells and restriction to catches with other echinoderms retain that direction. Tow duration changes with survey depth, preventing an adequate common-depth comparison at a single duration. Prior Tyrrhenian studies already describe this shelf affinity. The Greek atlas also records shallow northern and deep southern Aegean occurrences. [Colloca et al.](https://iris.uniroma1.it/handle/11573/362324) · [Eastern Mediterranean deep-sea atlas](https://imbriw.hcmr.gr/wp-content/uploads/2023/06/DEEP-SEA-EASTERN-MEDITERRANEAN.pdf) · [Strait of Sicily MEDITS depth and time series](https://iris.cnr.it/handle/20.500.14243/533613)

## Could an early catch predict a later one?

After the depth comparison, we froze an exploratory prediction before constructing revisit pairs. In each eligible area we selected one early and one late haul per revisited 0.1° grid cell and 50 m depth band. To reduce changes in identification practice we required the species to have been recorded somewhere else in the area in each endpoint year. The earliest eligible early tow and latest eligible late tow were selected without using their capture status. The 246 pairs covered 78 half-degree blocks. The median interval was 10 years and median separation of trawl starts was 0.84 km. [Frozen matching rules](persistence-design.json) · [All 246 dated pairs](revisits.json)

| First haul | Later named catch | Later haul without named catch |
|---|---:|---:|
| Named feather-star catch | 8 | 26 |
| Feather star unlisted | 15 | 197 |

The crude later detection rates were 23.5% and 7.1%. Within the same survey area, 50 m depth band and pair of survey years, random matching with fixed margins predicts **6.60** double-positive grounds. We observed **8**, an exact upper-tail probability of **0.240**. Only seven strata (66 pairs) could change the overlap under this stringent comparison. Conditioning on half-degree block and depth gave 7.00 expected and p = 0.306. Restricting to hauls with other echinoderms recorded at both endpoints gave 7.15 expected and 8 observed. Restricting the distance to 3 km or the duration difference to five minutes produced the same qualitative result. Eight actual repeated catches are established. The sample provides insufficient evidence of extra station-level predictability beyond these controls.

## Did intervening years also record the species?

We froze a separate descriptive check and examined every double-positive pair. All eight had an additional capture in at least one intervening year. Seven of eight had one within 3 km of the first trawl start. The denominator below counts years with a cataloged haul in the same cell and depth band. The design selected these eight grounds by their two positive endpoints. Intermediate hauls were withheld from the pair calculation, but the ground selection and regional availability filters preclude an unconditional persistence estimate. [Frozen intervening-year criteria](intermediate-design.json) · [Every intervening year and its catch count](intermediate.json)

| Area | First start, °N / °E | Endpoint years | Positive / sampled intervening years | Positive / sampled years, including endpoints |
|---|---|---|---:|---:|
| Balearics | 39.948 / 4.408 | 2012–22 | 6/9 | 8/11 |
| Balearics | 40.023 / 3.558 | 2012–22 | 3/4 | 5/6 |
| Balearics | 40.120 / 3.718 | 2012–21 | 5/8 | 7/10 |
| Balearics | 40.193 / 4.109 | 2013–19 | 1/2 | 3/4 |
| Mainland Spain | 39.894 / 0.888 | 2012–22 | 8/9 | 10/11 |
| Mainland Spain | 40.000 / 0.870 | 2012–22 | 8/9 | 10/11 |
| Southern Tyrrhenian | 38.073 / 13.735 | 2014–24 | 2/4 | 4/6 |
| Southern Tyrrhenian | 40.288 / 14.592 | 2011–24 | 7/10 | 9/12 |

Both mainland Spanish series lack a named catch in 2014. The Italian 13-year pair began 1.77 km apart at mean tow depths of 174 and 171.5 m. It had positive catches in 2011–17, 2019 and 2024; catches in three other sampled years did not list the species. This measures repeated trawl encounters. Demonstrating continuous occupation or the extent of a living bed would require more spatially resolved observations.

## What was already known?

Spain's early marine strategy used MEDITS surveys to document a persistent high-biomass grid cell off the Ebro delta in five survey years and also described the Balearic grounds. Italian fisheries assessments identify the Cilento shelf as a feather-star area. Fiorentino et al. (2024) used a MEDITS series for southern Sicily, an adjacent survey area, to examine distribution and temporal trends. These publications preclude claiming discovery of persistent Mediterranean feather-star grounds, the broad Italian habitat or the general depth preference. We found no paper in the targeted search reporting these exact eight revisit series or this depth/year-conditioned contrast. Search coverage does not establish publication priority. [Spanish assessment, biodiversity annex](https://miteco-prod.adobecqms.net/content/dam/miteco/es/costas/temas/proteccion-medio-marino/IV_D1_Levantino-Balear_r_tcm30-130917.pdf) · [Italian fisheries assessment, GSA 10](https://www.masaf.gov.it/flex/cm/pages/ServeAttachment.php/L/IT/D/1%252F9%252F0%252FD.876dc57a828dec5831e2/P/BLOB%3AID%3D6412/E/pdf?mode=download) · [Sicily study](https://iris.cnr.it/handle/20.500.14243/533613)

## Replay

From this directory, run the following three commands. Each reads the frozen local extract.

```sh
python3 analyze.py | diff - depth.json
python3 persistence.py | diff - revisits.json
python3 intermediate.py | diff - intermediate.json
```

To reconstruct the extract from the original public release use `python3 analyze.py --rebuild-from /path/to/2025_MEDBSsurvey.zip`. The code verifies the release hash and joins catch rows to hauls by country, survey area, date, vessel and haul number. The gear and species-recording rules come from the JRC specification included in the release (pp. 21–22). The numerical catch extract covers Croatia, Cyprus, France, Greece, Italy, Malta, Slovenia and Spain, EU DCF, MEDITS. The release contains incomplete years in some areas. The derived data in this directory retain the [CC BY-NC-SA 4.0 license](https://creativecommons.org/licenses/by-nc-sa/4.0/). [JRC source and hashes](sources.json) · [Original release](https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/FAD/MEDBSsurvey/2025_MEDBSsurvey.zip)
