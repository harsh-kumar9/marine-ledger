# Did feather-star hauls produce more live marks for other molluscs?

An independent reader transcribed ten anonymous species lists after the focal bivalve, station information and feather-star status were removed. The reader froze all entries and counts before the join. In the original report, an asterisk denotes collection alive. An unmarked name has unspecified condition. [Anonymous cards](packet/) · [Frozen transcription](frozen.json) · [Unblinded haul table, depths and substrates](results.json)

| Other mollusc species in the original ten hauls | Feather star reported | Feather star unlisted |
|---|---:|---:|
| Live-marked / listed species entries | 3 / 34 | 4 / 11 |
| Mean live-marked fraction, equal weight per eligible haul | 17.5% (5 hauls) | 45.8% (4 hauls) |
| Hauls with at least one other live mark | 3 / 5 | 3 / 5 |
| Median number of other species listed per haul | 3 | 2 |
| Depth range | 287–608 m | 444–875 m |

The contrasts weaken a general tendency to mark every species alive more often at feather-star stations. The two groups have overlapping depths, different mixtures of sand, mud, clay and shell material, and few hauls. Station 213 supplies 23 of the 34 entries in the first group. Treating its one named variety as a separate entry gives 3/35. Dropping that entire station gives 2/11 against 4/11. Station 229 lists only the focal bivalve and contributes no defined other-species fraction. Both positive controls worked: station 199 has one of two other species starred and 204 has two of two. The focal bivalve remains starred at four of five feather-star stations and zero of five comparison stations.

The packet preparer could see the source. Only the independent reader was masked to the stations and outcomes. The frozen SHA-256 is recorded in `check.py`. Run `python3 check.py` to reproduce the join. `packet.py` with Pillow can regenerate the ten anonymous cards from the original BHL scans. [Original station columns on pp. 6](https://www.biodiversitylibrary.org/page/32372965), [7](https://www.biodiversitylibrary.org/page/32372964) and [8](https://www.biodiversitylibrary.org/page/32372963)
