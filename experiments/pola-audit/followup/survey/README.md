# Independent Aegean survey test

The 1994–1995 CINCS project independently recorded living *Abra longicallus* and the feather star *Leptometra phalangium* north of Crete. The public reports allow that regional conclusion. They do not identify the species together in individual hauls or establish whether the bivalve was recovered more often at feather-star sites.

We selected CINCS, Kyklades, the Cretan continental shelf archive and the Greek MEDITS trawls on survey design before inspecting taxon-by-event outcomes. The [selection record](selection.json) has SHA-256 `247a41e3e67d32fce3e8e0507fb07cdb9866e566d6bbb4a84ab15a892b1b3289`. Each study below is independent of the Pola expedition. Repeated observations from one project are kept together.

### CINCS, 1994–1995

Koutsoubas and colleagues examined living molluscs collected by box corer and trawls. They sampled 22 stations on five transects north of Crete, with repeat visits along transect D. Their species list and discussion identify *A. longicallus* from shelf to slope. For box cores the team stained the material and sorted living animals. The species table reports depth ranges across the survey. It lacks replicate- or haul-level bivalve counts. [Original paper, pp. 87–93](https://doi.org/10.1007/BF03042958) · [Full text](https://www.academia.edu/21504604/Deep_sea_molluscan_fauna_of_the_Cretan_Sea_Eastern_Mediterranean_Faunal_ecological_and_zoogeographical_remarks)

On the same project's transect D, Smith and colleagues saw *L. phalangium* in patches at 200 m on video. They also identified it as one of two taxa responsible for a peak in Agassiz trawl abundance at 700 m. Their trawls ran along depth contours in four seasonal sampling periods. Neither the shared project nor a depth match identifies a particular core, tow or date for both species. The BODC and VLIZ holdings records describe the survey and give an institutional contact. No downloadable haul-by-species matrix was linked in either entry. [Original proceedings, printed pp. 229–231](https://uicnmed.org/bibliotecavirtualposidonia/wp-content/uploads/2014/04/adamsia-palliata.pdf) · [BODC holdings](https://www.bodc.ac.uk/resources/inventories/edmed/report/1165/) · [VLIZ holdings](https://www.vliz.be/en/imis?module=dataset&dasid=264)

### Kyklades, July 1986

The HCMR provider archive supplies 898 occurrence records from 16 event IDs with coordinates, depth and habitat. Stations sampled the central Aegean at 75–200 m using a hand-operated 0.1 m² Smith–McIntyre grab and a 1 mm sieve. The table preserves the provider's July event dates. Its EML study-extent field says June, while both the EML abstract and event file say July. The archive reports grab capacity but gives no replicate count per event. [Zenetos, HCMR, v1.15](https://doi.org/10.15468/nqpqe5)

| Station | Depth | Seabed | Provider record |
| --- | ---: | --- | --- |
| A17 | 200 m | Mud with detritus | *A. longicallus*, reported density 1 individual/m² |
| A34 | 150 m | Gravel with detritus | *A. longicallus*, reported density 1 individual/m² |
| A32 | 75 m | Coralligenous with *Peyssonnelia* | Crinoidea, class only |
| A36 | 88 m | Coralligenous with *Peyssonnelia* | Crinoidea, class only |

The archive contains 76 bivalve rows and 36 echinoderm rows. Twelve stations report both a nonfocal mollusc and a noncrinoid echinoderm. Neither focal bivalve row documents living tissue or empty valves, and the protocol gives no shell-exclusion rule. The only crinoids are identified to class and both come from a shallower, different substrate. No surveyed station reports the feather star by species. The historical bivalve-material restriction retains 15 stations and all four records above. Both the unrestricted and restricted strict comparisons therefore lack a feather-star-positive group and a live-status outcome. The matched effect and interval are undefined. [Event records, coverages and controls](results.json)

### Cretan continental shelf, 1988

The Dounas archive has 2,670 records from 56 event IDs at 10–60 m using the 0.1 m² Smith–McIntyre grab. All event years are 1988. Its EML abstract also mentions a separate Ionian oil spill and Cretan sampling from 1987. We used the dated Cretan records for this test. All 318 published name identifiers resolved in WoRMS. The archive contains 1,867 annelid, 563 arthropod and 240 mollusc records, with no echinoderms recorded. It includes three other *Abra* species. Neither target occurs under its accepted identifier or a registered synonym. Fifty-two stations report bivalves. Sampling of the feather star and substrate by event could not be established. [Dounas, HCMR, v1.0](https://ipt.vliz.be/eurobis/resource?r=benthoscretan) · [Name mappings and archive hashes](sources.json)

### Greek MEDITS trawls

Millot and colleagues describe regional differences in what crews recorded. Systematic benthic recording in the Argo-Saronic region began in 2019. The northern Aegean series identified benthos only to class, and other areas chiefly recorded crustaceans. Their regional analysis aggregates taxonomic groups. The paper gives access to the underlying series on request. [Millot et al., methods and data availability](https://doi.org/10.1016/j.marenvres.2026.107951)

We located a separate public JRC release with the underlying kind of haul and catch records. Filtering the original station and catch tables to Greece, GSA 22, MEDITS and 2019–2021 yielded 380 valid GOC73 trawls and 13,331 catch rows. Each catch joined to one haul by vessel, year, month, day and haul number. All 380 hauls had catch records. The feather star has code `LEPRPHA`, the bivalve `ABRRLON`. The code `BIVAVIA` identifies bivalves only to class. [MEDITS, Greece, DCF, DOI 10.2905/ef36af5d-eb4e-4a9f-9513-82a877fe71fe, 2025 release](https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/FAD/MEDBSsurvey/2025_MEDBSsurvey.zip) · [MEDITS species coding, handbook](https://www.sibm.it/MEDITS%202011/docs/Medits_Handbook_2013_version_7_25092013.pdf) · [Published bivalve code list, 2017 copy](https://doczz.net/doc/7769502/d1-e2-d2-d3-d7-d8-d9-d10-d11-d12-d1-d18-d19)

| Sampling date | Vessel / haul | Start → end depth | Tow | Feather stars recorded | Bivalve records in the same catch |
| --- | --- | --- | ---: | ---: | --- |
| 2020-08-25 | TAM 129 | 402 → 385 m | 60 min | 175 | None listed |
| 2021-07-01 | TAM 101 | 91 → 89 m | 30 min | 1 | `OSTREDU`, `NEOPCOC` |
| 2021-07-07 | TAM 111 | 120 → 153 m | 30 min | 1 | `NEOPCOC` |

The species-level bivalve code was unlisted in all 380 hauls. Detections of the feather star by year were 0/129, 1/127 and 2/124. Among 80 hauls reporting any bivalve, two recorded feather stars. Both had identifiable nonfocal bivalves. The strict contrast remains unresolved. Fifty-six hauls include class-only bivalves, and the tables provide neither sediment nor focal bivalve tissue status. Haul counts for both denominators and exact catch records are retained by year. A missing code in this survey cannot establish a live-bivalve absence. [Year-by-year controls and all hauls](medits-results.json)

### Replay and interpretation

Run `python3 analyze.py` in this directory. The standard-library script checks source hashes, validates archive joins, compares both accepted and synonymous WoRMS IDs, and writes all 72 provider events to [results.json](results.json). Counts describe recorded occurrences. The 0.1 m² sampler capacity alone does not establish the number of replicate grabs. The two archives use present-only records. An unlisted species has unknown detection and an empty or unspecified life-stage field cannot certify collection alive.

Run `python3 medits.py` to replay the 380 independent trawl joins. Run `python3 medits.py --rebuild-from /path/to/2025_MEDBSsurvey.zip` to rebuild the bounded archive from the public JRC release. The source manifest gives both hashes. The MEDITS extract and derived event tabulation are distributed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

No independent cruise in these materials supplies a matched comparison of live bivalve recovery. A CINCS catch matrix linking dates, gear, replicates, bottom and taxon records, or a comparable Aegean cruise with explicit bivalve tissue status and species-level feather-star observations, could resolve this. Regional observations and published gaps are available without contacting the survey teams.
