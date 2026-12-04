"""Front-facing horizontal LED head, with either curb mounting. See art/modern_signal."""
from PIL import Image, ImageDraw, ImageOps
from draw_traffic import ROOT, SIGNAL_ON, SIGNAL_OFF, write_lens_emission
from pixel_outline import ink_silhouette

SIZE = (144,94)
FOOT = (72,86)
INK = "#353c43"


def frame(phase, left):
    image = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(image)
    # Paint the faces first. Only the assembled silhouette gets a dark rim.
    d.polygon([(63,82),(66,79),(78,79),(81,82),(81,87),(78,90),(66,90),(63,87)],
              fill="#a39c8d")
    d.polygon([(63,82),(66,79),(78,79),(81,82),(78,85),(66,85)], fill="#c3b9a6")
    d.line([(65,83),(67,85),(77,85),(79,83)], fill="#918975")
    # Both shaft walls stay vertical, including where the highlight meets the cap.
    d.polygon([(67,80),(67,13),(71,9),(76,9),(79,12),(79,16),(105,16),
               (105,25),(84,25),(77,32),(77,80),(75,82),(69,82)], fill="#69737f")
    d.polygon([(69,14),(72,11),(76,11),(72,15),(72,80),(69,80)], fill="#87909a")
    d.polygon([(74,24),(80,18),(102,18),(102,21),(82,21),(74,29)], fill="#78828c")
    d.line([(68,80),(70,82),(74,82),(76,80)], fill="#545d65")
    d.line((70,67,74,67),fill="#4c565e")
    d.point((74,70),fill="#9ba2a1")
    for x in (66,78):
        d.point((x,83), fill="#d7cbb3")
    if left:
        image = ImageOps.mirror(image)
        d = ImageDraw.Draw(image)
    # Both brackets carry the same camera-facing red/amber/green lens order.
    x = 144-135 if left else 99
    y = 13
    d.polygon([(x+a,y+b) for a,b in [(0,4),(4,0),(32,0),(35,3),(35,15),
                                       (32,18),(3,18),(0,15)]], fill="#858d94")
    joint_x = x+35 if left else x
    d.line((joint_x,y+4,joint_x,y+12), fill="#56616a")
    d.line([(x+3,y+4),(x+5,y+2),(x+30,y+2),(x+33,y+4)],fill="#afb2ae")
    d.rounded_rectangle((x+2,y+5,x+33,y+16),radius=3,fill="#aaa89b")
    d.rounded_rectangle((x+3,y+6,x+32,y+15),radius=2,fill="#464e53")
    for i in range(3):
        cx=x+8+10*i
        d.ellipse((cx-3,y+8,cx+3,y+14),fill=SIGNAL_ON[i] if phase==i else SIGNAL_OFF[i])
        d.line([(cx-4,y+10),(cx-4,y+8),(cx-2,y+6),(cx+2,y+6),(cx+4,y+8),(cx+4,y+9)],fill="#747974")
        d.line((cx-2,y+6,cx+1,y+6),fill="#a5a497")
        if phase==i:
            d.line((cx-1,y+9,cx,y+9),fill=("#ffc0a0","#fff2b0","#b1f1d4")[i])
    ink_silhouette(image, INK, {
        "#57554e": ("#918975", "#a39c8d", "#c3b9a6", "#d7cbb3"),
    })
    return image


if __name__=="__main__":
    sheet=Image.new("RGBA",(SIZE[0]*3,SIZE[1]*2))
    shadow=Image.new("RGBA",(SIZE[0],SIZE[1]*2))
    for side in range(2):
        for phase in range(3):
            sheet.paste(frame(phase,side),(SIZE[0]*phase,SIZE[1]*side))
        stamp=Image.new("RGBA",SIZE)
        d=ImageDraw.Draw(stamp)
        for pts in [[(65,85),(74,82),(85,88),(83,90),(70,91)],
                    [(72,86),(77,84),(85,87),(83,90)],
                    [(81,87),(133,86),(137,88),(135,90),(83,90)]]:
            d.polygon(pts,fill=(67,61,73,69))
        shadow.paste(ImageOps.mirror(stamp) if side else stamp,(0,SIZE[1]*side))
    sheet.save(ROOT/"modern_signal.png")
    shadow.save(ROOT/"modern_signal_shadow.png")
    write_lens_emission("modern_signal",[frame(i,False) for i in range(3)],("#ffc0a0","#fff2b0","#b1f1d4"))
