"""Cup and lid dispenser on the street hatch's ledge."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def draw():
    im = Image.new("RGBA", (32, 23))
    d = ImageDraw.Draw(im)
    wood, kraft, paper = "#896849", "#c99867", "#ebd4a9"
    rim, lid, edge = "#f3e3c0", "#d4bfa1", "#9e8870"
    steel, green, light = "#48655d", "#658478", "#99ab91"
    d.rounded_rectangle((1,7,30,20), 2, fill="#ad805a", outline=wood)
    d.rectangle((2,12,29,20), fill="#617167")
    # Rolled paper rims break the narrowing silhouette of the left stack.
    d.polygon([(3,4),(15,4),(13,19),(6,19)], fill=kraft, outline=wood)
    for y in (9,12,15):
        d.line([(4,y),(6,y+1),(12,y+1),(14,y)], fill=paper)
        d.line((6,y+2,11,y+2), fill="#ad8056")
    d.ellipse((2,0,16,6), fill=rim, outline=wood)
    d.ellipse((4,2,14,4), fill="#caad8b")
    d.line((6,2,12,2), fill="#b59a7c")
    for y in (15,12,9):
        d.rounded_rectangle((18,y,29,y+4), 2, fill=lid, outline=edge)
        d.line((20,y+1,27,y+1), fill=rim)
    d.ellipse((18,7,29,12), fill=paper, outline=edge)
    d.line((21,9,26,9), fill=rim)
    for x in (0,29):
        d.rectangle((x,11,x+2,21), fill=green, outline=steel)
        d.point((x+1,12), fill=light)
    d.rectangle((1,16,30,18), fill=green, outline=steel)
    d.line((2,16,29,16), fill=light)
    d.rectangle((0,20,31,22), fill=green, outline=steel)
    im.save(HERE / "takeaway_cups.png")


if __name__ == "__main__":
    draw()
