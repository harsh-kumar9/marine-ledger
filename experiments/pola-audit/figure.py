"""Make a plate of the two starred entries directly from the preserved scans (Pillow)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
paper = Image.new("RGB", (760, 422), "#faf8f1")
draw = ImageDraw.Draw(paper)


def font(size, bold=False):
    for file in [Path("/System/Library/Fonts/Supplemental") / ("Arial Bold.ttf" if bold else "Arial.ttf"),
                 Path("/usr/share/fonts/truetype/dejavu") / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")]:
        if file.exists():
            return ImageFont.truetype(str(file), size)
    raise FileNotFoundError("Install Arial or DejaVu Sans to render the plate")


def label(y, message, size, bold=False):
    draw.text((30, y), message, font=font(size, bold), fill="#153e45", anchor="lt")


label(24, "Two catches marked alive", 38, True)
label(80, "Sturany used an asterisk for an animal dredged alive.", 25)
for file, box, caption, y in [
    ("32372965.jp2", (689, 1167, 923, 1188), "Station 197   ·   26 July 1893", 139),
    ("32372964.jp2", (624, 1146, 870, 1167), "Station 214   ·   12 August 1893", 251),
]:
    label(y, caption, 24, True)
    with Image.open(HERE / "sources" / file) as page:
        # Coordinates are in a 1040 × 1450 preview of the full scan.
        scale = (page.width / 1040, page.height / 1450)
        rect = tuple(round(v * scale[i % 2]) for i, v in enumerate(box))
        crop = ImageOps.autocontrast(page.crop(rect).convert("L")).convert("RGB")
    crop = crop.resize((round(crop.width * 56 / crop.height), 56), Image.Resampling.LANCZOS)
    paper.paste(crop, (30, y + 32))
label(381, "Sturany, Mollusken I (1896), station tables on pp. 6–7.", 20)
paper.save(HERE / "live-marks.png", optimize=True)
