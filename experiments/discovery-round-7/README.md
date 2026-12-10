# Round seven · A shifted table and a basket-star size pattern

**The clearest new result is a recoverable mismatch in a scientific reference table.** The most interesting biological lead is a size difference among basket stars collected on different corals. We could repeat the measurements on the same photographs. Five other cruises supplied no additional eligible pair for a biological replication.

## Fifteen specimen links can be recovered

Two Florida basket-star records led us to test all 52 specimen-numbered rows of [Okanishi and colleagues' 2011 study](https://doi.org/10.1016/j.ympev.2011.07.003). In one column of the online author copy, 15 consecutive entries point to the wrong museum numbers. Fourteen need the next accession. The fifteenth needs the first. Both other gene records agree with the resulting specimen number in all 15 cases. Thirteen of the discrepancies were outside the initial pair.

For example, a reader looking up Florida lot UF 5131 using the table would retrieve [an Antarctic basket star](https://www.ncbi.nlm.nih.gov/nuccore/AB605063). The [next record](https://www.ncbi.nlm.nih.gov/nuccore/AB605064) carries UF 5131. We found no published correction for this cycle, including in a [Crossref update search](stars/geography/sources/manifest.json). The typeset image and original analysis files remain unchecked. The evidence establishes a problem with reusing the public table. It leaves the published evolutionary tree open. [Full comparison and independent reference specimens](stars/README.md) · [All 15 mappings](stars/results.json)

## The biological lead

Two *Astrocyclus caecilia* collected on *Muricea pendula* in the Gulf of Mexico measured about **21 and 32 mm** across the central disc. On *Swiftia* and *Thesea*, the three measurable individuals were about **2–7 mm**. The sixth star's arms hide its disc. Two readers agree on the separation, including after deliberately changing the measured spans. The *Muricea* samples were also described as larger, and the dives differed in what the collectors brought up. These photographs suggested the hypothesis. We cannot distinguish host identity from branch size or sampling.

[See the paired tags on *Swiftia*](stars/hosts/sources/img130.jpg) · [Five measurements, one exclusion and second reading](stars/size/README.md) · [Six host links and the matched-dive comparison](stars/hosts/README.md)

## Other tests that changed the evidence

| Question | What the pipeline recovered | What remains uncertain |
|---|---|---|
| [Do the eastern localities hold up?](stars/geography/README.md) | All three *Astrohamma tuberculatum* points between 0° and 90° E conflict with the places named in their records. A 1958 voyage check flags 49 observation rows and 17 museum rows across eight stations. | Two rows derive from one voucher. Removing the points says nothing about regional absence. |
| [How much did a sign error hide?](burdwood/README.md) | Five Ross Sea station conflicts affect 42 records of 33 species. Applying the ship's positions raises the number sampled on both sides of 180° from 3 to 20. Omitting the main disputed haul still gives 3 to 6. | The comparison is confined to the sampled stations in January 1936. At least one eastern position appeared in print before digitization. |
| [Which colonies contained animals?](burdwood/tissue-review.md) | Seven of 14 stations have direct tissue evidence for *Cephalodiscus hodgsoni*. The deepest explicitly inhabited material is 98 m shallower than the deepest empty material. | Three cases of colonies growing on each other were already described. Tissue can detach during collection. |
| [Can the feeding experiment still reveal each snail's starting condition?](snails/README.md) | At day 35, a calculation using earlier growth measurements predicts loss of readable baseline in all 125 calibration *L. vincta* and retention in at least one of 134 *L. variegata*. Reconstructing the statistics separately identifies a likely 77 versus 71 discrepancy in one figure. | Different cohorts supplied growth and feeding data. The original score sheets could explain the six-animal difference. |
| [Are the deep coral records credible?](coral/README.md) | A second report confirms the same 607–620 m and 780–795 m tows as two Paris lots of *Caryophyllia barbadensis*. Published summaries end at 249 m. | Tow depths alone cannot establish where live corals grew. The 1988 expedition list and specimen identifications need checking. |

## Independent tests to run next

1. **Table reuse.** Compare the original analysis matrix and a later publication's downloaded accessions with the fifteen museum numbers. Agreement in the matrix would confine the problem to how the records are presented.
2. **Host and size.** Score a separate set of photographed stars without seeing host names. Compare within dive, depth and branch diameter. Large stars on other genera or small stars on *Muricea* would break strict separation.
3. **Southern records.** Compare the *Ob* log and London sponge label with the western station track. Check the acquisition inventory for [three unusually southern anglerfish lots](burdwood/register-review.md) with two possible vessel names.
4. **Life at depth.** Seek specimen images and collection notes for the deep Paris corals. Reidentification, transport of dead material or a mixed catch would change the interpretation.

Run `make verify` at the repository root. Seven round-seven checks replay the frozen queries, manual readings and calculations alongside previous rounds. No catalogue changes were submitted. A search that failed to locate a previous report cannot establish global priority.
