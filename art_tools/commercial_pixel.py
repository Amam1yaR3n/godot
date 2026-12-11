"""Native-pixel orthographic building parts used by the island commercial district."""
from pathlib import Path
from itertools import combinations
from PIL import Image, ImageColor, ImageDraw
from pixel_outline import ink_silhouette

INK, TRIM = '#615c53', '#968470'
CREAM, LIGHT, SAND = '#e6ceb0', '#f3dfbe', '#c6b9a5'
GLASS, FRAME, GLINT = '#789791', '#486763', '#abc1b3'
CORAL, JADE, GOLD = '#c88671', '#82a396', '#d6ac75'
ORIGIN = (310,480)
VIEWS = ('Front','Back','Side')


def corners(box):
    l,t,r,b = box
    return [(l,t),(r,t),(r,b),(l,b)]


class Building:
    def __init__(self,view):
        self.view = view
        self.layers = []
        self.solids = []
        self.solid_plans = []
        self.children = []
        self.day_batches = []

    def project(self,x,y,z=0):
        if self.view=='Side': x,y=-y,x
        elif self.view=='Back': x,y=-x,-y
        return ORIGIN[0]+round(x), ORIGIN[1]+round(.6*y-.8*z)

    def bounds(self,box):
        pts=[self.project(*p) for p in corners(box)]
        return (min(x for x,y in pts),min(y for x,y in pts),
                max(x for x,y in pts),max(y for x,y in pts))

    def layer(self,name,box,z=0,solid=False):
        depth=self.bounds(box)[3]-ORIGIN[1]
        image=Image.new('RGBA',(640,720))
        self.layers.append((name,image,depth,z))
        self.pen=ImageDraw.Draw(image)
        if solid: self.solids.append((name,box))

    def face(self,pts,fill,edge=None):
        self.pen.polygon([self.project(*p) for p in pts],fill,edge)

    def line(self,pts,fill,width=1):
        self.pen.line([self.project(*p) for p in pts],fill,width)

    def box(self,rect,low,high,top=LIGHT,side=CREAM,edge=INK):
        l,t,r,b=self.bounds(rect)
        top_y,base_y=b-round(.8*high),b-round(.8*low)
        self.pen.rectangle((l,top_y,r,base_y),side,edge)
        self.pen.rectangle((l,t-round(.8*high),r,top_y),top,edge)

    def ground(self,rect):
        self.layer('Pavement',rect,-2)
        self.box(rect,0,1,'#d3c7b3','#b7a996','#958977')
        l,t,r,b=rect
        for x in range(l+22,r,26):
            self.line([(x,t+1,1),(x,b-1,1)],'#c4b9a6')
        for y in range(t+22,b,28):
            self.line([(l+1,y,1),(r-1,y,1)],'#c4b9a6')

    def shadow(self,*rects):
        self.layer('Shade',rects[0],-1)
        for rect in rects:
            self.pen.polygon([(x+5,y+4) for x,y in
                              [self.project(*p) for p in corners(rect)]],(65,65,54,40))

    def roof(self,rect,h):
        l,t,r,b=rect
        self.box((l-2,t-2,r+2,b+2),h-3,h+1)
        self.face([(*p,h+1) for p in corners((l+1,t+1,r-1,b-1))],SAND,TRIM)

    def unit(self,rect,h):
        l,t,r,b=rect
        self.box(rect,h,h+8,'#d2cbb6','#b4b2a2')
        wall=Facade(self,rect)
        for k in (2,5):
            wall.line(2,h+k,wall.width-2,h+k,'#757c70')

    def rail(self,a,b,z,length=12):
        dx,dy=b[0]-a[0],b[1]-a[1]
        count=max(1,round(max(abs(dx),abs(dy))/length))
        for j in range(count+1):
            x,y=a[0]+dx*j/count,a[1]+dy*j/count
            self.line([(x,y,z),(x,y,z+9)],FRAME,2)
        self.line([(*a,z+9),(*b,z+9)],FRAME,2)
        self.line([(*a,z+10),(*b,z+10)],'#9ba99a')

    def steps(self,rect,height,count,reverse=False):
        l,t,r,b=rect
        for i in range(count):
            near=round(b-(b-t)*i/count)
            far=round(t+(b-t)*i/count)
            self.box((l,far if reverse else t,r,b if reverse else near),
                     height*i/count,height*(i+1)/count,LIGHT,SAND)

    def parked_car(self,x,y,z,heading,paint=None):
        """Use a full-size, stationary frame from the playable car atlas."""
        sheet=Image.open(Path(__file__).resolve().parents[1]/'vehicles/compact_sedan/rolling.png')
        w,h=sheet.width//12,sheet.height//8
        row=(heading+{'Front':0,'Back':4,'Side':2}[self.view])%8
        car=sheet.crop((0,row*h,w,(row+1)*h))
        if paint:
            colors = {ImageColor.getrgb(src):ImageColor.getrgb(dst) for src,dst in paint.items()}
            car.putdata([(*colors.get((r,g,b),(r,g,b)),a) for r,g,b,a in car.getdata()])
        cx,cy=self.project(x,y,z)
        self.layers[-1][1].alpha_composite(car,(cx-w//2,cy-h//2))

    def instance(self,name,scene,x,y):
        a,b=self.project(x,y)
        self.children.append((name,scene,a-ORIGIN[0],b-ORIGIN[1]))

    def merge_disjoint_parts(self, names):
        """One sprite for fixed parts at the same sort position, with individual colliders."""
        indices = [i for i, layer in enumerate(self.layers) if layer[0] in names]
        assert len(indices) == len(names) and indices == list(range(indices[0], indices[-1]+1))
        if all(self.layers[i][2:] == self.layers[indices[0]][2:] for i in indices):
            self.day_batches.append(names)

    def save(self,folder,name,prefix,interior_scene=None, *, inked_layers=()):
        atlas_path='res://buildings/'+folder.name+'/'+prefix+self.view.lower()+'.png'
        header=['[gd_scene format=3]',f'[ext_resource type="Texture2D" path="{atlas_path}" id="art"]']
        nodes=[f'[node name="{name}{self.view}" type="Node2D"]\ntexture_filter = 1\ny_sort_enabled = true\nz_index = 2']
        if interior_scene:
            nodes[0] += f'\nmetadata/interior_scene = "{interior_scene}"'
        tiles=[]
        row=0
        crops = {}
        regions = {}
        merged = {}
        for key,image,depth,z in self.layers:
            if key!='Shade' and key not in inked_layers: ink_silhouette(image,INK)
            crop=image.getbbox()
            if crop:
                crops[key] = crop
        images = {key: image for key,image,_,_ in self.layers}
        for names in self.day_batches:
            # Lit sprites reuse their original subrects of the packed tile.
            # Even a transparent margin must not include another part's ink.
            for a, b in combinations((crops[key] for key in names), 2):
                assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], names
            sheet = images[names[0]].copy()
            for key in names[1:]:
                sheet.alpha_composite(images[key])
            merged[names[0]] = (sheet, names)
        if merged:
            header.append('[ext_resource type="Script" path="res://buildings/lighting/day_facade_batch.gd" id="day_batch"]')
        for key,image,depth,z in self.layers:
            if key not in crops: continue
            l,t,r,b = crops[key]
            assert 0<l<r<image.width and 0<t<b<image.height, (name,key,crops[key])
            if key in merged:
                sheet,names = merged[key]
                x,y,right,bottom = sheet.getbbox()
                tiles.append((row,sheet.crop((x,y,right,bottom))))
                for part in names:
                    left,top,_,_ = crops[part]
                    regions[part] = (left-x,row+top-y)
                members = ', '.join(f'"{part}"' for part in names)
                nodes.append(f'[node name="{key}Batch" type="Sprite2D" parent="."]\nvisible = false\nposition = Vector2(0,{depth})\nz_index = {z}\ncentered = false\noffset = Vector2({x-ORIGIN[0]},{y-ORIGIN[1]-depth})\ntexture = ExtResource("art")\nregion_enabled = true\nregion_rect = Rect2(0,{row},{right-x},{bottom-y})\nscript = ExtResource("day_batch")\nmetadata/day_parts = PackedStringArray({members})')
                row += bottom-y+2
            if key not in regions:
                tiles.append((row,image.crop(crops[key])))
                regions[key] = (0,row)
                row += b-t+2
            x,y = regions[key]
            nodes.append(f'[node name="{key}" type="Sprite2D" parent="."]\nposition = Vector2(0,{depth})\nz_index = {z}\ncentered = false\noffset = Vector2({l-ORIGIN[0]},{t-ORIGIN[1]-depth})\ntexture = ExtResource("art")\nregion_enabled = true\nregion_rect = Rect2({x},{y},{r-l},{b-t})')
        atlas=Image.new('RGBA',(max(im.width for _,im in tiles),row-2))
        for y,im in tiles: atlas.paste(im,(0,y))
        atlas.save(folder/(prefix+self.view.lower()+'.png'))
        for key,path,x,y in self.children:
            header.append(f'[ext_resource type="PackedScene" path="{path}" id="{key}"]')
            nodes.append(f'[node name="{key}" parent="." instance=ExtResource("{key}")]\nposition = Vector2({x},{y})\nz_index = 0')
        nodes.append('[node name="Footprint" type="StaticBody2D" parent="."]')
        for key,rect in self.solids:
            l,t,r,b=self.bounds(rect)
            l,r=l-ORIGIN[0],r-ORIGIN[0]
            t,b=t-ORIGIN[1],b-ORIGIN[1]
            nodes.append(f'[node name="{key}" type="CollisionPolygon2D" parent="Footprint"]\npolygon = PackedVector2Array({l},{t},{r},{t},{r},{b},{l},{b})')
        for key,plan in self.solid_plans:
            points = [(x-ORIGIN[0], y-ORIGIN[1]) for x,y in (self.project(*p) for p in plan)]
            coordinates = ", ".join(f"{x}, {y}" for x,y in points)
            nodes.append(f'[node name="{key}" type="CollisionPolygon2D" parent="Footprint"]\npolygon = PackedVector2Array({coordinates})')
        (folder/f'{name}{self.view}.tscn').write_text('\n\n'.join(header+nodes)+'\n')


class Facade:
    """The camera-facing elevation in horizontal native pixels and world height."""
    def __init__(self,building,rect):
        self.pen=building.pen
        self.x,_,r,self.y=building.bounds(rect)
        self.width=r-self.x

    def point(self,x,h):
        return self.x+round(x),self.y-round(.8*h)

    def rect(self,l,b,r,t,fill,edge=None):
        self.pen.rectangle((*self.point(l,t),*self.point(r,b)),fill,edge)

    def line(self,x,h,r,k,fill,width=1):
        self.pen.line([self.point(x,h),self.point(r,k)],fill,width)

    def poly(self,pts,fill,edge=None):
        self.pen.polygon([self.point(*p) for p in pts],fill,edge)

    def window(self,l,r,b,t,panes=2,fill=GLASS):
        self.rect(l,b,r,t,LIGHT,TRIM)
        self.rect(l+2,b+2,r-2,t-2,fill,FRAME)
        for i in range(panes):
            x=l+2+(r-l-4)*i//panes
            if i: self.line(x,b+2,x,t-2,SAND)
            w=min(8,(r-l-4)//panes-3,int(t-b)-5)
            if w>2: self.line(x+3,b+4,x+3+w,b+4+w,GLINT)

    def door(self,x,w=21,b=1,h=47,glass=True):
        self.rect(x,b,x+w,b+h,CREAM,TRIM)
        self.rect(x+2,b+1,x+w-2,b+h-2,FRAME if glass else '#8e9b8c',INK)
        if glass:
            self.rect(x+3,b+6,x+w-3,b+h-4,GLASS)
            self.line(x+4,b+12,x+9,b+19,GLINT)
        self.line(x+w-6,b+13,x+w-4,b+13,LIGHT)

    def shutter(self,l,r,h,b=1):
        self.rect(l,b,r,b+h,TRIM,INK)
        self.rect(l+2,b+1,r-2,b+h-2,'#aba798')
        for z in range(b+5,b+h-2,5): self.line(l+2,z,r-2,z,'#807e72')

    def awning(self,l,r,h,color):
        self.rect(l,h-3,r,h+4,color,TRIM)
        for x in range(l+2,r-2,12): self.rect(x,h-2,min(x+5,r-1),h+3,LIGHT)


def draw_views(source,name,draw,prefix=""):
    folder=Path(source).resolve().parent
    for view in VIEWS:
        b=Building(view)
        draw(b)
        b.save(folder,name,prefix)
