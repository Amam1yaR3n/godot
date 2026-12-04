"""Map the visible polo fabric in each vehicle pose into the shared native vest atlas."""
import re
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SHIRT = ((160,182,193),(132,154,166),(191,206,209))


def bake(scene, path, columns):
    rider=np.asarray(Image.open(path).convert("RGBA"))
    cover=np.asarray(Image.open(path.with_name("foreground.png")).convert("RGBA"))
    cloth=np.zeros(rider.shape[:2], dtype=bool)
    for color in SHIRT:
        cloth |= (rider[:,:,:3] == color).all(axis=2)
    cloth &= rider[:,:,3] > 0
    mapped=np.zeros_like(rider)
    h,w=rider.shape[0]//8,rider.shape[1]//columns
    for row,view in enumerate((2,0,0,0,2,1,1,1)):
        for column in range(columns):
            sy,sx=row*h,column*w
            ys,xs=np.nonzero(cloth[sy:sy+h,sx:sx+w])
            if not len(xs):
                continue
            u=(xs-xs.min()+0.5)/(xs.max()-xs.min()+1)
            v=(ys-ys.min()+0.5)/(ys.max()-ys.min()+1)
            if row==4:
                u=1-u
            width=26 if view==2 else 41
            x,y=xs+sx,ys+sy
            mapped[y,x,0]=(40-width//2+u*width).astype(int)+80*view
            mapped[y,x,1]=(29+v*42).astype(int)
            mapped[y,x,2]=255*(cover[y,x]==rider[y,x]).all(axis=1)
            mapped[y,x,3]=255
    out=HERE/"riders"
    out.mkdir(exist_ok=True)
    Image.fromarray(mapped).save(out/(scene.parent.name+".png"))


if __name__=="__main__":
    for scene in (ROOT/"vehicles").glob("*/*.tscn"):
        source=scene.read_text()
        if 'body_texture = ExtResource("body")' in source:
            path=re.search(r'path="res://([^"]+)" id="body"',source)[1]
            bake(scene,ROOT/path,int(re.search(r'hframes = (\d+)',source)[1]))

