"""Front glazing and merchandise from art/front_concept.png, at native size."""
def display(f, left, tenant):
    x, y = f.point(left, 43)
    p = f.pen
    def box(a, b, c, d, fill, outline=None):
        p.rectangle((x+a, y+b, x+c, y+d), fill, outline)

    # Retain the stone reveal and sill of the existing 24 px opening.
    f.rect(left, 6, left+23, 43, '#dfcbb0', '#7c7466')
    box(2,2,21,27,'#626e65','#4f5854')
    box(3,3,20,5,'#748176')
    wood, rim, light = '#98765c', '#655649', '#dfc6a0'
    if tenant == 0:
        # Hanging brass lamp above a cup on the serving counter.
        box(9,3,9,8,rim)
        p.polygon([(x+7,y+8),(x+11,y+8),(x+14,y+12),(x+4,y+12)],'#c9a571',rim)
        box(6,12,12,12,'#ecd7a6')
        box(13,14,18,19,'#b29672',rim)
        box(14,15,17,15,light)
        box(9,19,11,21,rim)
        box(10,19,10,20,light)
        box(4,18,9,22,'#e5d5b7',rim)
        box(3,23,20,26,wood,rim)
        box(4,23,19,23,light)
    elif tenant == 1:
        for yoff, frame in ((9,'#645445'),(20,'#503e39')):
            box(3,yoff+3,20,yoff+6,wood,rim)
            box(4,yoff+3,19,yoff+3,light)
            box(5,yoff-1,10,yoff+2,'#a8bcb0',frame)
            box(13,yoff-1,18,yoff+2,'#a8bcb0',frame)
            box(10,yoff,13,yoff,frame)
            box(6,yoff,7,yoff,'#d9dac4')
            box(14,yoff,15,yoff,'#d9dac4')
    else:
        for a, top, tone in ((4,11,'#92b9b9'),(13,8,'#d7a281')):
            box(a,top,a+6,21,'#434e4e','#383e3c')
            box(a+1,top+2,a+5,19,tone)
            box(a+2,top+3,a+3,top+3,'#ede0ba')
            box(a+1,22,a+6,23,'#c2ad8d',rim)
        box(3,24,20,26,wood,rim)
        box(4,24,19,24,light)
