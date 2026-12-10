# How big were the basket stars on each coral?

The two basket stars collected on *Muricea pendula* had the largest central bodies in the photographs. Even the smaller of the pair was **about three times as wide** as the largest measurable star on another host. Measuring the central disc keeps the reach of curled or extended arms out of this comparison.

We noticed the contrast while reviewing the photographs. These six animals from five dives in July 2022 are the discovery sample. We used every *Astrocyclus caecilia* entry on [cruise PC2202L1](https://api.geome-db.org/v1/data/export/554/PC2202L1), matched each to a reciprocal host entry at the same event and counted each star once. [Pairing evidence, identification cautions and survey coverage](../hosts/README.md) · [Measurement plan](design.json)

| Star and ruler photograph | Coral in the field records | Approximate disc width | Second reader |
|---|---|---:|---:|
| [0094](../hosts/sources/ruler0094.jpg) | *Muricea pendula* | 32 mm | 33 mm |
| [0353](../hosts/sources/img353.jpg) | *Muricea pendula* | 21 mm | 22 mm |
| [0130](../hosts/sources/img130.jpg) | *Swiftia exserta* | 7 mm | 7 mm |
| [0244](../hosts/sources/ruler0244.jpg) | *Thesea nivea* | obscured | obscured |
| [0305](../hosts/sources/ruler0305.jpg) | *Thesea guadalupensis* | 1.7 mm | 1.5 mm |
| [0309](../hosts/sources/ruler0309.jpg) | *Thesea rubra* | 5.8 mm | 5.8 mm |

We divided the span across the central body by the pixels per millimetre on the ruler. For example, 0353 spans roughly 120 pixels. Its right-hand scale shows 874 pixels over six inches, equivalent to 152.4 mm. An [independent reading](second-reading.md) also excludes 0244. The tags and records link the photographs, including a [second view of 0305 on its branch](../hosts/sources/ruler0305b.jpg). [Source URLs and hashes](../hosts/sources.json) · [Pixel endpoints](landmarks.json) · [Calculations](results.json)

**How easily could the gap disappear?** Shrinking both *Muricea* spans by 25% and increasing their ruler lengths in pixels by 5% gives a minimum of about 15 mm. Applying the opposite errors to all other measured animals gives a maximum of 9.3 mm. This is an illustrative stress test. Camera angle, refraction, posture, and a ruler in a different plane could introduce other errors. The two readers used the same images.

**What can explain it?** Both *Muricea* field notes describe 20–30 cm or 20 cm material. The other four notes describe about 10 cm or less. The archive does not consistently distinguish colony height from the length collected. Host size, architecture, dive and collector choice are all entangled with genus. The museum reports no retained voucher for 0305, and the entry for 0309 mentions another possible identification. Removing both leaves only the 7 mm *Swiftia* star for comparison. An unmeasured large star on *T. nivea* could break the pattern. We cannot infer age, host switching or preference.

Earlier work documented [this species on a different coral in Brazil](../hosts/sources/gondim.pdf). We found no prior comparison of these five widths in the sources reviewed. For a new test, measure stars **before revealing their host names** on a separate cruise. Compare animals from the same dive and depth band on branches of similar diameter, recording whole-colony size and unoccupied branches. A small individual on *Muricea* or a large one on another genus would challenge strict separation.

Run `python3 experiments/discovery-round-7/stars/size/verify.py --check` from the repository root. The code verifies image hashes and host links and recalculates the manual readings.
