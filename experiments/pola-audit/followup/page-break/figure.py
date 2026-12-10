"""Make a single-column evidence plate from two scanned species columns in Sturany."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def column(path, rect):
    im = Image.open(path).convert("L")
    scale = min(1040/im.width,1450/im.height)
    crop = im.crop(tuple(round(v/scale) for v in rect))
    return ImageOps.autocontrast(crop).convert("RGB").resize((630,round(crop.height*630/crop.width)), Image.Resampling.LANCZOS)


def main():
    first = column(HERE/"../stations/32372950.jp2",(618,1174,932,1321))
    second = column(HERE/"../../sources/32372949.jp2",(698,194,932,420))
    page = Image.new("RGB",(702,310+first.height+second.height),"white")
    draw = ImageDraw.Draw(page)
    def label(y,txt,size=24,bold=False):
        draw.text((35,y),txt,fill="#152f32",font=ImageFont.truetype(BOLD if bold else FONT,size))
    label(23,"Where the catalog stops",39,True)
    label(82,"Pola station 243  ·  5 June 1894  ·  103 m",24)
    label(146,"Page 21   /   All eight entries are indexed",25,True)
    page.paste(first,(35,185))
    y=185+first.height
    label(y+28,"Page 22   /   The same list continues",25,True)
    page.paste(second,(35,y+74))
    label(y+second.height+87,"An asterisk marks a species collected alive.",23)
    page.save(HERE/"station-243.png")


if __name__ == "__main__":
    main()
