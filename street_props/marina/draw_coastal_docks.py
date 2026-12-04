"""Paint the three shoreline structures at game resolution and assemble their sorted parts."""
import json
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'coastal'
PLANS = json.loads((ROOT / 'coastal_decks.json').read_text())
WOOD = ('#785f4c', '#a78969', '#c0a382', '#c8ae8c', '#b99a79')
GRAY = ('#62685e', '#8a8c7f', '#aaac99', '#b6b4a0', '#a2a794')
FLOAT = ('#5b6763', '#869491', '#b6b9a9', '#c1c4b3', '#acb4a5')
METAL = '#596761'
LIGHT = '#d8dbc6'


class PierArt:
    def __init__(self, name):
        self.name = name
        self.decks = PLANS[name]
        self.parts = []
        self.hulls = []
        self.begin()

    def begin(self):
        self.img = Image.new('RGBA', (400, 450))
        self.pen = ImageDraw.Draw(self.img)

    def xy(self, x, y):
        return (x+160, y+200)

    def rect(self, a,b,c,d, color, outline=None):
        self.pen.rectangle((self.xy(a,b),self.xy(c,d)), fill=color, outline=outline)

    def line(self, pts, color, width=1):
        self.pen.line([self.xy(x,y) for x,y in pts], fill=color,width=width)

    def poly(self, pts, color, edge=None):
        self.pen.polygon([self.xy(x,y) for x,y in pts], fill=color,outline=edge)

    def oval(self, a,b,c,d, color, edge=None):
        self.pen.ellipse((self.xy(a,b),self.xy(c,d)), fill=color,outline=edge)

    def part(self, key, foot_y=0, z=0):
        bounds = self.img.getbbox()
        l,t,_,_ = bounds
        self.img.crop(bounds).save(OUT / f'{self.name}_{key}.png')
        self.parts.append((key,foot_y,l-160,t-200-foot_y,z))
        self.begin()

    def boards(self, index, palette, vertical, spacing, thickness=5):
        l,t,r,b = self.decks[index]
        dark, edge, base, light, mid = palette
        rng = Random(741+index+spacing)
        self.rect(l,t,r,b+thickness,edge,dark)
        self.rect(l+1,t+1,r-1,b-1,base)
        for s in range((l if vertical else t)+1,(r if vertical else b),spacing):
            end = min(s+spacing-1,(r if vertical else b)-1)
            grain = rng.choice((base,mid,base,light))
            if vertical:
                self.rect(s,t+1,end,b-1,grain)
                self.line([(s,t+1),(s,b-1)],edge)
                self.line([(s+2,t+2),(s+2,t+3)],dark)
                self.line([(s+2,b-3),(s+2,b-3)],edge)
                if rng.random()<.45:
                    y=rng.randint(t+4,b-7)
                    self.line([(s+4,y),(s+4,y+4)],edge)
            else:
                self.rect(l+1,s,r-1,end,grain)
                self.line([(l+1,s),(r-1,s)],edge)
                self.line([(l+3,s+2),(l+4,s+2)],dark)
                self.line([(r-4,s+2),(r-4,s+2)],dark)
                if rng.random()<.55:
                    x=rng.randint(l+5,r-11)
                    self.line([(x,s+3),(x+6,s+3)],edge)
        self.line([(l+1,t),(r-1,t)],light)
        self.line([(l,b),(r,b)],dark)

    def shadow(self):
        for l,t,r,b in self.decks:
            self.rect(l+5,t+8,r+6,b+13,(65,89,84,72))
        self.part('Shade',z=-2)

    def post(self,x,y):
        self.rect(x-3,y-17,x+3,y,'#96795c','#6e5d4d')
        self.rect(x-2,y-15,x-1,y-2,'#c8aa81')
        self.rect(x-4,y-19,x+3,y-15,'#d4b993','#75614c')
        self.hulls.append((x-3,y-2,x+3,y+2))

    def save(self):
        prefix='res://street_props/marina/coastal/'
        scene=['[gd_scene format=3]','']
        for key,*_ in self.parts:
            scene.append(f'[ext_resource type="Texture2D" path="{prefix}{self.name}_{key}.png" id="{key}"]')
        scene += ['',f'[node name="{self.name}" type="StaticBody2D"]','texture_filter = 1','y_sort_enabled = true','z_index = 2']
        for key,y,x,offset,z in self.parts:
            scene += ['', f'[node name="{key}" type="Sprite2D" parent="."]',
                      f'position = Vector2(0, {y})',f'z_index = {z}', 'centered = false',
                      f'offset = Vector2({x}, {offset})',f'texture = ExtResource("{key}")']
        for i,(l,t,r,b) in enumerate(self.hulls):
            scene += ['',f'[node name="Foot{i+1}" type="CollisionPolygon2D" parent="."]',
                      f'polygon = PackedVector2Array({l}, {t}, {r}, {t}, {r}, {b}, {l}, {b})']
        (OUT/(self.name+'.tscn')).write_text('\n'.join(scene)+'\n')


