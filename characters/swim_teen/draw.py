"""Swim team jersey and close-cropped chestnut hair; see art/ for turnarounds."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"art_tools"))
from resident_sprite import export, silhouette, portrait, JAWS, VIEWS

PALETTE = dict(C="#3d4554",c="#535e7e",b="#6c7691",v="#46516c",a="#d6d7ca",d="#abafa9",
               H="#4c3c36",h="#795947",l="#a58061",J="#705343",s="#daac87",t="#c38e70",e="#43342e")
front = silhouette([(4,0),(7,2),(9,4),(9,8),(8,15),(7,21),(7,23),(6,24)])
side = [(-2,0),(3,0),(6,3),(5,9),(4,20),(4,24),(-4,24),(-5,13),(-6,4)]
left = ("a",[(-9,4),(-5,1),(-2,1),(-2,2),(-6,4),(-9,7)])
right = ("a",[(9,4),(5,1),(2,1),(2,2),(6,4),(9,7)])
lower = ("v",[(7,8),(9,6),(7,22),(6,24),(4,24)])
crown = [(4,8),(4,5),(6,2),(9,1),(12,1),(15,3),(16,6),(16,8)]
edges = dict(front=[(14,7),(14,6),(11,6),(10,7),(7,7),(6,9)],
             back=[(15,10),(13,12),(9,13),(6,11)],
             side=[(15,7),(13,6),(12,8),(10,8),(10,10),(8,10),(8,12),(6,10)])
def design(face=None):
    heads = {v:portrait(v,JAWS[face or "long"],crown,edges[v],[(6,5),(8,3),(11,3)]) for v in VIEWS}
    return (__file__,36,dict(front=front,back=front,side=side),
           dict(front=[lower,left,right],back=[lower,left,right,("d",[(-3,1),(3,1),(2,2),(-2,2)])],
                side=[("a",[(-5,3),(-2,1),(2,1),(3,3),(-1,4),(-5,8)]),lower]),
           heads,PALETTE,7)


if __name__ == "__main__":
    export(*design())
