"""Native-pixel drawing primitives and interaction atlas packing for unique furnishings."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops


def canvas(size):
    image = Image.new("RGBA", size)
    return image, ImageDraw.Draw(image)


def strip(folder: Path, key: str, frames):
    frames = list(frames)
    width, height = frames[0].size
    atlas = Image.new("RGBA", (width * len(frames), height))
    for index, frame in enumerate(frames):
        assert frame.size == (width, height)
        atlas.alpha_composite(frame, (index * width, 0))
    atlas.save(folder / (key + ".png"))


PANE_OUTLINES = {}


def glass(folder, key, size, pane, cover=None, shards=None):
    """Local pane silhouette controls the reflection, fracture, and shards at its sill."""
    PANE_OUTLINES[folder / key] = pane
    w,h = size
    mask = Image.new("L",size)
    ImageDraw.Draw(mask).polygon(pane,255)
    left,top,right,bottom = mask.getbbox()
    x,y = (left+right)//2,(top+bottom)//2
    frames = []
    for state in range(3):
        im,d = canvas(size)
        if state == 0:
            for dx in (3,8):
                d.line((left+dx,top+7,left+dx+6,top+1),fill=(236,230,201,116))
            d.line((right-12,bottom-2,right-7,bottom-6),fill=(216,225,204,103))
        elif state == 1:
            for tip in [(left+2,top+3),(right-3,top+1),(right,bottom-4),(left+8,bottom-1)]:
                ex,ey = tip
                d.line([(x,y),((x*2+ex)//3,(y+ey)//2),((x+2*ex)//3,(y*2+ey)//3),(ex,ey)],"#ccd7c9")
        else:
            for sx,sy,sign in [(left+3,top+1,1),(right-5,top+3,-1),(right-8,bottom-2,-1)]:
                d.polygon([(sx,sy),(sx+sign*7,sy),(sx+sign*2,sy+4)],"#aac0b5","#768e88")
        im.putalpha(ImageChops.multiply(im.getchannel("A"),mask))
        if state == 2:
            d.polygon([(w//4,h-3),(w//4+5,h-4),(w//4+3,h-1)],"#c4d2c5","#7c9289")
        if cover is not None and state < 2:
            im = cover.copy() if state == 0 else Image.alpha_composite(cover, im)
        if shards is not None and state == 2:
            im = shards
        frames.append(im)
    strip(folder,key+"_glass",frames)


def opening_atlases(folder, key, pose):
    strip(folder,key,[pose(0),pose(1),pose(1,True)])
    strip(folder,key+"_opening",[pose(i/6) for i in range(7)])


def glass_cases(folder, cases):
    """Pack three inventory states; each painter defines its own furniture and pane."""
    for index,(paint,pane) in enumerate(cases):
        key=f"case{index}"
        frames=[paint(state) for state in range(3)]
        strip(folder,key,frames)
        if pane:
            glass(folder,key,frames[0].size,pane)
