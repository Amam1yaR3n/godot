"""Native pixels. Shape reference: art/curb_signal/front.png."""
from PIL import Image, ImageDraw
from draw_traffic import ROOT, SIGNAL_ON, SIGNAL_OFF, write_lens_emission

EDGE = "#323f38"
SEAM = "#505a46"
BODY = "#62735c"
LIGHT = "#8d997a"
GOLD = "#c2a066"


def frame(phase):
    image = Image.new("RGBA", (26, 68))
    d = ImageDraw.Draw(image)
    def metal(points, fill):
        d.polygon(points, fill, outline=EDGE)
    # Flared cast foot, stepped plinth, and the slim shaft it carries.
    metal([(5,60),(8,57),(17,57),(20,60),(20,63),(17,65),(8,65),(5,63)], BODY)
    d.line([(6,60),(9,58),(16,58)], fill=LIGHT)
    metal([(8,57),(10,52),(15,52),(17,57),(16,60),(9,60)], BODY)
    d.line((9,57,15,57), fill=LIGHT)
    metal([(10,26),(15,26),(15,53),(14,55),(11,55),(10,53)], BODY)
    d.line((11,29,11,52), fill=LIGHT)
    metal([(9,25),(16,25),(17,28),(15,30),(10,30),(8,28)], BODY)
    d.point((10,28), fill="#d2bf90")
    # Beveled top and brass lip enclose one continuous recessed face.
    metal([(6,4),(9,1),(16,1),(20,4),(20,24),(17,27),(8,27),(5,24),(5,6)], BODY)
    d.line([(7,5),(10,3),(16,3),(18,5)], fill=LIGHT)
    d.rounded_rectangle((6,5,19,25), radius=3, fill=GOLD)
    d.rounded_rectangle((8,6,17,24), radius=2, fill="#444f43")
    for i,y in enumerate((9,15,21)):
        d.ellipse((10,y-1,15,y+3), fill=SIGNAL_ON[i] if phase==i else SIGNAL_OFF[i])
        d.line([(9,y+1),(9,y-1),(11,y-3),(15,y-3),(17,y-1),(17,y)],fill=SEAM)
        d.line([(10,y-2),(12,y-3),(14,y-3)], fill="#a49978")
        if phase==i:
            d.point((11,y), fill=("#ffc0a0","#fff2b0","#b1f1d4")[i])
    return image


if __name__ == "__main__":
    sheet = Image.new("RGBA",(78,68))
    for phase in range(3):
        sheet.paste(frame(phase),(26*phase,0))
    sheet.save(ROOT/"curb_signal.png")
    shadow = Image.new("RGBA",(26,68))
    ImageDraw.Draw(shadow).polygon([(6,62),(11,59),(22,60),(24,62),(20,65),(9,66)],fill=(67,61,73,69))
    shadow.save(ROOT/"curb_signal_shadow.png")
    write_lens_emission("curb_signal",[frame(i) for i in range(3)],("#ffc0a0","#fff2b0","#b1f1d4"))
