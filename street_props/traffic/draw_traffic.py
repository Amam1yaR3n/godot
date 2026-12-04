"""Bake editable low-poly street furniture into native, four-direction pixel sheets.

Local +Y faces the viewer. Orthographic foreshortening is 1 : .6 : .8.
The mesh and lettering below are constructed independently of the concept PNGs.
"""
from math import cos, floor, hypot, pi, sin
from pathlib import Path
import re
import sys
from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "art_tools"))
from pixel_outline import ink_silhouette


ROOT = Path(__file__).resolve().parent
HEADINGS = ((1,0),(-1,0),(0,1),(0,-1))  # front, back, left, right
STEEL = ("#777c75","#a4aba0","#d1d1bc")
PAINT = ("#50685c","#809383","#acba9d")
RED = ("#974f49","#d17867","#eba08a")
BRASS = ("#99784f","#c9a668","#e2c792")
YELLOW = ("#a97f4e","#d5a957","#edd083")
IRON = ("#595955","#73716b","#9b9486")
RIM = "#f5e6c8"
GREEN = "#517b65"
FONT = {
 "A":("010","101","111","101","101"), "B":("110","101","110","101","110"),
 "L":("100","100","100","100","111"), "M":("10001","11011","10101","10001","10001"),
 "O":("111","101","101","101","111"), "P":("110","101","110","100","100"),
 "S":("111","100","111","001","111"), "T":("111","010","010","010","010"),
 "V":("101","101","101","101","010"), "Y":("101","101","010","010","010"),
 "C":("111","100","100","100","111"), "D":("110","101","101","101","110"),
 "E":("111","100","110","100","111"), "F":("111","100","110","100","100"),
 "G":("111","100","101","101","111"), "H":("101","101","111","101","101"),
 "I":("111","010","010","010","111"), "K":("101","110","100","110","101"),
 "N":("1001","1101","1011","1001","1001"), "R":("110","101","110","101","101"),
 "U":("101","101","101","101","111"), "W":("10001","10001","10101","11011","10001"),
 "X":("101","101","010","101","101"), " ":("0",)*5
}


def turn(p, rotation):
    x,y,z = p
    c,s = rotation
    return c*x-s*y,s*x+c*y,z


class Model:
    def __init__(self):
        self.faces = []
        self.letters = []

        self.part_ids = {}
        self.part_inks = [None]
        self._part = self._rim = 0

    def part(self, ink=None, top_rim=False):
        """Group visible faces of one component. A shared label leaves joints within it smooth."""
        self._part = self._rim = 0
        if ink:
            self._part = len(self.part_inks)
            self.part_inks.append(ImageColor.getrgb(ink)+(255,))
            if top_rim:
                self._rim = len(self.part_inks)
                self.part_inks.append(self.part_inks[self._part])

    def detail(self):
        """Surface paint or fine engraving covers underlying ink without acquiring a rim."""
        self._part, self._rim = -1, 0

    def face(self, vertices, color):
        if self._part:
            flat = self._rim and all(abs(p[2]-vertices[0][2])<.001 for p in vertices)
            self.part_ids[len(self.faces)] = self._rim if flat else self._part
        self.faces.append((vertices,color))

    def solid(self, base, top, material):
        """Two corresponding rings in sequence around the outside."""
        self.face(base[::-1],material)
        for i in range(len(base)):
            j=(i+1)%len(base)
            self.face([base[i],base[j],top[j],top[i]],material)
        self.face(top,material)

    def box(self,x,y,z,w,d,h,material):
        xy=[(x,y),(x+w,y),(x+w,y+d),(x,y+d)]
        self.solid([(a,b,z) for a,b in xy],[(a,b,z+h) for a,b in xy],material)

    def cylinder(self,center,r1,r2,length,axis,material,n=12):
        x,y,z=center
        def ring(t,r):
            pts=[]
            for i in range(n):
                u=r*cos(2*pi*i/n)
                v=r*sin(2*pi*i/n)
                if axis=="z": pts.append((x+u,y+v,z+t))
                elif axis=="y": pts.append((x+u,y+t,z-v))
                else: pts.append((x+t,y+u,z+v))
            return pts
        self.solid(ring(0,r1),ring(length,r2),material)

    def append(self,part,rotation,offset=(0,0,0)):
        ox,oy,oz = offset
        def place(point):
            x,y,z = turn(point,rotation)
            return x+ox,y+oy,z+oz
        shift = len(self.part_inks)-1
        self.part_inks.extend(part.part_inks[1:])
        for i,(pts,color) in enumerate(part.faces):
            index = len(self.faces)
            self.face([place(p) for p in pts],color)
            if i in part.part_ids:
                label = part.part_ids[i]
                self.part_ids[index] = label+shift if label>0 else label
        self.letters.extend((place(p),turn(normal,rotation),color) for p,normal,color in part.letters)

    def word(self,word,center_x,y,center_z):
        # A letter dot occupies exactly one map pixel in a face-on elevation.
        x=center_x-(sum(len(FONT[c][0])+1 for c in word)-2)/2
        for c in word:
            for row,bits in enumerate(FONT[c]):
                for col,on in enumerate(bits):
                    if on=="1":
                        self.letters.append(((x+col,y,center_z+(2-row)/.8),(0,1,0),RIM))
            x+=len(FONT[c][0])+1


