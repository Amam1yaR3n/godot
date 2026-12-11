"""Native cutaway interiors. Coordinates follow the walkable side of the skirting."""
from pathlib import Path
from PIL import Image, ImageDraw

SIZE = (400, 259)

def counter_end_frames(panel, edge):
    """Centre, left end and right end for flush runs of cabinet modules."""
    width, height = panel.size
    atlas = Image.new("RGBA", (3 * width, height))
    bottom = panel.getbbox()[3] - 1
    for frame, side in enumerate((None, 0, width - 1)):
        origin = frame * width
        atlas.paste(panel, (origin, 0))
        if side is not None:
            x = origin + side
            ImageDraw.Draw(atlas).line((x, 0, x, bottom), fill=edge)
    return atlas


def paving(pattern, colors, size):
    base, alternate, joint = colors
    image = Image.new("RGBA", SIZE, base)
    d = ImageDraw.Draw(image)
    width, height = size
    if pattern=='diamond':
        for y in range(-height, SIZE[1]+height, height):
            for x in range(-width, SIZE[0]+width, width):
                d.polygon([(x,y+height//2),(x+width//2,y),(x+width,y+height//2),
                           (x+width//2,y+height)], fill=alternate,outline=joint)
        return image
    for row, y in enumerate(range(0, SIZE[1], height)):
        shift = width//2 if pattern in ('boards','brick') and row%2 else 0
        for col,x in enumerate(range(-shift,SIZE[0],width)):
            shade = alternate if (row+col)%2 == 0 else base
            d.rectangle((x,y,x+width-1,y+height-1),fill=shade)
            d.line((x,y,x+width-1,y),fill=joint)
            d.line((x,y,x,y+height-1),fill=joint)
            if pattern=='terrazzo':
                d.line((x+4,y+5,x+5,y+4),fill=joint)
            if pattern=='boards' and (row+col)%4==0:
                d.line((x+width//3,y+height//2,x+width//2,y+height//2),fill=base)
    return image

def aperture(d, style, box, accent):
    l,t,r,b = box
    dark, frame, shine = '#655f51','#b79a72','#e3cba1'
    if style=='glasshouse':
        for x in range(l,r,25):
            end=min(x+24,r)
            if end-x<9: break
            d.rounded_rectangle((x,t,end,b),9,fill='#b4c9b9',outline='#607e72')
            d.rectangle((x,t+10,end,b),fill='#a9c4b3',outline='#698a7c')
            d.line((x+2,t+12,end-2,t+12),fill='#e0d0a7')
            mid=(x+end)//2
            d.line((mid,t+2,mid,b-2),fill='#79998b')
            d.line((x+3,t+6,mid,t+13,end-3,t+6),fill='#79998b')
            for dx,h in ((3,4),(8,8),(15,5)):
                if x+dx+4<end: d.ellipse((x+dx,b-h-3,x+dx+4,b-2),fill='#92a586')
        d.rectangle((l-2,b-1,r+1,b+2),fill=frame,outline=dark)
        return
    if style=='pass':
        d.rounded_rectangle(box,4,fill='#bfa17a',outline=dark)
        d.rounded_rectangle((l+2,t+2,r-2,b-3),3,fill='#8e8d7b',outline='#766c58')
        d.line((l+4,t+5,r-4,t+5),fill='#b8a98e')
        for x in range(l+6,r-12,16):
            d.rectangle((x,b-10,x+5,b-4),fill='#c1ac85',outline='#7a7763')
            d.line((x+1,b-11,x+4,b-11),fill=dark)
        for y in (b-8,b-6,b-4):
            d.line((r-13,y,r-5,y),fill='#e4d3ac')
        d.line((l,b,r,b),fill='#d7b585',width=2)
        return
    if style=='oven':
        d.rounded_rectangle(box,9,fill='#ae765d',outline='#86604e')
        d.rectangle((l,t+12,r,b),fill='#aa7259',outline='#865f50')
        d.rounded_rectangle((l+4,t+4,r-4,b-8),7,fill='#68574c',outline='#805744')
        d.rectangle((l+5,t+13,r-5,b-8),fill='#68574c')
        for x in range(l+7,r-8,8):
            d.ellipse((x,b-15,x+6,b-10),fill='#ce9a62',outline='#9a7451')
            d.line((x+2,b-13,x+4,b-14),fill='#e1b87d')
        d.rectangle((l+2,b-9,r-2,b-6),fill='#bb8e6c',outline='#896450')
        d.rectangle((l+5,b-5,r-5,b-1),fill='#72665a',outline='#61594e')
        for x in range(l+5,r-3,7):
            d.line((x,t+2,x+1,t+4),fill='#8e644e')
        return
    if style in ('shutter','locker'):
        d.rectangle(box,fill=accent,outline=dark)
        for y in range(t+3,b-1,4):
            d.line((l+2,y,r-2,y),fill=frame)
        d.rectangle((l+2,b-5,r-2,b-1),fill=dark)
        d.line((r-10,b-4,r-4,b-4),fill=shine)
        return
    radius = min((b-t)//2, (r-l)//3) if style in ('arch','garden','port') else 1
    d.rounded_rectangle(box,radius,fill=frame,outline=dark)
    d.rounded_rectangle((l+2,t+2,r-2,b-2),max(1,radius-2),fill='#a9c3b8',outline='#738e83')
    mid=(t+b)//2
    d.rectangle((l+3,mid+1,r-3,b-3),fill='#8fada4')
    if style in ('sea','port','arch'):
        d.polygon([(l+3,mid+5),(l+11,mid+1),(l+18,mid+3),(min(r-3,l+26),mid+6),(l+3,mid+6)],fill='#879d89')
        for x in range(l+8,r-9,21):
            d.line((x,mid+8,x+6,mid+8),fill='#b2c8bb')
    if style=='garden':
        for x in range(l+5,r-7,13):
            d.ellipse((x,mid-3,x+9,mid+7),fill='#8fa48b')
            d.line((x+4,mid+4,x+4,b-3),fill='#859982')
    for x in range(l+18,r-7,23):
        d.line((x,t+3,x,b-3),fill=dark,width=2)
        d.line((x+1,t+3,x+1,b-3),fill=shine)
    if style in ('transom','garden'):
        d.line((l+3,mid-2,r-3,mid-2),fill=frame,width=2)
    if style=='harbor':
        for x in range(l+4,r-4,9):
            d.line((x,mid+4,min(x+5,r-3),mid+4),fill='#b8ccbf')
        x=l+15
        d.polygon([(x,mid+2),(x+8,mid+2),(x+5,mid+4),(x+2,mid+4)],fill='#977e63')
        d.polygon([(x+4,mid-6),(x+4,mid+1),(x,mid+1)],fill='#e8d6af')
        x=r-19
        d.polygon([(x-7,mid+2),(x,mid-1),(r-3,mid),(r-3,mid+3)],fill='#91a58e')
        d.rectangle((x,mid-7,x+2,mid-1),fill='#ead4ad')
        d.line((x-1,mid-7,x+3,mid-7),fill='#b47964')
    d.rectangle((l-1,b-1,r+1,b+2),fill=frame,outline=dark)
    d.line((l,b,r,b),fill=shine)

def draw_room(folder, outline, door_edge, wall_top, wall_colors, ground, zones, windows, paint_wall_detail=None):
    image=Image.new("RGBA", SIZE)
    d=ImageDraw.Draw(image)
    wall,accent,edge,rim=wall_colors
    (left,back),(right,_)=outline[:2]
    # Rear elevation: upper cladding, inset dado and a single brass/wood rail.
    d.rectangle((left-3,wall_top,right+3,back),fill=wall,outline=edge)
    for y in range(wall_top+7,back-16,8):
        d.line((left,y,right,y),fill=rim)
    d.rectangle((left,back-15,right,back),fill=accent,outline=edge)
    for x in range(left+4,right,9):
        d.line((x,back-13,x,back-3),fill=edge)
    d.line((left,back-14,right,back-14),fill=rim)
    d.rectangle((left-4,wall_top-2,right+4,wall_top+2),fill=accent,outline=edge)
    d.line((left-2,wall_top-1,right+2,wall_top-1),fill=rim)
    floor = paving(*ground)
    for points, material in zones:
        mask=Image.new('L',SIZE)
        ImageDraw.Draw(mask).polygon(points,fill=255)
        if material[0]=='fan':
            x0,y0,x1,y1 = mask.getbbox()
            center=(x0+x1)//2
            width=(x1-x0)//2
            box=(center-width,y0,center+width,2*y1-y0)
            mosaic=Image.new('RGBA',SIZE,material[1][0])
            pen=ImageDraw.Draw(mosaic)
            for i in range(9):
                pen.pieslice(box,180+i*20,200+i*20,fill=material[1][i%2],outline=material[1][2])
            pen.arc(box,180,360,fill=material[1][2],width=2)
            pen.pieslice((center-7,y1-5,center+7,y1+5),180,360,fill=material[1][0],outline=material[1][2])
            clip=Image.new('L',SIZE)
            ImageDraw.Draw(clip).pieslice(box,180,360,fill=255)
            floor.paste(mosaic,mask=clip)
        else:
            floor.paste(paving(*material),mask=mask)
    shape=Image.new('L',SIZE)
    ImageDraw.Draw(shape).polygon(outline,fill=255)
    image.paste(floor,mask=shape)
    for style,rect in windows:
        aperture(d,style,rect,accent)
    if paint_wall_detail:
        paint_wall_detail(d)
    n=len(outline)
    for i in range(1,n):
        p,q=outline[i],outline[(i+1)%n]
        if i==door_edge:
            d.polygon([p,q,(q[0],q[1]+12),(p[0],p[1]+12)],fill='#b6a68a',outline=edge)
            for dy in (3,8):
                d.line((q[0]+1,q[1]+dy,p[0]-1,p[1]+dy),fill='#e1ceb0')
            continue
        if q[0]<p[0] and q[1]>=back+36 and p[1]>=back+36:
            d.polygon([p,q,(q[0],q[1]+11),(p[0],p[1]+11)],fill=accent,outline=edge)
            d.line((p[0],p[1]+2,q[0],q[1]+2),fill=rim)
        else:
            d.line((p,q),fill=edge,width=5)
            d.line((p,q),fill=rim,width=2)
    image.save(folder/'room.png')
