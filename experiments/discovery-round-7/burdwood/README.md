# The same expedition on two sides of 180°

How many species did *Discovery II* collect on both sides of the 180° meridian in January 1936? The [NIWA literature dataset](https://doi.org/10.15468/qoqbu7) gives **three**. Using the expedition's printed station positions gives **20** for exactly the same records. Longitude signs at five stations account for the change. This is a test of what a particular expedition sampled. It says nothing about migration or the location of a biological boundary.

## A missing hundred degrees led to a second problem

[Queensland Museum GH4783](https://www.gbif.org/occurrence/1066751719), *Cephalodiscus densus*, gives 78°35.5′ W. The [station list for 23 January 1936](sources/vol24pdf.pdf#page=2) prints 75°56.2′ S, **178°35.5′ W** for station 1652 and repeats it on the following opening. Losing the leading digit moves the specimen **2,386 km**. The ship's dredge entry gives 567 m. The other soundings on the page describe different operations.

Of 65 rows in the same-day regional query, 61 explicitly name 1652. Twenty-eight London records agree with the western position. **Thirty-two NIWA rows give 178°35.5′ E**, a 76 km discrepancy this close to the meridian. Two London rows say station 160 and two NIWA rows name 1653. We excluded all four. [Independent page and catalogue review](independent-review.md)

We [predicted](longitude-design.json) the second discrepancy would repeat at other western stations. Of the previously unseen stations 1646–1656, three had dated rows and all three repeated it. Station 1652 prompted the search and its eastern neighbour 1653 was a control. We had already seen 1645 when we [extended the search](january-design.json) to all January dates. **Station 1644 contradicted a blanket rule**. All six of its rows are correctly west, with a small latitude difference. Stations 1658–1660 agree on east.

| Station | 1936 date | Rows plotted east in place of west | Separation |
|---|---|---:|---:|
| 1645 | 17 Jan | 3 | 642 km |
| 1647 | 18 Jan | 1 | 399 km |
| 1648 | 18 Jan | 1 | 252 km |
| 1651 | 22 Jan | 5 | 177 km |
| 1652 | 23 Jan | 32 | 76 km |

## How much did one haul matter?

The 26 November and 10 December snapshots agree on the record keys, dates, station numbers, species keys and positions. Of 134 January rows, 115 match the exact station and date at 10 of 24 printed stations. Fourteen stations have no eligible records. One linked row has no species key. Collapsing the remaining 114 rows leaves 111 station–species combinations and 77 species. The 42 discrepant rows cover 33 species. [Printed positions and transcriptions](stations.json) · [Species lists, individual IDs and all ten omission tests](results.json)

- Two of the original three species remain on both sides. Eighteen join them, including *Florometra mawsoni*. *Umbellula lindahli* drops out. The [sea-pen account](sources/vol29.pdf#page=4) gives western positions.
- Excluding 1652 changes the comparison from 3 versus 20 to **3 versus 6**. Excluding 1660 gives **3 versus 7**. Large hauls drive much of the increase. The direction survives every single-station omission.
- Including only rows explicitly ranked as species yields 3 versus 18. The main calculation also accepts a more specific identification with a species key.

**Could conflicting catalogues create false evidence of two collections?** The [cross-check](overlap-design.json) used a separate 132-row preserved-specimen query south of 70° S in January. We found 14 station, date and species matches. Thirteen agree on hemisphere. The sole conflict is at the original station, so this failed to uncover an additional exact duplicate across hemispheres elsewhere. Two incompatible dates remain excluded.

The [fish report](https://www.gbif.org/occurrence/1427468595) and [London lot 1937.7.12.672](https://www.gbif.org/occurrence/1056771804) for *Racovitzia harrissoni* land on opposite sides. [Norman's 1938 account, printed p. 60](sources/vol18.pdf#page=2) already gives **E** for this fish. The log gives **W**. At least one discrepancy predates database entry. Agreement on the event does not establish that two records refer to the same physical animal.

## Three extreme records with a competing ship name

The [original London register](sources/p129a.jpg) also puts *Nansen* beside three numbers now mapped to *Discovery II* voyages. Both vessels used those station numbers. The dates and coordinates fit the *Discovery II* log, but the handwritten entries supply neither. The register uses *Discovery* in a donor context even for material from *Challenger*. We checked all 19 lots covering accession numbers 1993.9.1.1–22. [Independent reading and station controls](register-review.md) · [Test design](register-design.json)

The flagged lots are the only GBIF records at or south of 45° S for *Diceratias pileatus* and *Bufoceratias wedli* in their respective searches. The third is the southernmost of 23 *Cryptopsaras couesii* rows, at 77.73° S versus 61.17° S for the next. Keep the three event assignments open until original jar labels or an acquisition inventory resolve the vessel. No replacement locality is inferred.

## Which colonies contained animals?

The [original question](design.json) concerned a *Scotia* dredge on Burdwood Bank on 1 December 1903. The [brachiopod study](sources/scot6pdf.pdf) reports small *Liothyrina uva*, *Terebratella dorsata* and tentative *Magellania venosa* in material from *Cephalodiscus agglutinans*. Their roughly 1–7 mm sizes fit inside the range of shell material the colony incorporated in its walls, up to 12 mm. The [colony description, pp. 417–419](sources/scot4pdf.pdf#page=3) even describes paired valves. Association alone cannot distinguish growth on a living colony from shell incorporation. The [additional account](sources/scot7pdf.pdf) and [type catalogue](sources/typecat.pdf) supply no second independent event.

The *Cephalodiscus* search over 56–52° S and 63–55° W returned seven records, none named *C. hodgsoni*. Of six Queensland *Discovery* records, two repeat the [earlier station 652 issue](../../discovery-round-6/epifauna/README.md), two carry conflicting evidence at 190, one is GH4783 and one lacks a recoverable station and date. Only the original two rows in the 412-record Brazil search share the suspect point. A corrected map cannot establish a new species record for the bank.

The [three-expedition census](tissue-review.md) found animals preserved at **seven of 14** *C. hodgsoni* stations. Four yielded empty material and three are unresolved. Of six stations shared with *C. nigrescens*, five have evidence for animals in both species. At *Terra Nova* stations 314, 316 and 348, Ridewood explicitly described colonies growing on one another. That direct contact was already published. One Australasian bottle contained empty *hodgsoni* beside two other species with animals still present. [Census rule](life-design.json) · [Original account](sources/terrapdf.pdf#page=3)

Run `python3 experiments/discovery-round-7/burdwood/verify.py --check`. The [November](sources/manifest.json) and [December](sources/december.json) manifests retain exact queries, original PDF page selections and hashes. The register images are credited to the Trustees of the Natural History Museum, London, CC BY. The verifier replays the joins and calculations from frozen sources and manual readings.