def angling_pier():
    a=PierArt('AnglingPier')
    a.shadow()
    for x,y in [(20,16),(85,16),(136,63),(185,63)]:
        a.rect(x-3,y,x+3,y+12,'#836e58','#675b4b')
    a.boards(0,WOOD,True,9)
    a.boards(1,WOOD,False,7)
    a.part('Deck',z=-1)
    for key,y in [('BackRail',-56),('FrontRail',60)]:
        ends=[(135,158),(173,186)] if y>0 else [(135,186)]
        for l,r in ends:
            a.rect(l,y-14,r,y-12,'#ccb08a','#876d53')
            a.rect(l,y-9,r,y-8,'#9c805f')
            a.hulls.append((l,y-1,r,y+1))
            a.post(l,y)
            a.post(r,y)
        if y < 0:
            a.oval(151,y-17,166,y-2,'#b66c4d','#805d49')
            a.oval(155,y-13,162,y-6,None,'#8a654c')
            a.oval(156,y-12,161,y-7,(0,0,0,0))
            a.line([(153,y-14),(155,y-12)],'#f1dfb7',2)
            a.line([(163,y-6),(165,y-4)],'#f1dfb7',2)
        a.part(key,y)
    # Rod tips and guides are visible against the water beyond the outer rail.
    a.rect(175,15,187,20,'#ad885f','#766047')
    for x,tilt in [(176,3),(180,7),(184,10)]:
        a.line([(x,15),(x+1,1),(x+tilt,-15)],'#4e625e')
        a.line([(x+1,9),(x+2,5)],'#9d9478',2)
        a.oval(x-2,10,x+1,13,'#7f8c81','#546962')
    a.rect(175,16,187,17,'#cfac7c')
    a.hulls.append((175,14,187,20))
    a.part('RodRack',20)
    a.rect(169,29,183,37,'#76958a','#526e64')
    a.rect(168,28,184,31,'#a9c2a6','#627e6f')
    a.rect(175,30,177,32,'#d4c29d')
    a.hulls.append((169,30,183,37))
    a.part('BaitBox',37)
    for x in (161,170):
        a.line([(x,67),(x,56),(x+1,54),(x+3,54),(x+4,57),(x+4,71)],METAL,2)
        a.line([(x+1,55),(x+3,55)],LIGHT)
    for y in (63,68):
        a.rect(165,y,174,y+1,'#a1b4a8',METAL)
    a.part('SwimLadder',64)
    a.save()


