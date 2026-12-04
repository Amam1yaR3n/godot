"""Paint the four medical interiors at the game's native room scale."""
from pathlib import Path
from PIL import Image, ImageDraw
from draw_interior import cross, bottle, carton, drawer, sign

BUILDINGS = Path(__file__).resolve().parents[2]
# Clockwise walkable perimeter, then doorway centre, wall, wainscot, trim, floor, grout.
ROOMS = {
    "community_clinic/east": ([(22,82),(375,82),(375,174),(306,174),(306,235),(22,235)],109,
                              "#e8dfc2","#9cb59c","#546f61","#dedac4","#c2c5ad"),
    "community_clinic/west": ([(25,80),(372,80),(372,175),(242,175),(242,239),(146,239),(146,175),(25,175)],193,
                              "#f0d7af","#b67e69","#795449","#d4b38c","#b39778"),
    "bayview_hospital/interior": ([(39,80),(359,80),(389,108),(389,186),(347,231),(50,231),(11,188),(11,109)],201,
                              "#e1e0d2","#94afbc","#536c7b","#c8d2ce","#b1c1bd"),
    "palm_rx/beach": ([(32,83),(354,83),(379,110),(379,182),(326,233),(79,233),(20,182),(20,106)],250,
                     "#f2dfbf","#d69a83","#79685c","#dfc8a4","#baa58e"),
}


def wall_window(d,x,y,w,h,trim,arched=False):
    box=(x,y,x+w,y+h)
    if arched:
        d.rounded_rectangle(box, radius=12, fill="#accac3", outline=trim,width=2)
    else:
        d.rectangle(box,fill="#b5cdc4",outline=trim,width=2)
    d.line((x+w//2,y+2,x+w//2,y+h-1),fill=trim)
    d.line((x+2,y+h//2,x+w-2,y+h//2),fill="#f2e4c7")
    d.line((x+5,y+h//2-2,x+12,y+h//2-9),fill="#dfebd7")
    d.rectangle((x-2,y+h,x+w+2,y+h+2),fill="#c2ab89",outline=trim)


def cabinet(d,x,y,w,trim):
    d.rectangle((x,y,x+w,y+32),fill="#a98d72",outline=trim)
    for row in (0,1):
        base=y+14+14*row
        d.rectangle((x+3,base-11,x+w-3,base),fill="#716c5d",outline="#8f7a65")
        for i,left in enumerate(range(x+5,x+w-9,12)):
            if (i+row)%3==0:
                bottle(d,left,base,6,10)
            else:
                carton(d,left,base,9,6+(i%2)*2,"#82998b" if row else "#bd8873")
        d.line((x+2,base+1,x+w-2,base+1),fill="#ddbf92")


def paint_counter(key):
    _, _, wall, panel, trim, _, _ = ROOMS[key]
    counter = Image.open(Path(__file__).with_name("counter.png")).convert("RGBA")
    d = ImageDraw.Draw(counter)
    d.rectangle((4,15,134,42), fill=panel, outline=trim)
    if key.endswith("east"):
        for x in range(8,78,7):
            d.line((x,17,x,40), fill=trim)
        d.rectangle((30,17,55,40), fill=wall, outline=trim)
        cross(d,42,28,8,3,panel,trim)
        for y in (17,29):
            drawer(d,83,y,47,11)
    elif key.endswith("west"):
        for x in (8,49,90):
            for y in (17,29):
                drawer(d,x,y,38,11)
    elif key.startswith("bayview"):
        for x in range(9,131,16):
            d.line((x,16,x,41), fill=trim)
        d.line((5,29,133,29), fill=trim)
        d.rectangle((5,25,133,27), fill=wall, outline=trim)
        d.rectangle((59,19,80,34), fill="#d7bd8e", outline=trim)
        cross(d,69,26,5,2,trim,trim)
    else:
        for x in range(7,133,5):
            d.line((x,16,x,41), fill="#ae8070")
        for y in (22,32):
            points = [(x,y + (3 if i%2 else 0)) for i,x in enumerate(range(5,134,8))]
            d.line(points, fill="#f2dfbf", width=3)
        d.rectangle((5,39,133,41), fill="#79a09a")
    d.line((3,11,135,11), fill=panel)
    counter.save(BUILDINGS/key/"counter.png")


def paint(key):
    poly,door,wall,panel,trim,floor,seam=ROOMS[key]
    im=Image.new("RGBA",(400,259))
    d=ImageDraw.Draw(im)
    left,top=poly[0]; right=poly[1][0]
    d.rectangle((left,top-59,right,top),fill=wall,outline=trim,width=2)
    d.rectangle((left+2,top-17,right-2,top-1),fill=panel,outline=trim)
    for x in range(left+8,right-2,13):
        d.line((x,top-14,x,top-3),fill=trim)
    d.line((left,top-56,right,top-56),fill=panel,width=3)
    # Floor seams stop exactly at the angled walls and recessed entrance.
    tiles=Image.new("RGBA",im.size,floor)
    t=ImageDraw.Draw(tiles)
    plank=key.endswith(("west","beach"))
    for y in range(top,244,9 if plank else 15):
        h=9 if plank else 15
        t.line((0,y,399,y),fill=seam)
        for x in range((y//h%2)*17,400,51 if plank else 23):
            t.line((x,y+1,x,y+h),fill=seam)
    if key.startswith("bayview"):
        for x in (door-12,door+12):
            t.line((x,225,x,157,x+45,157),fill="#a59c75",width=2)
    mask=Image.new("L",im.size); ImageDraw.Draw(mask).polygon(poly,fill=255)
    im.paste(tiles,(0,0),mask)
    for (x,y),(u,v) in zip(poly[1:],poly[2:]+poly[:1]):
        d.line((x,y,u,v),fill=trim,width=3)
        if y==v and y>top:
            l,r=sorted((x,u))
            d.rectangle((l,y,r,y+7),fill=panel,outline=trim)
    y=max(y for _,y in poly)
    d.rectangle((door-21,y-1,door+21,y+7),fill="#c1ae93",outline=trim)
    d.line((door-20,y+3,door+20,y+3),fill=wall)
    if key.endswith("east"):
        cabinet(d,42,39,93,trim); wall_window(d,260,32,66,32,trim)
        cross(d,183,51,12,4,panel,trim)
    elif key.endswith("west"):
        wall_window(d,45,32,56,32,trim)
        d.rectangle((119,31,161,73),fill="#c8a48c",outline=trim)
        for x in range(122,160,6): d.line((x,34,x,68+(x%3)),fill="#a57d6e",width=2)
        d.line((115,31,165,31),fill=trim,width=3)
        cabinet(d,224,39,113,trim)
    elif key.startswith("bayview"):
        for x in (76,207):
            d.rectangle((x,34,x+111,75),fill="#83979a",outline=trim,width=2)
            cabinet(d,x+5,39,100,trim)
            d.rectangle((x-2,72,x+113,76),fill="#dfd2b8",outline=trim)
        cross(d,196,53,8,3,wall,trim)
    else:
        for x in (55,276): wall_window(d,x,33,50,35,trim,True)
        sign(d,148,46)
    im.save(BUILDINGS/key/"room.png")


if __name__=="__main__":
    for location in ROOMS:
        paint(location)
        paint_counter(location)
