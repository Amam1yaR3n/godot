"""Three shallow lined trays inside the bakery's scallop-edged island."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent


def draw():
    im=Image.new("RGBA",(100,40))
    d=ImageDraw.Draw(im)
    edge,jade,trim="#7f7467","#8aa598","#b09b7e"
    d.polygon([(1,18),(98,18),(98,35),(94,39),(5,39),(1,36)],fill=jade,outline=edge)
    for x in (16,37,60,82):
        d.line((x,22,x,37),fill="#7b998d")
    d.line((3,36,96,36),fill=trim)
    d.line((5,38,94,38),fill="#baaa8d")
    for cx in (18,50,81):
        d.polygon([(cx,27),(cx+3,30),(cx,33),(cx-3,30)],fill="#d3b39d",outline="#ad9383")
    d.polygon([(6,0),(93,0),(99,17),(99,21),(0,21),(0,17)],fill=jade,outline=edge)
    d.rectangle((1,17,98,20),fill="#e4cfb1")
    for i in range(7):
        x=i*14+1
        d.polygon([(x,20),(x+13,20),(x+11,23),(x+7,25),(x+3,24)],
                  fill="#e4cfb1",outline="#b7a08b")
        d.line((x+2,20,x+11,20),fill="#e4cfb1")
        d.line([(x+4,21),(x+7,23),(x+9,21)],fill="#c29d87")
        d.point((x+7,21),fill="#c29d87")
    im.save(HERE/"shell_counter.png")

    # The three pastry trays use the same bent rim, loose paper liner and ticket.
    tray = Image.new("RGBA", (44, 21))
    d = ImageDraw.Draw(tray)
    d.polygon([(0,15),(4,2),(6,0),(37,0),(40,2),(43,15),(42,19),
               (40,20),(3,20),(0,18)], "#b89874", outline="#88725e")
    d.polygon([(2,15),(6,2),(37,2),(41,15),(39,17),(4,17)],
              "#af9375", outline="#927a63")
    d.line([(1,15),(4,18),(39,18),(42,15)], "#e1c39a")
    d.line((6,1,36,1), "#e5c5a0")
    tray.save(HERE / "pastry_pan.png")

    liner = Image.new("RGBA", (39, 15))
    d = ImageDraw.Draw(liner)
    d.polygon([(0,13),(3,1),(10,2),(14,0),(27,1),(34,0),(38,12),
               (33,14),(23,13),(16,14),(7,13)], "#f0dfbc", outline="#c7b18e")
    d.line([(1,12),(4,9),(5,4)], "#ded0b1")
    d.polygon([(32,1),(35,3),(36,8),(31,4)], "#e2cba8")
    liner.save(HERE / "pastry_paper.png")

    card = Image.new("RGBA", (12, 6))
    d = ImageDraw.Draw(card)
    d.polygon([(1,0),(10,0),(11,4),(10,5),(0,5)], "#f1e1bf", outline="#a68b69")
    d.line((3,2,7,2), "#aa896d")
    d.point((8,3), "#b5806b")
    card.save(HERE / "pastry_label.png")


if __name__=="__main__":
    draw()