def plate(m, contour, y, thickness, front, reverse):
    back=[(x,y,z) for x,z in contour]
    near=[(x,y+thickness,z) for x,z in contour]
    m.solid(back,near,STEEL)
    m.face(back,reverse)
    m.face(near,front)


def panel(m,points,y,color):
    m.face([(x,y,z) for x,z in points],color)


def octagon(radius,cz):
    k=radius*.414
    return [(-k,cz+radius),(k,cz+radius),(radius,cz+k),(radius,cz-k),
            (k,cz-radius),(-k,cz-radius),(-radius,cz-k),(-radius,cz+k)]


def sign(stop):
    m=Model()
    z=51
    radius=13 if stop else 15
    m.box(-1.5,-2,0,3,2.5,z+radius-2,STEEL)
    for height in range(5,z-radius,6):
        panel(m,[(-.6,height),(.6,height),(.6,height+1.4),(-.6,height+1.4)],.65,"#7f887e")
    shape=octagon if stop else lambda r,c:[(0,c+r),(r,c),(0,c-r),(-r,c)]
    plate(m,shape(radius,z),1,1.8,RIM if stop else "#dcae61","#b4b9ae")
    for h in [z-7,z+7]:
        m.box(-4,-3.2,h,8,3.5,2.1,("#686e68","#8a938d","#c3c6b8"))
        m.cylinder((-2.7,-3.7,h+1),.7,.7,.5,"y",STEEL,6)
    if stop:
        panel(m,shape(11.4,z),2.85,"#bc6255")
        m.word("STOP",0,3.3,z)
    else:
        panel(m,shape(13.3,z),2.85,"#635d4d")
        panel(m,shape(11.9,z),2.9,"#e9bf68")
        panel(m,[(-5,44),(-2,44),(-2,50),(0,52),(3,52),(3,49),
                 (8,54),(3,59),(3,56),(-1,56),(-5,52)],3,"#504e46")
    for h in [z-radius+4,z+radius-4]:
        m.cylinder((0,2.95,h),.75,.7,.4,"y",STEEL,6)
    return m


def street(upper="PALM AV", lower="BAY ST"):
    m=Model()
    m.cylinder((0,0,0),3,3,3,"z",PAINT)
    m.cylinder((0,0,3),2.1,1.8,69,"z",PAINT)
    for word,z in [(upper,67),(lower,50)]:
        plank=Model()
        def corners(w,h):
            return [(-w+2,z+h),(w-2,z+h),(w,z+h-2),(w,z-h+2),(w-2,z-h),
                    (-w+2,z-h),(-w,z-h+2),(-w,z+h-2)]
        plate(plank,corners(20,6),-1,2,RIM,RIM)
        for orientation in [HEADINGS[0],HEADINGS[1]]:
            enamel=Model()
            panel(enamel,corners(19,5),1.15,GREEN)
            enamel.word(word,0,1.45,z)
            plank.append(enamel,orientation)
        m.append(plank,HEADINGS[0],(0,3,0))
    m.cylinder((0,0,72),1.4,1.4,1,"z",PAINT)
    m.cylinder((0,0,73),2.7,2.7,1.5,"z",PAINT)
    m.cylinder((0,0,74.5),2.4,1.3,2.3,"z",BRASS)
    return m


