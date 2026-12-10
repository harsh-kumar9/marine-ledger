# What four Colombian snail lots revealed

A global synthesis of the wentletrap *Opaliopsis atlantis* identified a gap in knowledge of its western Atlantic habitat. Four Colombian museum lots led us to the original expedition stations and to a calendar problem affecting an entire marine archive. [Distribution synthesis](https://doi.org/10.11606/1807-0205/2020.60.59) · [Original Colombian archive](https://ipt.obis.org/nonode/resource?r=invemar_obis)

## July 2 is the exact midpoint of the year

Of 34,733 occurrence rows in the legacy INVEMAR/IABIN export, 33,436 contain timestamps. **Every timestamp is the exact midpoint between the first of January that year and the first of January the next year.** This produces July 2 at noon in ordinary years (30,086 rows) and at midnight in leap years (3,350). The separate month and day columns are empty throughout. The separate year agrees in 33,128 of those rows and is blank in 308. Another 1,297 rows have no timestamp. The point in the processing chain where the conversion happened is unknown. Any analysis of timing within the year needs a different source. [Source metadata](https://ipt.obis.org/nonode/resource?r=invemar_obis) · [Census and observations](calendar-evidence.json)

In a separate Makuriwa museum release, 1,406 uniquely matched mollusc lots shared a binomial and year and had a day-resolved collection date. **Zero** retained July 2. The newer dates span 12 months and 228 distinct dates. Restricting the comparison to locations within 1 km leaves 1,226 lots and zero agreeing dates. Both releases describe museum collections. Sampling effort varies and some day-level dates may themselves be approximate. The cruise publications below independently establish dates for the focal stations. [Comparison design](calendar-design.json) · [Makuriwa release](https://ipt.biodiversidad.co/sibm/resource?r=coleccion-mol-mhnmc)

![All 1,406 matched museum lots fall in July in the legacy archive. Their dates in the separate museum release span twelve months.](calendar.png)

## A western Atlantic setting for a rarely collected snail

The museum identified ten individuals across four lots as *O. atlantis*. Colombia is absent from the distribution synthesis. We matched the coordinates to stations, then checked the separate coral inventory. Reyes and colleagues reported the cup coral *Caryophyllia berteriana* at all four. The identifier's thesis studied gastropod shell remains from this cruise. Condition at collection is unspecified for these four lots. [Museum data](https://obis.org/dataset/f7777a70-e23c-436a-a0cb-9200bf87e194) · [Survey station appendix](https://www.invemar.org.co/redcostera1/invemar/docs/8868Version_Final_Libro_Invemar-ANH.pdf) · [Coral vouchers and cruise dates](https://repository.si.edu/server/api/core/bitstreams/edbc4c14-6bba-4283-b665-b6eb50a18795/content) · [Gastropod thesis](https://repositorio.unimagdalena.edu.co/handle/123456789/12175)

| Snail lot | Count | Station and date in 2005 | Station depth | Distance to published point | Example coral lot |
|---|---:|---|---:|---:|---|
| MOL-6043 | 1 | D3, May 1 | 210–217 m | 1.3 m | CNI2506 |
| MOL-6044 | 4 | D31, April 30 | 225 m | 1.2 m | CNI2694 |
| MOL-6045 | 1 | C2, May 1 | 123–151 m | 1.3 m | CNI2433 |
| MOL-6046 | 4 | C3, May 1 | 117–154 m | 3.5 m | CNI2457 |

At C2 and C3, the museum also publishes the coral lots at the same coordinates as the snail. D3 has a competing station, C1, about 52 m away. The finer coordinates resolve the two. A 2023 survey already listed *Opaliopsis* at genus level in the local coral-patch fauna. The checklist gives no specimen numbers. D3, C2 and C3 were inside that survey area. D31 lies farther north. The new contribution is a species-level link between named museum lots and the coral inventory. The records leave the snail's host, feeding behaviour and living status open. [2023 survey](https://museucienciesjournals.cat/amz/issue/21-2023-amz/fauna-diversity-in-madracis-spp-coral-patches-in-the-colombian-caribbean.pdf) · [Checklist](https://doi.org/10.15470/vqshir)

We screened 49 MARCORAL stations against 1,117 eligible 2005 mollusc rows in the three named sectors. A unique station lay within 40 m for 1,085 rows spanning 40 stations. Cup-coral vouchers occur at **4 of 4 snail-positive stations and 5 of the other 36**. Within Van Veen grab stations the figures are 2 of 2 and 5 of 35. Both rock-dredge stations contained both taxa, and the sole trawl station had neither recorded. We selected this coral after seeing the positives. The four snail-positive stations had a median of 52 mollusc rows, versus 18.5 at the others. An independent survey with comparable sampling effort could test a habitat association. A snail observed attached to an identified coral or anemone would answer a different question about host use. [All station comparisons](stations.json) · [Selection and limitations](coral-design.json)

## Independent distribution checks

- **Brazil.** Table 1 prints 06°51′54.2″W for MNRJ 13615. The original species account and Rio museum put it at 46°51′54.2″W. They record two empty shells in MNRJ 13615 and three in MNRJ 13616 at the same place and month, at 150 m. The synthesis counts one per row and prints 13613 for the second. The longitude moves the plotted point **3,959 km**. NOAA ETOPO1 gives seabed depths of 4,246 m and 147 m at the printed and corrected points respectively. The paper's locality text already says Brazil. [Original account](https://doi.org/10.1017/S0025315411000026) · [First museum lot](https://www.gbif.org/occurrence/1435845984) · [Second museum lot](https://www.gbif.org/occurrence/1435845990)
- **Malta and Cádiz.** The synthesis table calls the Maltese specimen dead. Mifsud saw it retreat into its shell after recovery from about 550 m, attached to *Actinauge richardi*. The synthesis correctly describes it as living in its discussion. Another team documented a living *O. atlantis* on the Gazul mud volcano. These biological observations were published by their collectors. [Maltese observation](https://www.societaitalianadimalacologia.it/Bollettino/Bollettino%202009/Boll.%20Mal.%202009%201-3.pdf) · [Gazul survey](https://doi.org/10.3989/scimar.05027.17A)
- **Western anemones.** Two French beam-trawl records explicitly identify *A. richardi*. Neither names a determiner or a specimen accession. A contemporary study of Demeraby animals from the same area and expedition reported the genus *Actinauge* at about 4,900 m. The equivalent OBIS rectangle returned zero species-level records. Assuming the anemone is absent west of the Atlantic would overlook these two reports. Confirming the species identification and demonstrating cross-Atlantic host use each require additional evidence. [1977 Vema record](https://www.gbif.org/occurrence/6554648141) · [1980 Demeraby record](https://www.gbif.org/occurrence/6554601779) · [Contemporary study](https://archimer.ifremer.fr/doc/00246/35774/34287.pdf)
- **Range coverage.** The synthesis includes Madeira and omits Cape Verde. The frozen museum search returned eight distinct Naturalis lots from Cape Verde, each represented in two GBIF datasets. The whole search returned 49 GBIF rows and 14 OBIS rows. Geographical omissions are relative to the synthesis. Priority for a national range record requires a separate literature and specimen review. [One Cape Verde lot](https://www.gbif.org/occurrence/212169263) · [All 26 synthesis rows](table-census.json) · [Search manifest](sources.json)

## Reproduction

Run the offline verifier from the repository root. The second command repeats both the calendar and spatial audits from the two publisher downloads, using pinned file hashes. The restricted legacy archive remains available from the original publisher.

```sh
python3 experiments/discovery-round-3/atlantis/verify.py
python3 experiments/discovery-round-3/atlantis/verify.py --archives /path/to/invemar_obis.zip /path/to/coleccion-mol-mhnmc.zip
```

[Legacy download](https://ipt.obis.org/nonode/archive.do?r=invemar_obis) · [Museum download](https://ipt.biodiversidad.co/sibm/archive.do?r=coleccion-mol-mhnmc) · [Distribution-audit design](design.json) · [Host-range hypothesis](host-design.json)
