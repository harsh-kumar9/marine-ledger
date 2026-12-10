# Which discoveries held up?

## A false collecting season, verified across two archives

A Colombian marine archive dates every one of 33,436 time-stamped records to July 2. Every timestamp equals the exact midpoint of its year, down to the change of hour in leap years. In a separate museum release, 1,406 matching lots had dates across all twelve months and none retained July 2. Expedition logs independently establish April and May collection dates for the four snail lots that first revealed the problem. The archive can support historical occurrence analysis, but a seasonal signal derived from these timestamps is artificial. [Source comparison, figure and reproducible test](atlantis/README.md)

## A biological lead on the Colombian continental margin

The museum identified ten *Opaliopsis atlantis* from four stations off San Bernardo. A separate coral inventory places the cup coral *Caryophyllia berteriana* at all four, compared with five of 36 other mollusc stations. The snail stations have more archived material, and the coral was chosen after inspecting the positives. A previous local study documented the snail genus in the coral-patch fauna. The new finding connects named lots to named stations and a cross-station comparison. Identification of living snails on individual hosts would establish whether the animals interact. [Museum lots, controls, specimen condition and prior work](atlantis/README.md#a-western-atlantic-setting-for-a-rarely-collected-snail)

## A dredging date with a taxonomic consequence

The 185-fathom Gulf of Macri haul was printed as December 23, 1843. The surveyor's account places Forbes on the survey in December 1841. A later memoir dates the last sounding to December 23. The printed year was used to exclude three *Neaera abbreviata* specimens from the material underlying the original description. **December 23, 1841 is the best-supported correction.** The surviving labels do not identify which haul supplied the material. In the same six deep dredges, original counts expose 124 entries with zero living animals, 26 with living specimens, and one doubtful zero. [Dredging slips, chronology, museum catalogue and specimen register](forbes/README.md)

## A biological hypothesis that can be checked on surviving material

Jensen described saddle oysters moulded to urchin spines at four Atlantic stations. Mortensen independently reported four *Stereocidaris ingolfiana* at each of two of those stations. Copenhagen has accessioned urchin material from both. The candidate urchin species follows from overlapping hauls. Finding an oyster still attached to an identifiable spine would test it. Historical lumping of two oysters also makes identification of the oyster necessary. The same investigation independently recovered incompatible published positions for one of the urchin's type stations, 28.3 and 51.1 km from the expedition hydrographic position. [Paired source accounts, collections and controls](hosts/README.md)

## The reference shell lies southeast of Kythira

A Vienna revision calls the locality of the complete *Lyonsia aegeensis* syntype southwest of Kythira in three places. The original station table, the photographed label and the coordinate place it southeast, about 74 km from the island reference point. The printed photograph scale gives about 12.9 mm for each valve, while Sturany reported 17 mm for the sole complete shell. Four scale controls agreed with their published dimensions within reading uncertainty. A physical measurement is needed to resolve that second discrepancy. The original drawing of the 11 mm Corfu *Raphitoma* could also be assigned to its locality, although two later photographic accession assignments remain unresolved. [Complete 16-treatment audit](types/audit.json) · [Measurements and geodesic](types/results.json) · [Vienna revision](https://pmc.ncbi.nlm.nih.gov/articles/PMC6225989/)

## Tests for the next independent samples

| Hypothesis | Result so far | Observation that would discriminate |
|---|---|---|
| The wentletrap occurs preferentially in western Atlantic coral-bearing bottoms | Four station matches, with unequal sampling effort | Search a separate survey with matched gear and effort, scoring living snails and shells separately. |
| *S. ingolfiana* supplied the substrate for Jensen's saddle oysters | The urchin and spine-attached oyster were recorded at two matching stations | Examine the associated spines and oysters alongside Copenhagen ECH-372 and ECH-373. |
| Gulf of Macri station XVI was the final December 1841 sounding | Voyage and calendar agree, and a competing ship itinerary was resolved | A depth-marked log or contemporaneous specimen label tying the 185-fathom haul to the day. |
| Later users treated year midpoints as day-precise observations | The legacy timestamps and four OBIS records carry manufactured month/day precision | Test named derivative datasets and their treatment of date precision before attributing downstream impacts. |

Each test uses a different collection or evidence type. Existing species, records and earlier observations retain their original attribution. Priority for the new cross-source findings has not been established by exhaustive literature review. Run all four offline checks with `make verify` in the repository root. [Audit designs](atlantis/design.json) · [Historical design](forbes/design.json) · [Substrate design](hosts/design.json) · [Type review design](types/design.json)