def street_label(name):
    short = {
        "Highway": "HWY", "CivicMews": "CIV MEWS", "NorthGardens": "N GARDENS", "CapeGardens": "CAPE GDNS",
        "BayGardens": "BAY GDNS", "SaltmeadowRoad": "SALT MDW", "WaterTowerLane": "W TOWER",
        "SouthBankRoad": "S BANK RD", "SouthMarketStreet": "S MARKET", "PalmBeachLane": "PALM BCH",
        "OrchardRise": "ORCH RISE", "LighthouseLane": "LIGHTHSE", "BathhouseLane": "BATHHOUSE",
    }
    words = re.findall(r"[A-Z][a-z]*", name)
    suffix = {"Avenue":"AV", "Road":"RD", "Lane":"LN", "Street":"ST", "Drive":"DR",
              "Court":"CT", "Terrace":"TER", "Cross":"X", "Close":"CL", "Row":"ROW"}
    base = " ".join(words[:-1]).upper()
    label = short.get(name, (base + " " + suffix.get(words[-1], words[-1].upper())).strip())
    width = lambda text: sum(len(FONT[c][0])+1 for c in text)-1
    if width(label) > 36:
        label = base
    if not label or width(label) > 36:
        raise ValueError(f"No readable street blade for {name}")
    return label


