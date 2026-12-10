# A living saddle oyster beyond the last digitized row

Sturany marked *Anomia ephippium* as dredged alive at station **194** on 22 July 1893, in 160 m between Kythira and Antikythera (36°03′ N, 23°06′ E). He marked it twice, once in the station table and again in species account 76. The 2024 publisher archive has 19 other occurrences at that haul. Its three records of *A. ephippium* come from stations 210, 239 and 292. The same species account marks station 210 alive, and the digitization preserves its occurrence as Pola_Mollusca_134. Sturany describes multiple specimens across the two eastern stations. His account does not give a specimen count or assign the observed attachment to echinoderm spines to either station. [Station table and substrate](https://www.biodiversitylibrary.org/page/32372965) · [Species account](https://www.biodiversitylibrary.org/page/32372950) · [Live-mark legend](https://www.biodiversitylibrary.org/page/32372967) · [Station 210 comparison](https://obis.org/occurrence/ae04fb54-e6db-4fe6-bf50-3b196bb65432)

This was a follow-up to a negative held-out test. Four stations tie at the publisher maximum of 19 occurrences. The next richest has 11. I compared the complete printed lists at those four stations. Station 1 has exactly 19 printed entries. Stations 36, 194 and 213 have 22, 26 and 24 respectively. Each of the last three publisher lists ends at its nineteenth printed entry, *Arca koreni*. The twenty-sixth entry at 194 is the live-marked saddle oyster. I reported the prediction before examining its species account on the adjacent page. This provides a way to find missing records by inspecting the ends of long lists. The production step that created the shared limit remains unknown. [Four station lists, pp. 4](https://www.biodiversitylibrary.org/page/32372967), [5](https://www.biodiversitylibrary.org/page/32372966), [6](https://www.biodiversitylibrary.org/page/32372965) and [7](https://www.biodiversitylibrary.org/page/32372964) · [Exploratory decision sequence and all four tails](extension.json)

## Prespecified five-page test

Sturany's 30 numbered accounts on pp. 16–20 contain 76 distinct taxon–station assertions across 18 stations. All six assertions with explicit live marks match publisher occurrences. All 76 readings and marks agree with the corresponding station lists. The six live-marked links are *Chama circinata* at 194 (112), *Nucula sulcata* at 227 (159), *Arca scabra* at 36 and 204 (47, 122), *Pecten opercularis* at 227 (160), and *Pecten hoskynsi* at 9 (25). The numbers in parentheses are Pola_Mollusca occurrence ID suffixes. [Frozen readings and source hashes](freeze.json) · [Account readings](accounts.txt) · [Station-table readings](station-readings.txt) · [Every pair, provider decision and candidate row](results.json)

| Printed page | Numbered accounts | Assertions | Archived historical identifications | Live marks | Missing live-marked | Missing unmarked |
|---|---:|---:|---:|---:|---:|---:|
| 16 | 7 | 17 | 15 | 0 | 0 | 2 |
| 17 | 4 | 11 | 11 | 0 | 0 | 0 |
| 18 | 9 | 19 | 18 | 4 | 0 | 1 |
| 19 | 1 | 10 | 10 | 0 | 0 | 0 |
| 20 | 9 | 19 | 8 | 2 | 0 | 11 |
| **All five** | **30** | **76** | **62** | **6** | **0** | **14** |

| Station | Historical identifications missing from the archive |
|---|---|
| 36 | *Arca pectunculoides*, *Pecten hoskynsi* |
| 194 | *Arca pectunculoides*, *Modiola phaseolina*, *Dacrydium vitreum*, *Pecten opercularis*, *Pecten similis* |
| 197 | *Arca scabra* |
| 213 | *Arca pectunculoides*, *Pecten abyssorum*, *Pecten hoskynsi* |
| 214 | *Neaera rostrata*, *Pecten hoskynsi* |
| 237 | *Neaera rostrata* |

Of the 14 unmarked omissions, three concern *Arca pectunculoides*. OBIS indexes a separate *A. koreni* row from each corresponding haul as *Bathyarca pectunculoides* (AphiaID 138799). These are three missing historical identifications for an accepted species already represented at the haul. Nine other name mappings have supporting authority or provider evidence. Two are provisional. WoRMS credits Møller for *Dacrydium vitreum* and G. O. Sars for *Pecten abyssorum*, where Sturany credits Holböll and Lovén, respectively. The preserved names and available condition evidence support historical reports at these hauls. [Source and name-service manifest](sources.json)

I visually transcribed all five account pages before inspecting catalog names for this batch and recorded the source and transcription hashes. I had seen the findings from the original six-page experiment. I then read the station tables and reconciled the ordered names against all rows of each publisher event. The table confirms a damaged second token on account 72 as station 36. Station 214 has no publisher event. *Isorropodon perplexum*, *Leda tenuis* and *Pecten testae* survive under genus-level indexes, with identifying verbatim fields or position and authority evidence. The archive drops the variety *striatus* from the *Axinus flexuosus* record. For *Nucula sulcata* the account gives Born and the table and archive give Bronn. [Provider archive](https://ipt.medobis.eu/resource?r=pola) · [Replay and record-level reasoning](replay.py)

The positive synonym control recovered *Syndosmya longicallis* at 213 as OBIS *Abra longicallus* (Pola_Mollusca_147). Two negative controls distinguish material from explicit live recovery. The unstarred *Fusus bengasiensis* at 36 is called subfossil in its species account. At 194 Sturany describes the unstarred *Modiola phaseolina* as a young valve. The counts above use the explicit mark for live status. [Positive control](https://obis.org/occurrence/4ecf9c32-3f6c-4b29-8cc0-b9678d4b92c2) · [Subfossil account](https://www.biodiversitylibrary.org/page/32372963) · [Valve account](https://www.biodiversitylibrary.org/page/32372951)

To reproduce the provider comparison from this directory, run `python3 replay.py` and compare stdout with `results.json`. The replay checks input hashes, the frozen denominator and both occurrence inventories. The archive has 54 events and 292 occurrences. The two historical sections were written by the same author about the same expedition material. The second reading corroborates the reported capture without supplying an independent biological sample.

## Wider occurrence searches

The exact-date regional requests for 1890-09-02 covered 19–21° E, 32–34° N. The 1893 Aegean requests covered 22–27° E, 35–41° N. We also checked each candidate accepted taxon worldwide for the event year in OBIS and GBIF. All result pages fit the requested limits. Both portals recovered the same three *Bathyarca* station links under a different printed name, and neither returned another historical station match for the remaining eleven unmarked pairs. The non-Pola results in the relevant searches were plants or fossils from other localities. The station-194 *Anomia* extension returned no match on either portal, while station 210 returned _134 in both. Misdated records, unexpected names, broad identifications and unpublished material can escape these filters. [Row-level checks](catalog-check.json) · [Additional query URLs and hashes](catalog-requests.json) · [Earlier three same-day queries](../../requests.json)
