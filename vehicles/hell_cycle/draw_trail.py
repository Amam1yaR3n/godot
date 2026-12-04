"""Native-pixel flame stamps, from ignition through the last embers."""
from pathlib import Path
from PIL import Image, ImageDraw

W, H = 40, 40
RUST = (169, 48, 29, 225)
ORANGE = (236, 88, 34, 255)
GOLD = (255, 169, 61, 255)
CORE = (255, 227, 147, 255)


def flame(pen, root, base, height, width, sway, color):
    points = [(1,0),(.9,.18),(.53,.48),(.55,.67),(.24,.55),
              (-.08,.77),(-.45,1),(-.36,.68),(-.73,.59),(-.55,.39),
              (-.84,.44),(-.77,.24),(-1,.10),(-.65,0)]
    pen.polygon([(round(root+x*width+sway*y*y),round(base-y*height)) for x,y in points],fill=color)


def draw():
    atlas = Image.new("RGBA",(W*4,H*4))
    for stage in range(4):
        for phase in range(4):
            stamp = Image.new("RGBA",(W,H))
            pen = ImageDraw.Draw(stamp)
            base=34
            if stage==3:
                pen.ellipse((13,base-2,25,base),fill=(160,54,35,160))
                pen.line((17,base-1,21,base-2),fill=(239,114,47,210))
                pen.point((25-(phase%2),base-2),fill=GOLD)
            else:
                strength=(1,.72,.40)[stage]
                pen.ellipse((6+stage*2,base-4,34-stage*2,base+1),fill=RUST)
                for index,(root,h,w) in enumerate([(12,10,5),(22,22,7),(29,10,4)]):
                    sway=(-8,-5,-7,-10)[(phase+index)%4]
                    height=(h+(0,2,-1,3)[(index+phase)%4])*strength
                    for scale,col in ((1,RUST),(.78,ORANGE),(.49,GOLD)):
                        flame(pen,root,base-1,height*scale,w*scale,sway*strength*scale,col)
                    if stage==0:
                        flame(pen,root+1,base-1,height*.25,w*.38,-2,CORE)
                if stage<2 and phase in (1,3):
                    x,y=14-phase,base-round(23*strength)
                    pen.line((x,y,x+1,y+1),fill=ORANGE)
            atlas.paste(stamp,(phase*W,stage*H))
    atlas.save(Path(__file__).with_name("trail.png"))


if __name__ == "__main__":
    draw()
