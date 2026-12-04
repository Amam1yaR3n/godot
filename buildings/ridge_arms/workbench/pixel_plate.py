"""Integer-grid drawing surface for layered workbench artwork."""
from PIL import Image, ImageDraw


class Plate:
    def __init__(self, size, origin, scale):
        self.image = Image.new("RGBA", size)
        self.draw = ImageDraw.Draw(self.image)
        self.origin = origin
        self.scale = scale

    def point(self, x, y):
        return round(self.origin[0] + self.scale[0]*x), round(self.origin[1] + self.scale[1]*y)

    def poly(self, points, fill, outline="#494650"):
        self.draw.polygon([self.point(*p) for p in points], fill, outline)

    def line(self, points, color, width=1):
        self.draw.line([self.point(*p) for p in points], color, width)

    def box(self, x, y, right, bottom, fill, outline=None):
        self.draw.rectangle([self.point(x,y), self.point(right,bottom)], fill, outline)

    def dot(self, x, y, color):
        self.draw.point(self.point(x, y), color)

    def path(self, start, segments, fill=None, edge=None, width=1):
        points = [self.point(*start)]
        x,y = start
        for segment in segments:
            if len(segment) == 2:
                x,y = segment
                points.append(self.point(x,y))
                continue
            ax,ay,bx,by,ex,ey = segment
            for i in range(1,25):
                t = i/24
                u = 1-t
                points.append(self.point(u**3*x+3*u*u*t*ax+3*u*t*t*bx+t**3*ex,
                                         u**3*y+3*u*u*t*ay+3*u*t*t*by+t**3*ey))
            x,y = ex,ey
        if fill is not None:
            self.draw.polygon(points,fill)
        if edge:
            if fill is not None:
                points.append(points[0])
            self.draw.line(points,edge,width)

    def bolt(self, x, y, r, warm=False):
        dark,mid,light = ("#634d42","#a77e59","#e2bd86") if warm else ("#44464b","#858681","#d5cfc0")
        a,b = self.point(x-r,y-r),self.point(x+r,y+r)
        self.draw.ellipse((a,b),fill=dark,outline="#413e40")
        if min(b[0]-a[0],b[1]-a[1]) >= 2:
            self.draw.ellipse((a[0]+1,a[1]+1,b[0]-1,b[1]-1),fill=mid)
        self.line([(x-r*.63,y-r*.15),(x-r*.25,y-r*.65),(x+r*.15,y-r*.65)],light,1)
        self.line([(x-r*.36,y+r*.37),(x+r*.4,y-r*.23)],dark,1)



def wound_band(plate, sections, palette, overlaps):
    """Five pairs of points follow the local crown, side and return of the wrap."""
    light, face, fold, underside, edge = palette
    def across(row, position):
        (x, y), (end_x, end_y) = sections[row]
        return x + (end_x-x)*position, y + (end_y-y)*position

    def on_side(position, depth):
        x,y=across(1,position)
        end_x,end_y=across(2,position)
        return x+(end_x-x)*depth,y+(end_y-y)*depth

    for i, color in enumerate((light, face, fold, underside)):
        plate.poly([across(i,0), across(i,1), across(i+1,1), across(i+1,0)],color,None)
    for position in overlaps:
        seam=[across(i,position+offset) for i,offset in enumerate((.074,0,-.086,-.060,-.018))]
        plate.line(seam[:2],face)
        plate.poly([seam[1],across(1,position+.027),across(2,position-.069),seam[2]],fold,None)
        plate.line(seam[2:],underside)
        # A pinched lip catches light only near the bend, tapering across the main face.
        plate.poly([on_side(position-.014,.035),on_side(position-.026,.27),
                    on_side(position-.048,.42),on_side(position-.035,.18)],light,None)
    left=[section[0] for section in sections]
    right=[section[1] for section in sections]
    plate.line(left+[right[-1]]+right[::-1][1:]+[left[0]],edge)


def pack_layers(pieces, atlas_width, output):
    """Pack trimmed art and return native rectangles and mounting offsets for Godot."""
    regions = [None]*len(pieces)
    x = y = shelf = 0
    for i in sorted(range(len(pieces)),key=lambda i: -pieces[i][1].height):
        w,h = pieces[i][1].size
        if x+w > atlas_width:
            x,y,shelf = 0,y+shelf+1,0
        regions[i] = (x,y,w,h)
        x += w+1
        shelf = max(shelf,h)
    atlas = Image.new("RGBA",(atlas_width,y+shelf))
    for (_,im),region in zip(pieces,regions):
        atlas.paste(im,region[:2])
    atlas.save(output)
    bounds = [box for box,_ in pieces]
    left,top = min(b[0] for b in bounds), min(b[1] for b in bounds)
    right,bottom = max(b[2] for b in bounds), max(b[3] for b in bounds)
    return [f"const PREVIEW_BOUNDS := Rect2({left}, {top}, {right-left}, {bottom-top})",
            "const PREVIEW_REGIONS := [",*(f"\tRect2{r}," for r in regions),"]",
            "const PREVIEW_OFFSETS := [",*(f"\tVector2{b[:2]}," for b in bounds),"]"]
