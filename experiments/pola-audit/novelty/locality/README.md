# The published coordinates of two marine snail types land in Algeria

The holotype is the individual specimen that fixes the scientific name of a species. For two snails described in 2014, the type locality is identified by name as **Algarrobo Bank (Avempace Bank) in the Alboran Sea**. The longitude printed alongside that correct name leads to inland Algeria.

| Specimen | Accession at the Museo Nacional de Ciencias Naturales, Madrid | What the source gives |
|---|---|---|
| *Melanella scarifata*, holotype | MNCN 15.05/60139 | Live-collected on DEEPER 0409 trawl BT04 |
| *Graphis pruinosa*, holotype | MNCN 15.05/60140H | Live-collected on BT04. Seven paratypes share the locality, MNCN 15.05/60140P |
| *Alexandromenia avempacensis*, holotype | MNCN 15.02.100 | A separate species description identifies the same BT04 trawl, the two matching depths and west longitude |

Gofas and colleagues give 36°21.08′N, 3°58.58′E at the start of the trawl on **4 April 2009**, and 36°21.06′N, 3°58.07′E at the end. The station description and the two type accounts all use east. Pedrouzo and colleagues identify the same cruise, station and bank and give 3°58.6′W to 3°58.1′W, rounded to a tenth of a minute. Both papers report 349 to 365 m. The papers share two coauthors and the original event. Independent seabed mapping puts the summit of Avempace Bank near 3°58′W. [Gofas et al., methods and type descriptions](https://doi.org/10.3989/scimar.04097.27A) · [Pedrouzo et al., specimen and station](https://treatment.plazi.org/GgServer/xhtml/03F18793E945175A2744DE1BFEF10FDF) · [Bank mapping](https://riuma.uma.es/xmlui/bitstream/handle/10630/4529/13205389v_18.pdf?isAllowed=y&sequence=14) · [Madrid type inventory](https://www.mncn.csic.es/sites/default/files/inline-files/WORD%20CON%20LISTADO%20TIPOS%202024_LG.pdf)

![Map of the trawl start positions. West longitude places the trawl in the Alboran Sea. East longitude puts it inland in Algeria, 712 kilometres away.](haul-bt04.png)

NOAA's one-arc-minute ETOPO1 relief grid assigns elevations of **+498 and +522 m** to the two printed eastern endpoints. At the corresponding western positions it gives **−396 and −369 m**. This coarse grid distinguishes land and underwater terrain. The expedition soundings remain the relevant actual tow depths. The great-circle displacement between the two candidate start positions is **712.01 km**, and between the end positions it is **710.49 km**. Natural Earth land polygons place both eastern points inside Algeria. [Four NOAA grid responses and geographic sources](sources.json) · [Calculated positions and distances](results.json)

The World Register of Marine Species currently repeats **E** in the free-text type-locality note for both snails. The regional distribution entries correctly name Spain or the Strait and Alboran Sea area. They contain no point coordinates. A map made by parsing the notes could therefore introduce a false inland point. A museum collection inventory confirms the specimens and accessions. It gives no collecting longitude. A separate audit of GBIF and the museum’s published malacology records found no georeferenced occurrence for either holotype. [Museum and GBIF searches, controls and limits](museum-check.json)

The eastern coordinate also reached a published 2020 occurrence table for a third snail, *Opaliopsis atlantis*, and a 2024 comparison of marine assemblages. [2020 distribution table](https://doi.org/10.11606/1807-0205/2020.60.59) · [2024 community study](https://doi.org/10.3389/fmars.2024.1451567)

The published west position for BT04 was already known in 2014. The finding here is the uncorrected conflict between the two snail accounts, the later registration of their localities, and the matching account of the same trawl. The search did not establish who first noticed the conflict. [Melanella entry](https://www.marinespecies.org/aphia.php?p=taxdetails&id=827459) · [Graphis entry](https://www.marinespecies.org/aphia.php?p=taxdetails&id=827460)

Restore **W** for both longitude fields when georeferencing the type series. The most direct further check would be the original trawl-navigation sheet or a photographed museum ticket with coordinates. The original publications and registry entries have been preserved as evidence. This investigation made no changes to external records.

Run `python3 check.py` to replay the land-mask, gridded relief and distance checks from the frozen inputs. `figure.py` redraws the map with Matplotlib. [Publication and registry checks](../literature/README.md)
