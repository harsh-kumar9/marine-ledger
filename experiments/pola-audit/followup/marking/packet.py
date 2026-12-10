"""Construct anonymous lists from the original scanned plates. Pixel units refer to 1040 by 1450 previews."""
from pathlib import Path

here = Path(__file__).resolve().parent
plates = {6: here/"../../sources/32372965.jp2", 7: here/"../../sources/32372964.jp2", 8: here/"../../../../data/source/32372963.jp2"}
# Each pair cuts around the removed focal line. Preserve an empty crop for the single-taxon list.
key = [
    ("J", 197, 6, 692, 978, [(1149,1169),(1185,1206)]),
    ("C", 199, 6, 692, 978, [(1266,1285),(1301,1321)]),
    ("G", 204, 7, 623, 909, [(331,350),(365,383)]),
    ("B", 208, 7, 623, 909, [(458,493)]),
    ("D", 209, 7, 624, 909, [(543,610)]),
    ("I", 210, 7, 624, 909, [(640,694)]),
    ("F", 213, 7, 625, 910, [(705,911),(927,1103)]),
    ("A", 214, 7, 627, 910, [(1113,1147),(1163,1198)]),
    ("E", 229, 8, 704, 980, [(254,272)]),
    ("H", 237, 8, 704, 986, [(297,317),(333,369)]),
]

if __name__ == "__main__":
    from PIL import Image, ImageOps
    out = here/"packet"
    out.mkdir(exist_ok=True)
    for code, station, page, left, right, cuts in key:
        im = Image.open(plates[page]).convert("L")
        # Reference thumbnails are aspect preserving, padded on the right or bottom.
        factor = min(1040/im.width, 1450/im.height)
        strips = [im.crop(tuple(round(c/factor) for c in (left, top, right, bottom))) for top, bottom in cuts]
        card = Image.new("L", (max(s.width for s in strips), sum(s.height for s in strips)), 255)
        y = 0
        for strip in strips:
            card.paste(strip, (0, y))
            y += strip.height
        ImageOps.autocontrast(card).resize((570, round(570*card.height/card.width))).save(out/f"{code}.png")
