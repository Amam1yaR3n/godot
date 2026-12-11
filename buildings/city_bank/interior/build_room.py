"""Place reusable fixtures from the 34 x 16 City Bank floor plan (32 px/grid)."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "res://buildings/city_bank/interior/"
FITTINGS = "res://buildings/shop_fittings/"
resources = {}
nodes = []
solids = []
wall_heights = {}


def resource(path, kind):
    if path not in resources:
        resources[path] = (kind, "r" + str(len(resources) + 1))
    return 'ExtResource("%s")' % resources[path][1]


def texture(name):
    return resource(BASE + name + ".png", "Texture2D")


def vec(x, y):
    return f"Vector2({x:g}, {y:g})"


def node(name, kind, parent, properties):
    parent = f' parent="{parent}"' if parent else ''
    nodes.append(f'[node name="{name}" {kind}{parent}]\n' + properties.strip())


def instance(name, path, x, y, extra="", parent="Room"):
    node(name, f'instance={resource(path,"PackedScene")}', parent, f'position = {vec(x,y)}\n' + extra)


def sprite(name, tex, x, y, ox=0, oy=0, parent="Room", extra=""):
    node(name, 'type="Sprite2D"', parent, f'position = {vec(x,y)}\ncentered = false\n'
         f'offset = {vec(ox,oy)}\ntexture = {tex}\n' + extra)


def repeated(name, key, x, baseline, width, height, depth=0, uv_x=0):
    # These surfaces are opaque rectangles. Polygon geometry also gives the
    # character reveal system their full footprint beyond the first texture repeat.
    shape = points(rectangle(0,-height,width,height))
    uv = points(rectangle(uv_x,0,width,height))
    node(name,'type="Polygon2D"',"Room",f'position = {vec(x,baseline)}\nz_index = {depth}\n'
         f'texture = {texture(key)}\ntexture_repeat = 2\npolygon = {shape}\nuv = {uv}')



def points(vertices):
    return 'PackedVector2Array(' + ', '.join(f'{p:g}' for pair in vertices for p in pair) + ')'


def rectangle(x, y, w, h):
    return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]


def solid(name, x, y, w, h):
    solids.append((name,rectangle(x,y,w,h)))


def inlay(name, x, y, w, h, color):
    node(name, 'type="Polygon2D"', "Room", f'z_index = -3\ncolor = Color({color})\npolygon = '+points(rectangle(x,y,w,h)))


def border(name, x, y, w, h):
    # Flush stone bands divide waiting areas without adding obstacles.
    for inset, thickness, color in ((0,3,"0.53, 0.55, 0.47, 1"),(7,2,"0.70, 0.61, 0.45, 1")):
        for i,(a,b,c,d) in enumerate(((x+inset,y+inset,w-2*inset,thickness),
                                      (x+inset,y+h-inset-thickness,w-2*inset,thickness),
                                      (x+inset,y+inset+thickness,thickness,h-2*inset-2*thickness),
                                      (x+w-inset-thickness,y+inset+thickness,thickness,h-2*inset-2*thickness))):
            inlay(f"{name}{inset}_{i}",a,b,c,d,color)


def ground():
    # Disjoint rectangles keep the large y-sorted public floor from covering
    # the smaller materials and paint each floor pixel only once.
    repeated("LobbyFloor","floor_public",0,512,1088,224,-4)
    repeated("WestPublicFloor","floor_public",0,288,160,64,-4)
    repeated("EastPublicFloor","floor_public",928,288,160,96,-4)
    repeated("OfficeFloor","floor_staff",0,160,288,160,-4)
    repeated("VaultFloor","floor_vault",288,160,320,160,-4)
    repeated("SafeFloor","floor_staff",608,160,480,160,-4)
    repeated("StaffFloor","floor_staff",0,192,1088,32,-4)
    repeated("OfficePassage","floor_staff",0,224,160,32,-4)
    repeated("TellerFloor","floor_staff",160,288,768,96,-4)
    border("LobbyBand",242,303,816,182)
    border("VaultBand",304,15,288,130)


# Endpoints are grid coordinates. The artwork and the physical walls use
# the same graph; only the visible strips are cut back at a junction.
HORIZONTAL = (
    ("NorthOffice",0,9,0,False),("NorthVault",9,19,0,True),("NorthStaff",19,34,0,False),
    ("OfficeWest",0,4,5,False),("OfficeEast",6,9,5,False),
    ("VaultWest",9,12,5,True),("VaultEast",16,19,5,True),
    ("WestStaff",0,5,7,False),("EastStaff",29,34,6,False),("MeetingNorth",0,7,10,False),
    ("SouthWest",0,12,16,False),("SouthCenter",15,18,16,False),("SouthEast",21,34,16,False)
)
VERTICAL = (
    ("WestSide",0,0,16,False),("EastSide",34,0,16,False),
    ("VaultSideWest",9,0,5,True),("VaultSideEast",19,0,5,True),
    ("TellerWest",5,7,9,False),("TellerEast",29,6,7,False),
    ("MeetingSideUpper",7,10,12,False),("MeetingSideLower",7,14,16,False),
)


def section(strong):
    # Texture key, plan width, full projected height, visible cap depth.
    return ("strong",18,66,17) if strong else ("hall",10,53,9)


def junction(name, left, y, strong, mask):
    style, width, height, depth = section(strong)
    baseline = y*32+3
    visible = depth if mask & 4 else height
    sprite(name, texture("junction_"+style), left, baseline, 0, -height,
           extra=f"region_enabled = true\nregion_rect = Rect2({mask%4*width}, {mask//4*height}, {width}, {visible})")


def side_at(x, y):
    return next((wall for wall in VERTICAL if wall[1] == x and wall[2] <= y <= wall[3]), None)


def horizontal_spans(x1, x2, y, strong):
    # Split at crossings as well as ends so a T-junction owns the full wall cap.
    cuts = sorted({x1, x2} | {x for _,x,a,b,_ in VERTICAL if x1 < x < x2 and a <= y <= b})
    for west,east in zip(cuts,cuts[1:]):
        left_side, right_side = side_at(west,y), side_at(east,y)
        width = section(strong)[1]
        left = west*32 + (section(left_side[4])[1]//2 if left_side else width)
        right = east*32 - (section(right_side[4])[1]//2 if right_side else width)
        length = right-left
        pieces = (length+191)//192
        for i in range(pieces):
            start = left+i*length//pieces
            stop = left+(i+1)*length//pieces
            yield start,stop-start


def hall_atlas_offsets():
    widths = {width for _,a,b,y,strong in HORIZONTAL if not strong
              for _,width in horizontal_spans(a,b,y,strong)}
    offsets = {}
    cursor = 0
    for width in sorted(widths):
        offsets[width] = cursor
        cursor += width
    return offsets


HALL_ATLAS = hall_atlas_offsets()


def hwall(name, x1, x2, y, strong):
    style, width, height, cap_depth = section(strong)
    wall_heights[name] = height-cap_depth
    for x, suffix, mask in ((x1,"LeftEnd",2),(x2,"RightEnd",8)):
        if not side_at(x,y):
            left = x*32 if x == x1 else x*32-width
            junction(name+suffix,left,y,strong,mask)
    for start,length in horizontal_spans(x1,x2,y,strong):
        repeated(f"{name}{start}","wall_"+style,start,y*32+3,length,height,
                 uv_x=0 if strong else HALL_ATLAS[length])
    depth = 17 if strong or y == 16 else 10
    solid(name,x1*32,y*32+3-depth,(x2-x1)*32,depth)


def vwall(name, x, y1, y2, strong):
    style,width,height,depth = section(strong)
    wall_heights[name] = height-depth
    left = x*32-width//2
    branches = {y1:0, y2:0}
    for _, west, east, y, other_strong in HORIZONTAL:
        if y1 <= y <= y2 and west <= x <= east:
            # A taller vault wall keeps its exposed edge above the lower stonework.
            branches.setdefault(y,0)
            if other_strong == strong:
                branches[y] |= (2 if x < east else 0) | (8 if x > west else 0)
    stops = sorted(branches)
    for i,y in enumerate(stops):
        mask = branches[y] | (1 if y > y1 else 0) | (4 if y < y2 else 0)
        junction(f"{name}Joint{y}",left,y,strong,mask)
        if y == y2:
            break
        start = y*32+3-height+depth
        end = stops[i+1]*32+3-height
        for cut in range(start,end,192):
            length = min(192,end-cut)
            repeated(f"{name}Side{cut}","side_"+style,left,cut+length,width,length)
    solid(name,left,y1*32,width,(y2-y1)*32)


def shell():
    for wall in HORIZONTAL:
        hwall(*wall)
    for wall in VERTICAL:
        vwall(*wall)
    for side,x in (("West",432),("East",624)):
        sprite(side+"Leaf",texture("entry_leaf"),x,515,-51,-84,extra="hframes = 7")
        sprite(side+"Trim",texture("entry_frame"),x,515,-51,-84,extra="metadata/shadow_depth = 2")
        sprite(side+"LeafShadow",texture("entry_shadow"),x,515,-51,-23,extra="hframes = 7\nz_index = -2")
        solid(side+"ExitStop",x-48,517,96,6)
    sprite("LockedVaultDoor",texture("vault_door"),448,163,-73,-99)
    solid("VaultLeftJamb",384,146,14,17)
    solid("VaultRightJamb",498,146,14,17)
    solid("LockedVaultDoor",398,146,100,17)


def shop_prop(name, key, x, y):
    instance(name,FITTINGS+key+".tscn",x,y)


def chair(name,x,y):
    shop_prop(name,"counter/WaitingChair",x,y)


def fixture(name, key, x, y, w, h, footprint):
    sprite(name,texture(key),x,y,-w//2,-h)
    fw,fh=footprint
    solid(name,x-fw/2,y-fh,fw,fh)


def furniture():
    for i,(x,y) in enumerate(((46,25),(105,25),(167,25),(48,451))):
        shop_prop(f"Files{i}","furniture/DrawerCabinet",x,y)
    for i,(x,y) in enumerate(((75,100),(212,100),(763,126),(964,126))):
        chair(f"DeskSeat{i}",x,y-26)
        fixture(f"Desk{i}","desk",x,y,108,51,(101,20))
    safe_texture = texture("safe")
    for i,x in enumerate((653,729,805,881,957,1033)):
        sprite(f"Safe{i+1}",safe_texture,x,44,-32,-50,extra="hframes = 3")
        solid(f"Safe{i+1}",x-23,32,46,12)
    for i,x in enumerate((956,1010,1064)):
        fixture(f"ATM{i+1}","atm",x,237,50,74,(44,16))
    for i,(x,y) in enumerate(((43,282),(118,282),(504,346),(568,346))):
        if i<2:
            chair(f"WritingSeat{i}",x,y-24)
        shop_prop(f"WritingDesk{i}","furniture/DisplayTable",x,y)
        sprite("Forms",texture("forms"),0,0,-15,-11,parent=f"Room/WritingDesk{i}/Top")
    for row,y in enumerate((389,434)):
        for wing,x in enumerate((350,730)):
            for section in range(3):
                shop_prop(f"Bench{row}_{wing}_{section}","counter/WaitingBench",x+(section-1)*48,y)
    for i,x in enumerate((82,138)):
        chair(f"MeetingFarSeat{i}",x,360)
    fixture("MeetingTable","meeting",110,402,149,60,(135,31))
    for i,x in enumerate((82,138)):
        fixture(f"MeetingNearSeat{i}","chair_back",x,425,26,33,(23,10))


def tellers():
    start, end, y = 160, 928, 288
    for i,cx in enumerate(range(start+64,end,128)):
        sprite(f"Counter{i+1}",texture("counter"),cx,y,-64,-34,extra="metadata/shadow_depth = 19")
        sprite("Terminal",texture("terminal"),-23,-33,-15,-26,parent=f"Room/Counter{i+1}")
        sprite("Glass",texture("counter_glass"),0,-31,-64,-30,parent=f"Room/Counter{i+1}")
        chair(f"TellerSeat{i+1}",cx,y-40)
    for side,x in (("West",start),("East",end-8)):
        sprite(side+"CounterEnd",texture("counter_end"),x,y,0,-35)
    solid("TellerLine",start,y-19,end-start,19)


def occupants():
    for index,(x,y) in enumerate(((461, 405), (848, 346), (333, 175)),1):
        instance(f"BankGuard{index}","res://characters/security/BankGuard.tscn",x,y,
                 "grade = 2\nz_index = 0\ncollision_layer = 268435456\ncollision_mask = 268435456")

    extra='z_index = 0\nscale = Vector2(0.5,0.5)\ncollision_layer = 268435456\ncollision_mask = 268435456'
    for key in ("front","back","side","hand","walk"):
        extra+=f'\n{key}_texture = '+resource(f"res://characters/bank_clerk/{key}.png","Texture2D")
    extra+='\nbody_offset = Vector2(-48,-88)\nfront_hand_offset = Vector2(26,-18)\nside_hand_offset = Vector2(0,-18)'
    instance("Clerk","res://characters/CharacterRig.tscn",480,251,extra)
    node("Combat",'type="Node"',"Room/Clerk","script = "+resource("res://characters/npc_combat.gd","Script"))
    for name, scene, x, y, facing in (
        ("CounterCustomer","market_regular/MarketRegular",490,293,1),
        ("WritingCustomer","tailor/Tailor",568,367,1),
        ("ATMCustomer","retired_teacher/RetiredTeacher",1010,258,1),
    ):
        instance(name,"res://characters/"+scene+".tscn",x,y,
                 f"z_index = 0\nfacing = {facing}\ncollision_layer = 268435456\ncollision_mask = 268435456")
    instance("Player","res://characters/polo_man/PoloMan.tscn",432,467,
             "z_index = 0\ncollision_layer = 0\ncollision_mask = 268435456\nfacing = 1")
    instance("OcclusionReveal","res://characters/OcclusionReveal.tscn",0,0,parent="Room/Player")


def write():
    script=resource(BASE+"bank_interior.gd","Script")
    node("CityBankInterior",'type="CanvasLayer"',None,'layer = 1\nprocess_mode = 1\nscript = '+script+'\nrobbery_stars = 4\ncustomer_spot = Vector2(536, 368)')
    node("Backdrop",'type="Polygon2D"',".",'z_index = -5\ncolor = Color(0.22,0.23,0.21,1)\npolygon = '+points(rectangle(-16384,-16384,32768,32768)))
    node("Room",'type="Node2D"',".","texture_filter = 1\ny_sort_enabled = true")
    ground()
    shell()
    furniture()
    tellers()
    sprite("FittingShadows",texture("fitting_shadows"),0,0,extra="z_index = -2")
    node("Solids",'type="StaticBody2D"',"Room","collision_layer = 268435456\ncollision_mask = 0")
    for name,p in solids:
        properties = "polygon = "+points(p)
        if name in wall_heights:
            properties += f"\nmetadata/shadow_height = {wall_heights[name]}"
        node(name,'type="CollisionPolygon2D"',"Room/Solids",properties)
    sprite("Alarm",texture("alarm"),43,-33,-12,-12,parent="Room/VaultEast530",extra="hframes = 3")
    node("Sound",'type="AudioStreamPlayer"',"Room/VaultEast530/Alarm",
         "stream = "+resource("res://vehicles/sheriff_cruiser/siren.ogg","AudioStreamOggVorbis")+'\nvolume_db = -15')
    instance("Camera",FITTINGS+"walls/SecurityCamera.tscn",22,-18,parent="Room/VaultWest297")
    occupants()
    header = ['[gd_scene format=3]']+[f'[ext_resource type="{kind}" path="{path}" id="{key}"]' for path,(kind,key) in resources.items()]
    (HERE/"CityBankInterior.tscn").write_text("\n".join(header)+"\n\n"+"\n\n".join(nodes)+"\n")


if __name__ == "__main__":
    write()
