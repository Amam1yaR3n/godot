"""Beach textiles, drawn at the island camera's native scale from art/concept.png."""
from pathlib import Path

from PIL import Image, ImageDraw


def atlas():
    sheet = Image.new("RGBA", (64*3, 44))
    towel = Image.new("RGBA", (64, 44))
    d = ImageDraw.Draw(towel)
    d.polygon([(19,4),(26,3),(34,4),(45,3),(46,13),(45,24),(46,36),(43,39),
               (33,38),(25,39),(17,38),(18,26),(17,18)], fill="#668b8b", outline="#536c6e")
    d.polygon([(22,7),(29,6),(35,7),(42,6),(42,17),(41,28),(42,35),(34,34),
               (26,36),(21,35),(22,25),(21,18)], fill="#efe0bc")
    d.line([(22,13),(29,12),(36,13),(41,12)], fill="#a3b6a3")
    d.line([(22,31),(28,31),(34,30),(41,31)], fill="#c2bda1")
    d.line([(19,36),(23,33),(23,30)], fill="#809891")
    sheet.paste(towel, (0,0))

    blanket = Image.new("RGBA", (64,44))
    d = ImageDraw.Draw(blanket)
    d.polygon([(3,6),(16,5),(29,6),(44,4),(59,6),(58,14),(60,25),(61,36),
               (46,38),(30,36),(14,38),(2,36),(4,24)], fill="#d39178", outline="#986c58")
    for y in range(7,36):
        for x in range(4,60):
            if blanket.getpixel((x,y))[:3] != (211,145,120):
                continue
            phase = (x+(1 if y<17 else 0))//7 + (y+(1 if x>42 else 0))//5
            warp = (x//7)%2
            color = '#d99e82' if phase%2 else '#e9c6a3' if warp else '#b97e69'
            blanket.putpixel((x,y),(*bytes.fromhex(color[1:]),255))
    d.line([(5,34),(16,36),(27,34)],fill="#bc856c")
    d.polygon([(55,33),(60,29),(61,35)], fill="#e3b898", outline="#a97e67")
    sheet.paste(blanket,(64,0))

    mat = Image.new("RGBA",(64,44))
    d = ImageDraw.Draw(mat)
    for y in range(11,35,4):
        d.line((3,y,9,y+1),fill="#aa865f",width=2)
        d.line((55,y+1,61,y),fill="#ba9768",width=2)
    d.polygon([(8,9),(21,10),(37,9),(54,10),(56,33),(40,34),(26,33),(7,34)],
              fill="#d4b67d",outline="#9a815e")
    for y in range(13,33,3):
        d.line([(10,y),(24,y+1),(36,y),(53,y)], fill="#c0a172")
        for x in range(12+(y%2)*4,51,9):
            d.line((x,y-1,x+3,y-1),fill="#e5ca93")
    for x in (9,53):
        d.line((x,11,x,32),fill="#a78b66")
    sheet.paste(mat,(128,0))
    return sheet


if __name__ == "__main__":
    atlas().save(Path(__file__).with_name("linen.png"))
