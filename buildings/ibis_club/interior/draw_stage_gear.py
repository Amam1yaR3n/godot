"""Native stage instruments shared with Inlet Sloop. Single-item studies live in art/."""
from pathlib import Path

from PIL import Image, ImageDraw


def upright_bass():
    image = Image.new("RGBA", (21, 45))
    d = ImageDraw.Draw(image)
    edge, wood, honey, dark = "#704e3d", "#bd8050", "#dfaa68", "#5b4a40"
    d.rectangle((10,39,11,44), fill=dark)
    d.line((10,40,10,43), "#aaa492")
    body = [(8,16),(12,16),(16,19),(17,22),(16,24),(14,25),(14,27),
            (17,28),(19,30),(20,33),(20,35),(18,38),(15,40),(6,40),(2,38),
            (0,35),(0,32),(2,29),(5,27),(6,25),(3,24),(3,21),(5,18)]
    d.polygon(body, wood, edge)
    d.line([(4,22),(5,20),(8,18)], honey, width=2)
    d.line([(2,35),(2,32),(4,30),(6,29)], honey, width=2)
    d.line([(13,39),(16,38),(18,36),(19,33)], "#935f43")
    d.line([(7,25),(6,26),(6,29),(5,30)], "#81523b")
    d.line([(14,25),(15,26),(15,29),(16,30)], "#81523b")
    d.polygon([(9,4),(11,4),(12,24),(9,25)], dark, "#51463c")
    d.line((10,6,10,23), "#92745b")
    d.polygon([(8,33),(13,33),(12,37),(11,39),(9,39)], dark)
    d.line((10,24,10,33), "#ddd0a6")
    d.line((12,24,12,33), "#a68c65")
    d.line((7,31,8,29,12,29,14,31), "#946446", width=2)
    d.line((7,30,8,29,12,29,14,30), "#f0cc8b")
    d.rounded_rectangle((8,0,12,5), 1, fill="#ae744a", outline=edge)
    d.line((9,1,10,1), honey)
    for x,y in [(6,4),(12,3),(6,7),(12,6)]:
        d.line((x,y,x+2,y), dark)
        d.point((x,y), "#968375")
    return image


def vocal_mic():
    image = Image.new("RGBA", (15, 36))
    d = ImageDraw.Draw(image)
    steel, ink, lit = "#84948c", "#485b58", "#cad0b9"
    for toe in ((1,33),(13,33),(7,35)):
        d.line(((7,28),toe), ink, width=2)
    d.line((6,29,2,32), steel)
    d.line((8,29,12,32), steel)
    d.line((7,30,7,34), "#a0aba0")
    d.rectangle((6,11,8,29), fill=ink)
    d.line((7,11,7,27), lit)
    for y in (14,22,28):
        d.line((5,y,8,y), ink)
        d.point((6,y), steel)
    d.line([(2,6),(2,9),(4,11),(9,11),(11,9),(11,6)], ink, width=2)
    d.line((3,8,4,10), steel)
    d.rounded_rectangle((3,0,10,9), 3, fill="#abae9f", outline="#626964")
    d.line((5,1,8,1), "#e5dfc8")
    for y in (3,5):
        d.line((5,y,8,y), "#666e69")
    d.line((4,7,9,7), "#965d58")
    return image


def combo_amp():
    image = Image.new("RGBA", (26, 25))
    d = ImageDraw.Draw(image)
    pine, edge, trim = "#637868", "#45564c", "#876d4d"
    for x in (3,20):
        d.rounded_rectangle((x,21,x+3,24),1,fill=edge)
    d.polygon([(0,7),(3,3),(22,3),(25,7),(25,21),(23,23),(2,23),(0,21)], pine, edge)
    d.line((4,4,21,4), "#89977b")
    d.rounded_rectangle((2,8,23,21),1,fill="#b19770",outline="#634f3e")
    d.rectangle((3,9,22,13), fill="#d5bd94")
    for x in (6,12,18):
        d.rectangle((x,10,x+2,12), fill="#725e4d")
        d.point((x+1,10), "#eee1b9")
    d.line((3,13,22,13), trim)
    for y in (15,17,19):
        for x in range(4+(y//2)%2,22,3):
            d.line((x,y,x+1,y), "#967b57")
    d.line((3,14,22,14), "#cbb088")
    for x in (1,22):
        d.line((x,7,x+2,7), "#cfad79")
        d.line((x,21,x+1,22), "#ba9769")
    d.line([(8,5),(8,3),(10,1),(15,1),(17,3),(17,5)],edge,width=2)
    d.line([(9,3),(11,1),(14,1),(16,3)],"#a18b67")
    return image


if __name__ == "__main__":
    for draw in (upright_bass, vocal_mic, combo_amp):
        draw().save(Path(__file__).with_name(draw.__name__ + ".png"))
