# Six basket star and coral pairs in the northern Gulf

The [2022 NOAA MDBC collection](https://n2t.net/ark:/21547/FYq2) records *Astrocyclus caecilia* on **five named coral species in six collections on five dives**. Four pairs survive both identification and voucher exclusions. The evidence supports multiple host associations. It does not establish host preference, permanent attachment, or a novel species. The collectors already recorded the links. This analysis connects their field numbers to museum specimens and tests the pattern against other sampled corals.

## The six collections

Each star names its host in GEOME. Each host names that star among its associates. The records also share the event and original parent specimen code. The date, position, depth, name, field number and USNM identifier match the museum record. Dates follow GEOME UTC, even when a photo filename has the preceding date. In each row the linked numbers are the star and host USNM records, in that order. The four-digit field numbers have prefix `PC22_`.

| July 2022 UTC | Dive, event | Depth (m) | Star → host | Host | Smithsonian records via GBIF | Specimen and event photographs |
|---|---|---:|---|---|---|---|
| 2 | 07, 081 | 77.35 | 0094 → 0093 | *Muricea pendula* | [1676139](https://www.gbif.org/occurrence/4870424879) · [1676138](https://www.gbif.org/occurrence/4870426878) | [Ruler](sources/ruler0094.jpg) · [ROV](sources/PC2202L1_20220702_S02_081_photo_1.jpg) |
| 4 | 11, 132 | 70.2 | 0130 → 0129 | *Swiftia exserta* | [1676175](https://www.gbif.org/occurrence/4870426212) · [1676174](https://www.gbif.org/occurrence/4870426112) | [Both tags](sources/img130.jpg) · [ROV](sources/PC2202L1_20220703_S07_132_photo_1.jpg) |
| 8 | 24, 317 | 70.2 | 0244 → 0242 | *Thesea nivea* | [1676289](https://www.gbif.org/occurrence/4870429415) · [1676287](https://www.gbif.org/occurrence/4870426195) | [Group](sources/group0244.jpg) · [Ruler](sources/ruler0244.jpg) · [ROV](sources/PC2202L1_20220708_S02_317_photo_1.jpg) |
| 10 | 28, 412 | 106.2 | 0305 → 0304 | *Thesea guadalupensis* | [1676350](https://www.gbif.org/occurrence/4870423256) · [1676349](https://www.gbif.org/occurrence/4870430199) | [Group](sources/group0305.jpg) · [Ruler](sources/ruler0305.jpg) · [ROV](sources/PC2202L1_20220709_S08_412_photo_1.jpg) |
| 10 | 28, 414 | 104.6 | 0309 → 0307 | *Thesea rubra* | [1676354](https://www.gbif.org/occurrence/4870425565) · [1676352](https://www.gbif.org/occurrence/4870426261) | [Group](sources/group0309.jpg) · [Ruler](sources/ruler0309.jpg) · [ROV](sources/PC2202L1_20220709_S08_414_photo_2.jpg) |
| 12 | 33, 462 | 102.4 | 0353 → 0352 | *Muricea pendula* | [1676398](https://www.gbif.org/occurrence/4870424560) · [1676397](https://www.gbif.org/occurrence/4870424824) | [Both tags](sources/img353.jpg) · [ROV](sources/PC2202L1_20220712_S02_462_photo_1.jpg) |

**How strong is the evidence?** The clearest physical attachment is 0130. The photograph shows the star around the orange branches and the host record says separating the animals would damage them. For 0353 the field note specifically records a basket star on 0352 and corrects a transcribed SH number. A second coral from event 462, *Nicella robusta* 0354, lacks this link. At event 317 the same *Thesea nivea* also carried [*Asteroporpa annulata* 0243](https://www.gbif.org/occurrence/4870425839) and a serpulid. The [separate 0243 image](sources/PC22_0243_photo_1.jpg) helps distinguish the two stars. The other named associate on 0307 was a *Pteria* bivalve. Shared containers or ROV frames alone cannot assign a host or establish behavior.

GEOME reports photo and COI review by Tim O’Hara for 0094, 0130, 0244 and 0353. The two dive 28 cases were 17 minutes apart. The museum entry for 0305 says it lacks a voucher despite a catalog number and reported COI review. The 0309 identification note advises comparison with *Astrophyton*. Both host names on dive 28 rest on reported mutS phylogeny. The public PC2202L1 export has no sequence FASTA for independent verification. Collection identifications are provisional. Four hosts have field size notes of 10 cm or less, while the two *Muricea* have notes of 20 and 20–30 cm. These free-text notes do not specify whole colony versus retained piece.

## Does the host pattern exceed sampling expectations?

[Design and timing](host-design.json) · [Detailed results by dive](results.json). The earlier survey singled out *Thesea* and *Scleracis* among ten comparisons. We knew the six host names when fixing this follow-up test, before counting available sampled corals. The analysis is exploratory. The 11 focal GBIF rows are six museum records plus five material-sample mirrors. The museum and GEOME document the same animals.

The 392 octocoral rows reduce to 391 distinct sample codes after merging SH12611 and PC22_0144. A sample may be a fragment. We counted each linked coral once. Three of 105 *Thesea* or *Scleracis* samples and three of 286 other samples had a focal link. All three target links were *Thesea*. To compare within dives, we fixed each dive’s count of linked hosts, sampled without replacement from its catalogued octocorals and convolved the exact hypergeometric distributions. The tail is the probability of at least as many target links under random allocation.

| Eligible samples | Target samples / total | Target links / all links | Expected target links | One-sided tail |
|---|---:|---:|---:|---:|
| Distinct codes | 105 / 391 | 3 / 6 | 1.34 | 0.111 |
| Primary B codes without a host tag | 105 / 382 | 3 / 6 | 1.36 | 0.116 |
| Positive individual count | 39 / 132 | 3 / 6 | 1.39 | 0.121 |
| At least one recorded associate | 20 / 45 | 3 / 6 | 2.00 | 0.292 |
| Drop either 0305 or 0309 | 105 / 391 | 2 / 5 | 1.22 | 0.357 |
| Drop both | 105 / 391 | 1 / 4 | 1.10 | 0.747 |

Both target samples from dive 28 had star links. Excluding those two cases leaves little evidence of enrichment. The cruise contained 21 ophiuroid records, including 17 reciprocal links to octocorals and one to a sponge. Seven of nine *Asteroporpa* records were on *Muricea* against 5.93 expected within dives (tail 0.315). This count includes 0106, whose scientific name supplies the genus missing from the genus field.

**Selection matters.** The [NOAA coral survey](https://www.ncei.noaa.gov/erddap/tabledap/deep_sea_corals.html) for the same cruise has 20,648 octocoral rows, including 6,256 without a genus. On dive 33, *Muricea* accounted for 10 of 13 collected lots but just 17 of 2,132 survey rows. The survey lacks octocoral rows for dive 28 and the associated-taxa column is empty throughout. Routes, visibility, repeat sightings, classification and collection choices may all differ. Survey rows cannot serve as star absences.

Five other [public project 554 expeditions](https://api.geome-db.org/v1/projects/554/expeditions) supplied 813 samples. The only additional focal record, [SH11764](https://www.gbif.org/occurrence/5936492003) on PE1925, has a tentative identification. Its note points to SH11746, missing from the expedition table and GBIF field-number search. The only catalogued PE1925 octocoral is from a different dive. No usable out-of-cruise test emerged.

## The conflicting 2018 labels

The [2018 expedition export](https://api.geome-db.org/v1/data/export/44/Rhodolith_2018) and verbatim Smithsonian records reveal a possible accession mix-up.

* [USNM 1503130, SJP 135](https://www.gbif.org/occurrence/3745039363) holds two stars collected 8 May at station 38, 70 m. GEOME used *Astrophyton muricatum*. The museum now uses *Astrocyclus caecilia*. Its note points to [*Ellisella* sp. USNM 1503009, SJP 015](https://www.gbif.org/occurrence/3745098338), collected 6 May at station 24, 100 m, **122.29 km away**. The coral’s GEOME note names SJP 135 but gives [USNM 1503030](https://www.gbif.org/occurrence/3745048301), an amphipod from station 43.
* [USNM 1503010, SJP 052](https://www.gbif.org/occurrence/3745101334), an alcyonacean at station 38, had two basket stars removed for separate cataloguing. The only indexed ophiuroid lot at station 38 is SJP 135 in both searches. Neither source indexes one at station 24. The matching count and event make 052 a candidate. Neither record explicitly connects 052 with 135. Original labels or sorting logs are needed to resolve the conflict. Neither coral counts as confirmed.
* As a positive control, [SJP 236](https://www.gbif.org/occurrence/3745086317) and [SJP 230](https://www.gbif.org/occurrence/3745035339) reciprocally identify an *Asteroschema* and *Nicella* at station 21, 150 m, on 6 May.

## Earlier reports and replay

[Gondim et al. 2015](https://doi.org/10.15560/11.1.1541) reported Brazilian *A. caecilia* UFPB.ECH.2161 at 130 m with *Scleracis guadalupensis*. The [2020 collection catalogue](https://dergipark.org.tr/tr/download/article-file/1294220) lists that star at 120–130 m and *Scleracis* UFPB.CNID.1120 at 80 m with *Ophiacantha* sp. Those entries do not establish a matching coral voucher. The GBIF name searches returned 174 *A. caecilia* records including historical names and 37 *Ophiocreas lumbricus* records including the holotype and two paratypes. None populated the associated-taxa field. These bounded searches cannot rule out additional associations in images, archival notes or unpublished material.

Run `python3 verify.py --check` offline with Python 3.9 or later. Without the flag the script regenerates [results.json](results.json). [sources.json](sources.json) lists the URLs, lengths and SHA-256 hashes of the 10 December 2026 snapshot. GEOME export endpoints return a temporary ZIP link. The saved files contain the ZIP itself. The NOAA CSV was compressed locally. The script checks hashes, photo URLs, record joins, station conflicts and exact tests. Photograph and PDF interpretations are manual. The two joint photographs of 0130 and 0353 are by Nina Ramos, Smithsonian Institution, NMNH Invertebrate Zoology, CC0. Other photographs come from NOAA MDBC PC2202L1 via GEOME project 554, where individual photographer fields are blank.
