"""County sheriff substation. Project one building plan at native pixel scale."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / 'art_tools'))
from pixel_outline import ink_silhouette
from swing_door import swing_sheet

ORIGIN = (120, 145)
WALL = (-88, -32, 88, 32)
PORCH = (-30, 30, 30, 56)
POSTS = [(-28, 47, -22, 53), (22, 47, 28, 53)]
INK, TRIM = '#615d50', '#937f66'
CREAM, LIGHT, SAND = '#dfc5a3', '#f2dfbc', '#bfaa8a'
CLAY = '#bf8e75'
GREEN, GLASS, GLINT = '#455d53', '#68847d', '#a8baaa'
OLIVE, EDGE, RIDGE = '#999980', '#717660', '#c0bba1'
GOLD = '#e9c77e'


def corners(box):
    x,y,r,b = box
    return [(x,y),(r,y),(r,b),(x,b)]


class Substation:
    def __init__(self, view):
        self.view = view
        self.layers = []

    def project(self,x,y,h=0):
        if self.view == 'Back':
            x,y = -x,-y
        elif self.view == 'Side':
            x,y = y,-x
        return ORIGIN[0]+round(x), ORIGIN[1]+round(.6*y-.8*h)

    def bounds(self,box):
        points = [self.project(*p) for p in corners(box)]
        return (min(x for x,y in points)-ORIGIN[0],min(y for x,y in points)-ORIGIN[1],
                max(x for x,y in points)-ORIGIN[0],max(y for x,y in points)-ORIGIN[1])

    def layer(self,name,box,z=0):
        self.image = Image.new('RGBA',(245,248))
        self.draw = ImageDraw.Draw(self.image)
        self.layers.append((name,self.image,self.bounds(box)[3],z))

    def face(self, points, fill, outline=None):
        self.draw.polygon([self.project(*p) for p in points],fill,outline)

    def line(self, points, fill, width=1):
        self.draw.line([self.project(*p) for p in points],fill,width)

    def box(self,rect,low,high,top,front,outline=INK):
        pts = corners(rect)
        for a,b in zip(pts,pts[1:]+pts[:1]):
            if self.project(*a)[0] > self.project(*b)[0]:
                self.face([(*a,low),(*b,low),(*b,high),(*a,high)],front,outline)
        self.face([(*p,high) for p in pts],top,outline)

    def forecourt(self):
        pad=(-93,-39,93,68)
        self.layer('Paving',pad,-2)
        self.box(pad,0,1,'#cfc3ad','#afa28c','#8a8270')
        for x in (-59,-30,30,59):
            self.line([(x,33,1),(x,67,1)],'#b7ac98')
        self.box((-31,32,31,57),1,2,'#ddcfb7','#bbaa92',TRIM)
        self.layer('Shadows',pad,-1)
        for box,dx,dy in [(WALL,4,3),(PORCH,2,2)]:
            pts=[self.project(*p) for p in corners(box)]
            self.draw.polygon([(x+dx,y+dy) for x,y in pts],(66,63,49,45))

    def roof(self):
        # Hip planes share their outline and ridge; seams follow the metal panels.
        pts=[(-91,-35,61),(91,-35,61),(91,35,61),(-91,35,61)]
        a,b=(-56,0,81),(56,0,81)
        faces=[([pts[0],pts[1],b,a],(0,-1)),([pts[1],pts[2],b],(1,0)),
               ([pts[2],pts[3],a,b],(0,1)),([pts[3],pts[0],a],(-1,0))]
        def screen_normal(normal):
            x,y=self.project(*normal)
            return x-ORIGIN[0],y-ORIGIN[1]
        for ps,n in sorted(faces,key=lambda f:screen_normal(f[1])[1]):
            nx,ny=screen_normal(n)
            fill=('#a9a58b' if nx<0 or ny<0 else '#858a76' if nx>0 else OLIVE)
            self.face(ps,fill,EDGE)
            p,q=ps[:2]
            for k in range(1,9 if n[0]==0 else 5):
                t=k/(9 if n[0]==0 else 5)
                dx=p[0]+(q[0]-p[0])*t
                dy=p[1]+(q[1]-p[1])*t
                if n[0]==0:
                    # A seam ends at the ridge or the diagonal hip.
                    rise=min(35,91-abs(dx))
                    end=(dx,dy-n[1]*rise,61+20*rise/35)
                else:
                    rise=35-abs(dy)
                    end=(dx-n[0]*rise,dy,61+20*rise/35)
                self.line([(dx,dy,61),end],'#7e826c')
            for corner,tip in ((ps[0],ps[-1]),(ps[1],ps[2])):
                self.line([corner,tip],RIDGE)
        self.line([a,b],EDGE,3)
        self.line([a,b],RIDGE)
        self.box((-53,-4,-47,2),80,83,'#d2c7a9','#999585')
        self.line([(-50,-1,83),(-50,-1,103)],'#62665a',2)
        self.line([(-52,-1,91),(-48,-1,91)],'#6c7164')
        self.line([(-50,-1,101),(-50,-1,103)],'#c1bda7')

    def facade(self):
        b=self.bounds(WALL)[3]+ORIGIN[1]
        minx,_,maxx,_=self.bounds(WALL)
        def rect(l,lo,r,hi,color,edge=None):
            self.draw.rectangle((ORIGIN[0]+l,b-hi,ORIGIN[0]+r,b-lo),color,edge)
        def line(x,h,r,k,color):
            self.draw.line([(ORIGIN[0]+x,b-h),(ORIGIN[0]+r,b-k)],color)
        def window(l,r,lo,hi,panes,shutter=False):
            rect(l,lo,r,hi,LIGHT,TRIM)
            rect(l+2,lo+2,r-2,hi-2,GLASS,GREEN)
            for i in range(panes):
                x=l+2+(r-l-3)*i//panes
                if i: line(x,lo+2,x,hi-2,SAND)
                line(x+3,lo+4,x+8,lo+9,GLINT)
            rect(l-1,lo-2,r+1,lo,LIGHT,TRIM)
            if shutter:
                rect(l-2,hi-6,r+2,hi+4,SAND,INK)
                for h in (hi-4,hi,hi+3):
                    line(l,h,r,h,LIGHT)
        rect(minx+1,1,maxx-1,9,CLAY)
        line(minx+1,10,maxx-1,10,'#e5c4a6')
        if self.view=='Front':
            for l in (-79,36): window(l,l+43,15,36,3,True)
            rect(-16,1,16,39,LIGHT,TRIM)
            rect(-14,1,14,37,"#515d53",INK)
            line(-11,16,11,16,"#a89578")
            rect(17,19,26,31,SAND,TRIM)
            rect(18,20,25,30,"#d9c9ab")
            for h,stop in ((28,24),(25,23),(23,24)):
                line(19,h,stop,h,GREEN)
        elif self.view=='Back':
            for l in (-76,40): window(l,l+34,24,38,3)
            rect(-13,1,8,39,CREAM,INK)
            rect(-11,2,6,37,'#7e8872',INK)
            line(0,15,4,15,LIGHT)
            rect(12,33,19,36,'#dfc98f',INK)
            line(15,34,18,34,LIGHT)
            line(10,5,24,5,TRIM)
            rect(21,4,32,16,'#aba99a',INK)
            for h in (10,12,14): line(26,h,30,h,INK)
        else:
            window(-23,-1,17,34,1)
            window(1,23,17,34,1)

    def building(self):
        self.layer('Office',WALL)
        self.box(WALL,0,58,CREAM,CREAM)
        self.facade()
        self.box((-91,-35,91,35),56,61,LIGHT,SAND)
        self.roof()
        ink_silhouette(self.image,INK)

    def porch(self):
        for i,post in enumerate(POSTS,1):
            self.layer('Column'+str(i),post)
            self.box(post,0,54,LIGHT,CREAM)
            l,t,r,b=post
            self.box((l-1,t-1,r+1,b+1),0,7,'#d7a188',CLAY)
            self.box((l-1,t-1,r+1,b+1),50,54,LIGHT,SAND)
        self.layer('Portico',PORCH)
        self.box(PORCH,54,67,'#cabc9f',GREEN)
        self.box((-31,29,31,57),66,70,'#dccdb3',LIGHT)
        self.face([(*p,70) for p in corners((-28,32,28,55))],'#c7bba5',TRIM)
        if self.view=='Front':
            x,y=self.project(-30,56,61)
            self.draw.rounded_rectangle((x-11,y-9,x+69,y+9),2,fill=GREEN,outline=INK)
            self.draw.line((x-8,y-7,x+66,y-7),fill='#9ca890')
            star=[(0,-5),(2,-2),(5,-3),(4,0),(5,3),(2,3),(0,5),(-2,3),(-5,3),(-4,0),(-5,-3),(-2,-2)]
            self.draw.polygon([(x+a,y+b) for a,b in star],GOLD)
            self.draw.point((x,y),TRIM)
            letters={'S':'111/100/111/001/111','H':'101/101/111/101/101',
                     'E':'111/100/110/100/111','R':'110/101/110/101/101',
                     'I':'111/010/010/010/111','F':'111/100/110/100/100'}
            for i,c in enumerate('SHERIFF'):
                for row,s in enumerate(letters[c].split('/')):
                    for j,value in enumerate(s):
                        if value=='1':
                            px,py=x+10+i*8+j*2,y-4+row*2
                            self.draw.rectangle((px,py,px+1,py+1),fill='#f2dfb0')

    def save(self):
        view=self.view.lower()
        scene=['[gd_scene format=3]',f'[ext_resource type="Texture2D" path="res://buildings/county_sheriff/{view}.png" id="art"]',
               f'[node name="CountySheriff{self.view}" type="Node2D"]\ntexture_filter = 1\ny_sort_enabled = true\nz_index = 2']
        row=0
        pieces=[]
        for name,image,depth,z in self.layers:
            box=image.getbbox()
            piece=image.crop(box)
            pieces.append((row,piece))
            scene.append(f'[node name="{name}" type="Sprite2D" parent="."]\nposition = Vector2(0,{depth})\nz_index = {z}\ncentered = false\noffset = Vector2({box[0]-ORIGIN[0]},{box[1]-ORIGIN[1]-depth})\ntexture = ExtResource("art")\nregion_enabled = true\nregion_rect = Rect2(0,{row},{piece.width},{piece.height})')
            row+=piece.height+2
        atlas=Image.new('RGBA',(max(p.width for _,p in pieces),row-2))
        for y,p in pieces: atlas.paste(p,(0,y))
        atlas.save(ROOT/f'{view}.png')
        if self.view=='Front':
            scene.insert(2,'[ext_resource type="PackedScene" path="res://buildings/county_sheriff/entrance/PublicDoor.tscn" id="door"]')
            scene.append('[node name="PublicEntrance" parent="." instance=ExtResource("door")]\nposition = Vector2(0,20)')
        scene.append('[node name="Footprint" type="StaticBody2D" parent="."]')
        for name,box in zip(('Wall','WestPost','EastPost'),(WALL,*POSTS)):
            l,t,r,b=self.bounds(box)
            scene.append(f'[node name="{name}" type="CollisionPolygon2D" parent="Footprint"]\npolygon = PackedVector2Array({l},{t},{r},{t},{r},{b},{l},{b})')
        (ROOT/f'CountySheriff{self.view}.tscn').write_text('\n\n'.join(scene)+'\n')


if __name__=='__main__':
    def leaf(s):
        s.panel(0,0,12,35,GREEN,INK)
        s.panel(2,3,10,24,GLASS,"#52695f")
        s.line([(3,14),(8,8)],GLINT)
        s.panel(2,27,10,32,"#648072","#53695f")
        s.line([(10,17),(10,22)],GOLD,2)
    sheet=swing_sheet((32,50),(3,11),leaf)
    sheet.alpha_composite(swing_sheet((32,50),(29,11),leaf,True))
    sheet.save(ROOT/"entrance/public_leaf.png")
    for view in ('Front','Back','Side'):
        building=Substation(view)
        building.forecourt()
        building.building()
        building.porch()
        building.save()
