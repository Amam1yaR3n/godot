"""Tide Terrace dining deck, sea-facing glazing and limestone entrance floor."""
from pathlib import Path
from types import SimpleNamespace
import sys
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"art_tools"))
from urban_pixel import lettering

def draw():
    im=Image.new("RGBA",(400,259))
    d=ImageDraw.Draw(im)
    wood,green,trim="#b89470","#557a74","#97856d"
    d.rectangle((11,13,388,240),fill="#dfcdb0",outline=trim)
    for y in range(72,165,8):
        for x in range(13-((y//8)*24)%68,386,68):
            l,r=max(13,x),min(385,x+67)
            d.rectangle((l,y,r,y+7),fill=("#c6a47e","#c09c78","#cbaa84")[(x//68+y//8)%3])
            d.line((l,y+7,r,y+7),fill="#af8f70")
    d.rectangle((13,164,385,169),fill="#e0c99f",outline=trim)
    d.line((14,165,384,165),fill="#efdbad")
    for y in (186,207,228):
        d.line((14,y,384,y),fill="#d6c4a8")
        for x in range(35+((y//20)%2)*20,384,42):
            d.line((x,y-18,x,y-1),fill="#d6c4a8")
    # One continuous bay view behind the panes; side sills descend toward the street.
    spans=[(21,76),(84,154),(161,238),(246,315),(323,378)]
    for left,right in spans:
        for x in range(left,right+1):
            offset=round(max(0,79-x,x-319)*0.44)
            d.line((x,17+offset,x,79+offset),fill="#d4c5aa")
            d.line((x,24+offset,x,71+offset),fill=green)
            upper, lower = 28+offset,69+offset
            d.line((x,upper,x,lower),fill="#86b0ab")
            if upper <= 52:
                d.line((x,upper,x,52),fill="#aac8c4")
            # The horizon and islands stay level behind the angled side glazing.
            if 24<x<149 or 254<x<376:
                h=max(0,6-abs((x%95)-43)//6)
                if h and upper <= 54:
                    d.line((x,max(upper,54-h),x,54),fill="#99b09d")
                    d.point((x,55),fill="#d4cfb4")
            if (x+39)%79<17: d.point((x,61),fill="#bad0bd")
            if x%91<14: d.point((x,65),fill="#a6c5b9")
            col=("#d5967a","#f0d5ad")[(x//7)%2]
            d.line((x,23+offset,x,29+offset),fill=col)
            d.point((x,30+offset),fill="#af9980")
            d.line((x,72+offset,x,75+offset),fill="#baac92")
            d.point((x,72+offset),fill="#f2e1be")
        for x in (left,left+2,(left+right)//2,right-1,right):
            offset=round(max(0,79-x,x-319)*.44)
            d.line((x,31+offset,x,70+offset),fill=green)
    for x,y in ((215,54),(132,57),(301,53)):
        d.line((x,y-10,x,y+1),fill="#909e90")
        d.polygon([(x-1,y-8),(x-6,y),(x-1,y)],fill="#e7ddc5")
        d.polygon([(x+1,y-6),(x+4,y),(x+1,y)],fill="#d2c3a6")
        d.line((x-6,y+1,x+4,y+1),fill="#838f80")
    for x in (16,78,156,240,316,381):
        a=round(max(0,79-x,x-319)*.44)
        d.rectangle((x,17+a,x+4,79+a),fill="#ead7b6",outline=trim)
        d.line((x+1,19+a,x+1,77+a),fill="#f5e6ca")
    d.rectangle((11,13,388,19),fill=green,outline="#506a61")
    d.line((13,15,386,15),fill="#a7b8a0")
    for x in (11,384):
        d.rectangle((x,14,x+4,240),fill="#c8b598",outline=trim)
    for l,r in ((12,170),(230,387)):
        d.rectangle((l,225,r,240),fill="#729186",outline=green)
        d.line((l+1,227,r-1,227),fill="#b0bca2")
    d.rectangle((171,228,229,239),fill="#afaa93",outline=trim)
    d.line((173,231,227,231),fill="#efe1bf")
    d.rounded_rectangle((172,199,228,220),4,fill="#698980",outline=green)
    d.rounded_rectangle((174,201,226,218),3,outline="#c6b68d")
    lettering(SimpleNamespace(point=lambda x,y:(x,y),pen=d),177,208,"TIDE TERRACE","#e8dabc")
    im.save(HERE/"room.png")

if __name__=="__main__":
    draw()