def net_wharf():
    a=PierArt('NetWharf')
    a.shadow()
    for x in (-114,-74,-37):
        a.rect(x,-97,x+6,-85,'#786e59','#5d5e50')
    a.boards(1,GRAY,True,10,7)
    a.boards(0,WOOD,False,7,5)
    a.img.crop(a.img.getbbox()).save(OUT / "NetWharf_BareDeck.png")
    for x in (-99,-50):
        a.oval(x-8,-98,x+8,-83,'#515755','#494b48')
        a.oval(x-4,-95,x+4,-87,'#827e6c','#3e4947')
        a.line([(x-4,-99),(x-2,-93)],'#c4ad85',2)
    a.part('Deck',z=-1)
    for x in (-115,15):
        a.oval(x-5,-145,x+5,-141,'#94735d','#645e52')
        a.rect(x-3,-152,x+3,-143,'#af7355','#715d4d')
        a.oval(x-5,-155,x+5,-150,'#d08e63','#785e4f')
        a.hulls.append((x-4,-145,x+4,-141))
    a.part('Bollards',-142)
    a.rect(-108,-133,-71,-125,'#9b8a6e','#615f52')
    a.rect(-102,-147,-78,-131,'#70826b','#485c53')
    for x in range(-101,-79,5):
        a.line([(x,-146),(x+4,-140),(x,-134)],'#a8ae86')
        a.line([(x,-146),(x-3,-141),(x,-134)],'#899878')
    for x in (-105,-77):
        a.oval(x-3,-150,x+4,-129,'#b49971','#73644f')
        a.rect(x,-135,x+3,-126,'#907456','#615e4f')
    a.line([(-72,-139),(-68,-139),(-66,-146),(-61,-146)],METAL,2)
    a.rect(-63,-147,-59,-145,'#c0b197')
    a.hulls.append((-108,-133,-71,-125))
    a.part('NetWinch',-125)
    a.save()


def paddle_float():
    a=PierArt('PaddleFloat')
    a.shadow()
    for i in (0,1,2,3):
        a.boards(i,WOOD if i==0 else FLOAT,False,7,4)
    # White rubbing strips follow the water-facing edges and the open launch well.
    for x in (-37,-1,37,74):
        start=69 if x in (-37,74) else 102
        a.rect(x,start,x+1,152,'#e4ddc4')
    for l,r,y in [(-37,0,152),(37,75,152),(0,37,100)]:
        a.rect(l,y,r,y+2,'#d4d5bd')
        a.rect(l+2,y+3,r-2,y+6,'#536d69','#4b625e')
    a.rect(-18,62,18,68,'#b1b4a5',METAL)
    for x in (-15,15):
        a.rect(x,63,x+1,64,'#64786f')
    for x in (-26,61):
        a.rect(x,141,x+5,143,METAL)
        a.rect(x-2,140,x+7,141,'#98a599',METAL)
    a.part('Deck',z=-1)
    for x in (-17,17):
        # The inland end stays flush so people can cross along the beach.
        for y in (23,52):
            a.line([(x,y),(x,y-12)],METAL,2)
            a.hulls.append((x-1,y-2,x+1,y+2))
        a.line([(x,10),(x,39)],METAL,3)
        a.line([(x-1,11),(x-1,38)],LIGHT)
        a.part('WestRail' if x<0 else 'EastRail',52)
    a.poly([(17,103),(22,108),(26,121),(26,139),(22,154),(18,163),
            (14,157),(10,142),(9,123),(12,112)],'#c48348','#715e47')
    a.poly([(17,106),(21,113),(24,126),(24,140),(18,158),(13,140),(12,124)],'#e4ad56')
    a.oval(13,121,23,143,'#576a63','#8f653d')
    a.oval(15,125,21,136,'#373f40')
    a.line([(11,116),(21,113),(13,111)],'#83674b')
    a.line([(4,142),(33,126)],METAL,2)
    a.poly([(1,143),(6,138),(10,137),(9,141),(4,145)],'#c9af75','#897b60')
    a.poly([(28,126),(33,122),(37,122),(35,126),(30,130)],'#d6bf86','#897b60')
    a.part('Kayak',145)
    a.save()


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    angling_pier()
    net_wharf()
    paddle_float()
