"""Native pixel drawings of the children's sand structures."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
INK = '#896e55'
SHADE = '#b38e68'
SAND = '#d4ad79'
LIGHT = '#efd098'
TOP = '#f5dcac'


def bucket_tower():
    art = Image.new('RGBA', (26, 21))
    draw = ImageDraw.Draw(art)
    draw.ellipse((3, 14, 24, 19), fill=(88, 66, 51, 50))
    draw.polygon([(4, 7), (7, 5), (17, 5), (20, 7), (22, 15),
                  (21, 17), (16, 19), (8, 19), (3, 17), (2, 15)], fill=INK)
    draw.polygon([(5, 8), (18, 7), (20, 10), (21, 15), (19, 17),
                  (15, 18), (8, 18), (3, 16)], fill=SAND)
    draw.polygon([(16, 10), (19, 8), (21, 15), (19, 17), (15, 18)], fill=SHADE)
    draw.ellipse((4, 4, 20, 11), fill=INK)
    draw.ellipse((5, 5, 19, 10), fill=LIGHT)
    # Rear, side, then near merlons overlap the oval crown.
    for x, y, w in [(9, 2, 5), (4, 5, 3), (17, 5, 3), (10, 8, 5)]:
        draw.rectangle((x, y, x+w, y+3), fill=INK)
        draw.line((x+1, y+1, x+w-1, y+1), fill=TOP)
        draw.line((x+1, y+2, x+w-1, y+2), fill=SAND)
    draw.polygon([(8, 17), (8, 15), (10, 13), (12, 13), (14, 15), (14, 18),
                  (12, 18), (12, 16), (10, 15), (9, 17)], fill=INK)
    draw.line((10, 17, 12, 17), fill=SHADE)
    draw.point((5, 13), fill=LIGHT)
    draw.point((18, 13), fill=SAND)
    art.save(ROOT / 'bucket_tower.png')


def moat_castle():
    art = Image.new('RGBA', (47, 29))
    d = ImageDraw.Draw(art)
    # The unfinished digging leaves a footbridge of exposed sand at the gate.
    d.arc((1, 9, 45, 27), 102, 438, fill=SHADE, width=3)
    d.arc((2, 8, 44, 25), 106, 435, fill=LIGHT)
    d.polygon([(11,12),(34,13),(34,20),(26,21),(25,16),(22,15),
               (21,16),(20,21),(11,20)], fill=SAND, outline=INK)
    d.line([(14,13),(19,13),(19,12),(22,12),(22,13),(26,13),(26,12),(30,12)], fill=LIGHT)
    for x,y,w,h in [(7,3,11,17),(29,8,10,13)]:
        d.polygon([(x+1,y+3),(x+w-1,y+2),(x+w+1,y+h-2),(x+w-2,y+h),
                   (x+2,y+h),(x-1,y+h-2)], fill=SAND, outline=INK)
        d.polygon([(x+w-2,y+4),(x+w-1,y+4),(x+w,y+h-3),
                   (x+w-2,y+h-1),(x+w-4,y+h-1)], fill=SHADE)
        d.ellipse((x+1,y+1,x+w-1,y+6), fill=LIGHT, outline=INK)
        for dx,dy in [(2,2),(5,0),(w-3,2),(5,4)]:
            d.rectangle((x+dx,y+dy,x+dx+2,y+dy+2), fill=INK)
            d.point((x+dx+1,y+dy+1), fill=TOP)
    d.point((9,13), fill=LIGHT)
    d.line((31,17,32,17), fill=LIGHT)
    art.save(ROOT / 'moat_castle.png')


def washed_castle():
    art = Image.new('RGBA', (33, 17))
    d = ImageDraw.Draw(art)
    d.polygon([(2,12),(3,3),(4,1),(8,1),(8,4),(11,4),(11,2),(15,2),
               (15,6),(18,6),(17,8),(21,9),(20,12),(25,12),(26,14),
               (15,15),(14,10),(12,9),(10,10),(9,15),(2,15)], fill=SHADE, outline=INK)
    d.line([(3,4),(5,2),(7,2)], fill=LIGHT)
    d.line([(12,3),(14,3)], fill=LIGHT)
    d.line([(9,10),(11,8),(14,8),(15,9)], fill=SAND)
    d.polygon([(16,11),(17,9),(21,9),(19,11)], fill=SAND)
    d.polygon([(20,14),(22,12),(27,12),(29,14),(26,15),(21,15)], fill=SHADE, outline=INK)
    d.line((23,13,26,13), fill=SAND)
    d.line((29,15,31,15), fill=SHADE)
    art.save(ROOT / 'washed_castle.png')


if __name__ == '__main__':
    bucket_tower()
    moat_castle()
    washed_castle()
