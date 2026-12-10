# Do coral or sponge catches predict how much fish a longline catches?

Across 92 southern Brazilian longline hauls, fish catches averaged **196.4 kg per 1,000 hooks** on the 33 hauls with a recorded coral or sponge and **191.8 kg** on the other 59. Comparing only hauls from the same cruise and depth band gave an estimated difference of **+17.6 kg per 1,000 hooks**. The exact two-sided rank test gave **p = 0.431**. The two seasons gave opposite estimates. These records provide little evidence that hauling up coral or sponge consistently predicts greater total fish catch. [Original survey](https://demersais.furg.br/images/producao/2004_haimovici_et_al_prospeccao_demersais_espinhel_fundo_usp.pdf) · [Station data](station-transcription.json) · [Results](results.json)

The *Margus II* set 91,873 hooks and caught 17,733 kg of fish across the 92 eligible stations in 1996–97. The exposure is a record in the invertebrate bycatch list. A coral or sponge that escaped the fishing line leaves no entry. The ship also avoided especially rough ground to protect its gear. In 1997 the investigators added small auxiliary hook rigs and traps to the main line. Table 2.2 combines the main and auxiliary hooks. The separate trap-only bycatch in Table 2.1 was excluded. Seasonal results can therefore reflect differences in sampling as well as fish biology. [Fishing methods, printed pp. 16–17, and benthic methods, pp. 79–83](sources/revizee-extract.pdf)

| Comparison | Positive / other hauls | Hauls in strata with both groups | Adjusted difference | Two-sided exact rank p |
|---|---:|---:|---:|---:|
| Coral or sponge, both years | 33 / 59 | 51 | +17.6 kg per 1,000 hooks | 0.431 |
| 1996, conventional longline alone | 15 / 30 | 26 | −61.4 kg per 1,000 hooks | 0.716 |
| 1997, with additional sampling rigs | 18 / 29 | 25 | +100.2 kg per 1,000 hooks | 0.087 |
| Coral recorded | 28 / 64 | 55 | −16.9 kg per 1,000 hooks | 0.798 |
| Sponge recorded | 20 / 72 | 39 | −17.6 kg per 1,000 hooks | 0.198 |
| Coral or sponge, accounting for soak time | 33 / 59 | 51 | +3.3 kg per 1,000 hook-hours | 0.431 |
| Coral or sponge, hooks retrieved with fish | 33 / 59 | 51 | +16.1 occupied hooks per 1,000 hooks | 0.112 |

For a tighter comparison, we matched hauls in different seasons within the same survey sector, at most 20 km apart and within 25 m of depth. Thirty-eight pairs were mutual nearest matches. Thirteen pairs had coral or sponge recorded on only one visit. That visit yielded more fish in **six of 13**, with an exact two-sided sign-test p of 1.00. Six positives were in 1996 and seven in 1997. Restricting comparison hauls to the 13 with another invertebrate actually reported left only 14 informative hauls after cruise and depth matching. [Matched stations and sensitivities](results.json) · [Match and inclusion rules](strata.json)

## What the survey and other regions already showed

Ávila-da-Silva and Haimovici’s analysis of the 188 fish sets had identified latitude, depth and season as predictors of catch. Capítoli and Haimovici discussed whether hard-bottom communities might shelter or feed fish and proposed more detailed sampling. The comparison here joins their fish catches to their benthic list within the southern region for which the invertebrates were reported. A complete station-by-species matrix for fish richness was not available in the source tables. Its seasonal species lists and grouped diversity analyses cannot supply that outcome. [Survey chapters 2 and 4, printed pp. 82–84 and 94](sources/revizee-extract.pdf)

An independent Azores bottom-longline study tested the related question in the reverse direction. Pham and colleagues modelled bycatch per set with hook effort as an offset. Total fish catch per set was dropped from the model (chi-square p = 0.57). Vessel, site type, depth and location remained. Their study supports caution about predicting total fish catch from a benthic bycatch record. Habitat-specific effects for individual fish remain plausible. A Norwegian experiment allocated standardized longlines to mapped coral mounds, sponge beds and controls, and found species-specific differences across habitats. Neither study is a replication of the Brazilian numerical effect. [Azores Supplementary Table S2](sources/azores-supplement-table-S2.pdf) · [Azores primary paper](https://doi.org/10.1038/srep04837) · [Norwegian longline experiment](https://doi.org/10.1016/j.dsr2.2013.07.021)

## Verification

The primary selection included standard hauls 1–45 and 95–141 on the first three southern cruises each year. Table 1.1 groups three coastal transects into each geographical cruise sector. The date breaks in Table 1.3 separate the first three 1996 cruises at stations 16 and 33, and the 1997 cruises at 111 and 126. Six source depth bands cover 100–510 m. Sixteen cruise-by-depth strata contained both groups. The contrast weights each difference by the product of its two group sizes divided by its total size. The test ranks catch within these strata, handles ties and considers all 125,971,200 within-stratum reallocations. Four rows have a blank cell for baited hooks. An independent extraction by the printed column coordinates agreed for depth, soak time, hooks deployed, hooks bearing fish and fish mass across all 92 records. [Design before station analysis](design.json) · [Prespecified comparison details](strata.json) · [Table 2.2 transcription](benthos.json) · [Source provenance](sources/provenance.json)

Run `python3 verify.py --check` in this folder to reproduce the comparisons.
