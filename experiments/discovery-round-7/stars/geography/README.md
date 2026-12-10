# How a basket star acquired two eastern localities

Three of the 141 georeferenced *Astrohamma tuberculatum* records in the [worldwide GBIF search](https://api.gbif.org/v1/occurrence/search?scientificName=Astrohamma%20tuberculatum&limit=300) fall between 0° and 90° E. **Every one conflicts with the named collecting locality.** Two trace to the same voucher, the other to a 1958 station with a matching western record. Setting just those three rows aside leaves no support in this extract for that longitude interval. Seventeen of 158 rows lack coordinates. The result concerns catalogue coverage. The species could still occur there.

## Low Island, the record caught in the accession cycle

[AB605063](https://www.ncbi.nlm.nih.gov/nuccore/AB605063) appears alongside a Florida animal in the [2011 table](../README.md), but its specimen field says AU:120 2C01. The latter matches [AB605112](https://www.ncbi.nlm.nih.gov/nuccore/AB605112) and [AB605159](https://www.ncbi.nlm.nih.gov/nuccore/AB605159). All three deposits give 63° S, 62° **E** off Low Island. [GBIF's sequence record](https://www.gbif.org/occurrence/3346162095) and [barcode record](https://www.gbif.org/occurrence/4918502867) reproduce that same point. The [official Antarctic gazetteer](https://data.aad.gov.au/aadc/gaz/display_name.cfm?gaz_id=128194) places Low Island at 62°09′ **W**.

The [Auburn collection](https://www.gbif.org/occurrence/2447262187) has an animal of the same species from Low Island at 192 m, the exact depth in the article. Field number Op120.1F, station 67, was collected on 9 December 2004. The 36 Auburn rows for that date and eight more rows in the local search give 192 m. This supports the collecting location. The field suffix differs from 2C01, and we lack a sample ledger tying them together.

The online table reads 63°03.99′ S, 62°24.47′ E. Changing E to W reduces the distance to Auburn's record from **5,254 km to 11.1 km**. Its longitude then matches to rounding, while the latitude still differs by six minutes. The seven records in a small box around the reflected position supply no matching star. Do not transfer the museum date or coordinates to the sequence without a cross-reference.

## A second lead at station 460

A [Russian occurrence](https://www.gbif.org/occurrence/144777421) gives 56°23′ E and places *Ob* station 460 in Drake Passage on 10 June 1958. A [preserved lot of four](https://www.gbif.org/occurrence/1065326005) gives 56°23′ W with the same vessel, station, day and species. **All 11 species** in the museum station list recur among the 14 observation rows at the eastern point. The records may describe the same material. The observation count differs from the lot count. [NIWA's expedition compilation](https://www.gbif.org/occurrence/1449928838) places ten records at the western coordinate, between the adjacent stations on the same day. The museum reports 370 m and NIWA gives a midpoint of 385 m. We retain both.

The exact-date latitude search returned 49 records. Swapping month and day returned zero. Searching the two small geographic windows for all of 1958 yielded 26 western and 15 eastern records. Five records worldwide had field number 460 that year, including unrelated expeditions. [Search URLs, retrieval times and hashes](sources/manifest.json) · [Original decision rule](design.json)

## Does the problem recur on the rest of the voyage?

The [follow-up prediction](extension.json) used station 460 as the example. The two 1958 Russian exports contain 124 and 147 rows, of which 107 and 102 name *Ob* on expedition 3. Requiring a plain positive station number, voyage and date gives 14 shared events with 78 and 72 rows. Every event includes at least one shared species. The five January–April events agree on hemisphere. Two lack a strict NIWA date and station match, and at 377 the latitude differs by 0.033°. Station 330 appears on 15 January in both Russian sources and 19 January in NIWA.

The original NIWA query covered 639 rows south of 50° S. We extended it to all 265 June rows to cover the northern return leg, deduplicating by occurrence key. All 33 numbered June events in that compilation lie west. Here is every June event shared by the two Russian series. Counts are database rows within one event.

| June 1958 station | Russian observations | Russian museum | NIWA | Species shared by both Russian lists |
|---|---:|---:|---:|---:|
| 451 | 7 E | 7 E | 22 W | 7 |
| 460, initial case | 14 E | 11 W | 10 W | 11 |
| 471 | 4 W | 3 W | 13 W | 3 |
| 477 | 2 E | 1 W | 1 W | 1 |
| 479 | 8 E | 6 E | 6 W | 5 |
| 480 | 14 E | 13 W | 19 W | 12 |
| 481 | 1 E | 1 E | 8 W | 1 |
| 482 | 2 E | 2 E | 9 W | 2 |
| 483 | 1 E | 1 E | 9 W | 1 |

**Two of the eight additional June stations reproduce the disagreement between the Russian lists.** At another five, both agree on east and conflict with the western voyage track. At 471 all agree on west. In total, 49 observation rows and 17 museum rows warrant review across eight events. Absolute longitudes and latitudes agree with NIWA within 0.00006° at all nine June events. The 49 observation rows include 25 named species and four rows without a species key. [All affected IDs and comparisons](results.json)

A fourth collection supplies a check independent of choosing either Russian export. On **16 June**, the same ship is placed in the [South Atlantic at station 479](https://www.gbif.org/occurrence/4399690529) and [Indian Ocean at 480](https://www.gbif.org/occurrence/4521041438). The reported positions are 8,202 km apart on one calendar day. Using west for both reduces that to 411 km. This internal contradiction, the western station sequence and the named islands support the western route. A ship's log could still change the precise position of individual stations.

## A holotype affected by the same discrepancy

London's [*Hymeniacidon insutus* holotype](https://www.gbif.org/occurrence/1056978192), 1964.7.29.66, has field number 460, year 1958 and a verbatim east longitude. The [World Porifera Database type record](https://www.gbif.org/occurrence/4055770799) names station 460 off Elephant Island at 370 m. Its approximate 61° S, 52° W differs from both precise points. Of six species records, [two](https://www.gbif.org/occurrence/239006939) [others](https://www.gbif.org/occurrence/2549125798) plot at the western station to rounding. The London record gives no exact field date. Flag the hemisphere for review and seek the original label, without treating any of those six entries as another independent catch.

Run `python3 experiments/discovery-round-7/stars/geography/verify.py --check` from the repository root. The [verifier](verify.py) reads frozen GBIF, Crossref and GenBank responses. The geographic observations are independent of the mechanism that generated the published accession cycle.
