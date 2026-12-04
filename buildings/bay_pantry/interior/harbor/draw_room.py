"""Harbor Road receiving wing, tidewater window and short front return."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from draw_room import shop_sign


def draw():
    image = Image.new("RGBA",(400,259))
    d = ImageDraw.Draw(image)
    edge, board, cap = "#776856", "#af9272", "#d3b28a"
    hull=[(14,17),(385,17),(385,239),(150,239),(150,183),(14,183)]
    d.polygon(hull,fill=board,outline=edge)
    for row,y in enumerate(range(73,228,9)):
        for x in range(16 - row*29%66,384,66):
            l,r=max(17 if y<174 else 154,x),min(381,x+65)
            if l>r:
                continue
            d.rectangle((l,y,r,min(226,y+8)),fill=("#cab18b","#d1b793","#c8ab88")[(row+x//66)%3])
            d.line((l,y+8,r,y+8),fill="#b59979")
    d.rectangle((18,20,381,73),fill="#a4b3a7",outline="#7e9084")
    for x in range(22,383,11):
        d.line((x,22,x,71), fill="#95a69b")
        d.line((x+1,24,x+1,68),fill="#adc0b0")
    d.rectangle((18,67,381,74),fill=board,outline=edge)
    d.rectangle((22,24,127,69),fill=cap,outline=edge)
    d.rectangle((27,28,122,62),fill="#bfcec3",outline="#7b958a")
    d.rectangle((28,49,121,61),fill="#82a9a2")
    d.polygon([(29,48),(42,45),(50,45),(59,48),(64,46),(77,45),(81,48),(93,49),(29,50)],fill="#a0b6a5")
    # One fishing smack in profile, rigging stays clear of the sill.
    d.polygon([(53,54),(82,54),(87,52),(83,57),(61,57)],fill="#ad8466",outline="#876f5f")
    d.rectangle((64,50,74,53),fill="#d9c6a5",outline="#978c75")
    d.line((77,35,77,53),fill="#887c64")
    d.line((77,36,83,52),fill="#a29b80")
    d.line((76,38,67,49),fill="#a29b80")
    for x,y in ((34,55),(89,58),(113,53),(46,59)):
        d.line((x,y,x+5,y),fill="#b1c5b8")
    for x in (25,120):
        d.rectangle((x,23,x+3,68),fill=board,outline=edge)
    d.rectangle((19,62,130,68),fill=cap,outline=edge)
    d.line((21,63,128,63),fill="#e5c59b")
    shop_sign(d,203,33)
    d.rectangle((14,17,385,21),fill="#738f83",outline="#5e796e")
    for x,y0,y1 in ((14,20,183),(381,20,239),(150,175,239)):
        d.rectangle((x,y0,x+4,y1),fill=board,outline=edge)
        d.line((x+1,y0+2,x+1,y1-2),fill=cap)
    for l,r,y in ((15,153,174),(151,189,226),(244,384,226)):
        d.rectangle((l,y,r,y+(9 if y==174 else 13)),fill="#799284",outline="#5c756a")
        d.line((l+1,y+1,r-1,y+1),fill="#b2c4a9")
    d.rectangle((190,229,243,239),fill="#bba68a",outline=edge)
    d.line((192,231,241,231),fill="#e4ceaa")
    d.rounded_rectangle((190,204,243,218),2,fill="#859a8a",outline="#667e72")
    d.rectangle((193,207,240,215),outline="#b4bf9f")
    image.save(HERE/"room.png")


if __name__=="__main__":
    draw()