def bake_street_plates(junctions, path):
    # One atlas region per pair, with the same sprite offset and foot as StreetNames.
    width, height = 64, 108
    pairs = sorted(set(junctions))
    atlas = Image.new("RGBA", (8*width, max(1,(len(pairs)+7)//8)*height))
    regions = {}
    for index, pair in enumerate(pairs):
        model = street(*(street_label(road) for road in pair))
        frame = render(model, HEADINGS[0], (width,height), (32,75))[0]
        x, y = index%8*width, index//8*height
        atlas.paste(frame, (x,y))
        regions[pair] = (x,y,width,height)
    atlas.save(path)
    return regions


def hydrant():
    m=Model()
    for z,base,top,h,mat in [(0,7.4,7.4,2,RED),(2,7,5.7,2,RED),(4,5.8,5.9,14,RED),
                             (18,7,7,2,RED),(20,6.4,5.5,3.5,RED),(23.5,5.5,3.1,2.6,RED),
                             (26.1,2.1,2.1,2.3,BRASS)]:
        m.cylinder((0,0,z),base,top,h,"z",mat)
    for rot,r in [(HEADINGS[0],4.8),(HEADINGS[2],3.2),(HEADINGS[3],3.2)]:
        cap=Model()
        cap.cylinder((0,3,11.8),r*.76,r*.76,3,"y",RED)
        cap.cylinder((0,5.7,11.8),r*.95,r,1.3,"y",("#894e47","#a75c51","#d78a75"))
        cap.cylinder((0,7,11.8),r,r,1.4,"y",RED)
        cap.cylinder((0,8.4,11.8),r,r*.78,1,"y",RED)
        cap.cylinder((0,9.35,11.8),r*.77,r*.77,.15,"y",("#b96554",)*3)
        cap.cylinder((0,9.6,11.8),r*.38,r*.38,1.1,"y",BRASS,6)
        m.append(cap,rot)
    for x,y in [(-5,3),(0,5.4),(5,3),(0,-5.4)]:
        m.cylinder((x,y,20),.85,.85,.65,"z",BRASS,6)
    return m


def enamel_details(image,heading):
    """Group tiny cast-metal surfaces by hand after projection."""
    pen=ImageDraw.Draw(image)
    edge,shade,base,light="#955d51","#b96c5c","#d7836c","#eca58a"
    # The cast barrel has a large, uninterrupted enamel highlight.
    pen.rectangle((13,15,21,26),fill=base)
    pen.rectangle((20,16,21,25),fill=shade)
    pen.rectangle((13,17,13,24),fill=light)
    pen.line([(11,28),(14,30),(20,30),(23,28)],fill=edge)
    pen.line([(12,27),(15,28),(20,28)],fill=light)
    pen.ellipse((10,11,24,17),fill=shade,outline=edge)
    pen.ellipse((11,10,23,15),fill=base)
    pen.line([(12,14),(15,15),(19,15)],fill=light)
    pen.point((13,15),fill="#d6ad75")
    pen.point((21,15),fill="#d6ad75")
    pen.polygon([(12,12),(13,9),(15,8),(19,8),(21,10),(22,13),
                 (20,14),(15,14)],fill=base)
    pen.line([(13,11),(14,9),(16,9)],fill=light)
    pen.rectangle((16,6,18,8),fill="#b18a58")
    pen.line((16,6,17,6),fill="#e0bc7a")
    for side in [-1,1]:
        if heading[1] and side==heading[1]:
            continue
        big=bool(heading[1])
        x=17+side*(7 if big else 8)
        r=4 if big else 2
        pen.ellipse((x-2,20-r,x+2,20+r),fill=shade,outline=edge)
        pen.line((x,19-r,x,18+r),fill=light)
        pen.point((x+side*2,20),fill="#c8a167")
    if heading!=HEADINGS[1]:
        r=4 if heading==HEADINGS[0] else 3
        x,y=17,23
        pen.ellipse((x-r,y-r,x+r,y+r),fill=shade,outline=edge)
        pen.arc((x-r+1,y-r+1,x+r-1,y+r-1),180,290,fill=light)
        pen.rectangle((x-1,y-1,x+1,y+1),fill="#c39c64")
        pen.point((x-1,y-1),fill="#e9cb8e")


def drain_frame(heading,size,anchor):
    """Fit the grate openings to whole pixels after ground-plane foreshortening."""
    image=Image.new("RGBA",size)
    pen=ImageDraw.Draw(image)
    ox,oy=anchor
    horizontal=heading[0]!=0
    w,h=(15,6) if horizontal else (9,10)
    frame=(ox-w,oy-h,ox+w,oy+h)
    pen.rectangle(frame,fill="#8b8174",outline="#65655e")
    pen.line([(ox-w+1,oy+h-1),(ox-w+1,oy-h+1),(ox+w-1,oy-h+1)],fill="#b0a48e")
    pen.rectangle((ox-w+2,oy-h+2,ox+w-2,oy+h-2),fill="#747772")
    if horizontal:
        for i in range(7):
            x=ox-12+4*i
            pen.rectangle((x,oy-3,x+1,oy+3),fill="#414c4a")
        pen.line((ox-12,oy,ox+13,oy),fill="#84877d")
        hinge_y=oy-h if heading[0]>0 else oy+h
        for x in (ox-9,ox+6):
            pen.line((x,hinge_y,x+3,hinge_y),fill="#6f7068",width=2)
        pen.line((ox-2,2*oy-hinge_y,ox+2,2*oy-hinge_y),fill="#4d534e")
    else:
        for i in range(7):
            y=oy-6+i*2
            pen.line((ox-6,y,ox+6,y),fill="#414c4a")
        pen.line((ox,oy-7,ox,oy+7),fill="#8c8d82")
        hinge_x=ox+w if heading[1]>0 else ox-w
        for y in (oy-5,oy+3):
            pen.line((hinge_x,y,hinge_x,y+2),fill="#696d64",width=2)
        pen.line((2*ox-hinge_x,oy-1,2*ox-hinge_x,oy+1),fill="#50554f")
    empty=Image.new("RGBA",size)
    return image,empty,empty


SIGNAL_ON = ("#fa7054", "#ffd267", "#64deb2")
SIGNAL_OFF = ("#885a50", "#8a7854", "#506d60")


def signal(phase=0):
    m=Model()
    m.box(-6,-6,0,12,12,4,("#a29582","#c1b7a3","#d6cdb7"))
    m.box(-4.8,-4.8,4,9.6,9.6,1.6,STEEL)
    for x in [-3.2,3.2]:
        for y in [-3.2,3.2]:m.cylinder((x,y,5.6),.85,.85,1,"z",STEEL,6)
    m.cylinder((0,0,5.6),3.5,2.3,87,"z",STEEL)
    m.cylinder((0,0,86),3.3,3.3,4,"z",STEEL)
    m.cylinder((0,0,92.6),2.8,1.8,1.8,"z",STEEL)
    def arm_ring(x,z,r):
        return [(x,r*cos(2*pi*i/8),z+r*sin(2*pi*i/8)) for i in range(8)]
    m.solid(arm_ring(0,87.8,2.3),arm_ring(130,94,1.6),STEEL)
    m.box(109,-2,87,2.8,5,7.5,STEEL)
    m.box(105,-1,59,12,5,28,YELLOW)
    m.box(106,-1.7,60,10,.7,25,("#957943","#b49355","#c7ad70"))
    for z in [68,81]:
        m.box(108,-2,z,6,.8,1,STEEL)
    for i,z in enumerate((82,73,64)):
        light = SIGNAL_ON[i] if i == phase else SIGNAL_OFF[i]
        m.cylinder((111,4,z),4.1,4,.8,"y",("#504f48",)*3)
        panel(m,[(111+3.2*cos(2*pi*i/12),z+3.2*sin(2*pi*i/12)) for i in range(12)],5,light)
        # Only the upper half of each visor projects over the lens.
        for i in range(6):
            a,b=pi*i/6,pi*(i+1)/6
            m.face([(111+4.1*cos(t),y,z+4.1*sin(t)) for t,y in [(a,4.6),(b,4.6),(b,7.2),(a,7.2)]],
                   ("#625f51","#8c856a","#b1a583"))
    return m


def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def normal(a,b,c):
    return cross([v-u for u,v in zip(a,b)],[v-u for u,v in zip(a,c)])


def paint_color(material,normal_vector):
    if isinstance(material,str):
        return material
    nx,ny,nz=normal_vector
    if ny*.8+nz*.6<0:
        nx,ny,nz=-nx,-ny,-nz
    strength=(-.58*nx-.24*ny+.78*nz)/hypot(nx,ny,nz)
    return material[2 if strength>.40 else 0 if strength<-.37 else 1]


STREET_INKS = {
    "#545e58": STEEL + PAINT,
    "#844940": RED,
    "#796040": YELLOW + BRASS + ("#957943", "#b49355", "#c7ad70"),
    "#486955": (GREEN,),
}


def ink_components(image, mask, inks):
    """Give each visible interface one stroke from its higher priority component."""
    pixels,labels = image.load(),mask.load()
    l,t,r,b = mask.getbbox()
    for y in range(t,b):
        for x in range(l,r):
            group = labels[x,y]
            if group<=0:
                continue
            for xx,yy in ((x,y-1),(x+1,y),(x,y+1),(x-1,y)):
                if pixels[xx,yy][3] and 0<=labels[xx,yy]<group:
                    color = inks[group]
                    if sum(pixels[x,y][:3])>sum(color[:3]):
                        pixels[x,y] = color
                    break


def render(model,heading,size,anchor,separate_head=False,*,ink="#605e54",materials=STREET_INKS,
           face_outlines=None,outline_width=1,depth_out=None):
    w,h=size
    ox,oy=anchor
    image=Image.new("RGBA",size)
    pixels=image.load()
    shadow=Image.new("RGBA",size)
    shade=ImageDraw.Draw(shadow)
    upper=Image.new("L",size)
    heights=upper.load()
    buffer=[-1e8]*(w*h)
    part_mask = Image.new("I",size) if getattr(model,"part_ids",None) else None
    owners = part_mask.load() if part_mask is not None else None
    for index,(vertices,material) in enumerate(model.faces):
        pts=[turn(p,heading) for p in vertices]
        shadow_xy=[(round(ox+x+.098*z),round(oy+.6*y+.054*z)) for x,y,z in pts]
        shade.polygon(shadow_xy, fill=(67,61,73,69))
        projected=[(ox+x,oy+.6*y-.8*z,.8*y+.6*z) for x,y,z in pts]
        nx,ny,nz=normal(*projected[:3])
        if abs(nz)<.00001:
            continue
        coords=[(round(x),round(y)) for x,y,_ in projected]
        x0,y0=min(x for x,y in coords),min(y for x,y in coords)
        x1,y1=max(x for x,y in coords),max(y for x,y in coords)
        assert 0<x0<=x1<w-1 and 0<y0<=y1<h-1,(size,coords)
        mask=Image.new("L",(x1-x0+1,y1-y0+1))
        edge = face_outlines.get(material) if face_outlines else None
        ImageDraw.Draw(mask).polygon([(x-x0,y-y0) for x,y in coords], fill=1)
        if edge:
            # Keep the stroke inside the face, at the same depth as the glazing.
            padded = ImageOps.expand(mask, border=outline_width)
            inner = padded.filter(ImageFilter.MinFilter(2*outline_width+1))
            inner = ImageOps.crop(inner, border=outline_width)
            mask = ImageChops.add(mask, ImageChops.subtract(mask, inner))
        face_mask=mask.load()
        color=ImageColor.getrgb(paint_color(material,normal(*pts[:3])))+(255,)
        colors = (None, color, edge)
        a,b,c=projected[0]
        near=max(p[2] for p in projected)
        far=min(p[2] for p in projected)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                coverage = face_mask[x-x0,y-y0]
                if not coverage:
                    continue
                depth=max(far,min(near,c-((x-a)*nx+(y-b)*ny)/nz))
                idx=y*w+x
                if depth>=buffer[idx]-.00001:
                    buffer[idx]=depth
                    pixels[x,y]=colors[coverage]
                    if owners is not None:
                        owners[x,y]=model.part_ids.get(index,0)
                    # Inverse projection gives the true elevation at this pixel.
                    if separate_head:
                        heights[x,y]=255 if .6*depth-.8*(y-oy)>53 else 0
    for p,face,color in model.letters:
        if turn(face,heading)[1]<.95:
            continue
        x,y,z=turn(p,heading)
        u,v=floor(ox+x+.5),floor(oy+.6*y-.8*z+.5)
        if .8*y+.6*z>=buffer[v*w+u]-.65:
            pixels[u,v]=ImageColor.getrgb(color)+(255,)
    ink_silhouette(image, ink, materials)
    if part_mask is not None and part_mask.getbbox():
        ink_components(image,part_mask,model.part_inks)
    head=Image.new("RGBA",size)
    if separate_head:
        head.paste(image,mask=upper)
        image.paste((0,0,0,0),(0,0,w,h),upper)
    if depth_out is not None:
        depth_out.extend(buffer)
    return image,shadow,head


# Canvas foot stays fixed across the four columns, including foreshortened arms.
ASSETS=[
    ("stop",lambda:sign(True),(48,82),(24,58)),
    ("street",street,(64,108),(32,75)),
    ("bend",lambda:sign(False),(48,82),(24,58)),
    ("hydrant",hydrant,(36,40),(17,29)),
    ("grate",None,(36,30),(17,15)),
    ("signal",signal,(292,258),(144,169)),
]

if __name__=="__main__":
    for name,build,size,anchor in ASSETS:
        w,h=size
        sheets=[Image.new("RGBA",(4*w,h)) for _ in range(3)]
        model=build() if build else None
        for i,rotation in enumerate(HEADINGS):
            frames=(render(model,rotation,size,anchor,name=="signal") if model else
                    drain_frame(rotation,size,anchor))
            if name=="hydrant":
                enamel_details(frames[0],rotation)
                ink_silhouette(frames[0], "#844940", {"#796040": BRASS})
            for sheet,frame in zip(sheets,frames):
                sheet.paste(frame,(i*w,0))
        for suffix,sheet in zip(("","_shadow","_overhead"),sheets):
            if sheet.getbbox():
                sheet.save(ROOT/(name+suffix+".png"))

    # Keep the original directional atlas layout for the impact/damage system.
    for phase, suffix in [(1, "amber"), (2, "green")]:
        sheet = Image.new("RGBA", (292*4,258))
        model = signal(phase)
        for i, rotation in enumerate(HEADINGS):
            head = render(model,rotation,(292,258),(144,169),True)[2]
            sheet.paste(head,(292*i,0))
        sheet.save(ROOT / f"signal_{suffix}.png")


def write_lens_emission(name, frames, highlights=()):
    """Extract just the switched-on native lens pixels for a single unshaded draw."""
    masks = []
    for phase,frame in enumerate(frames):
        lit = {ImageColor.getrgb(SIGNAL_ON[phase])+(255,)}
        if highlights:
            lit.add(ImageColor.getrgb(highlights[phase])+(255,))
        mask = Image.new("RGBA",frame.size)
        mask.putdata([c if c in lit else (0,0,0,0) for c in frame.getdata()])
        masks.append(mask)
    bounds = ImageChops.lighter(masks[0], ImageChops.lighter(masks[1],masks[2])).getbbox()
    x,y,r,b = bounds
    sheet = Image.new("RGBA",((r-x)*3,b-y))
    for phase,mask in enumerate(masks):
        sheet.paste(mask.crop(bounds),(phase*(r-x),0))
    sheet.save(ROOT/(name+"_emission.png"))
    return x,y


if __name__=="__main__":
    write_lens_emission("signal",[Image.open(ROOT/f"signal_{state}.png").crop((0,0,292,258))
                                  for state in ("overhead","amber","green")])
