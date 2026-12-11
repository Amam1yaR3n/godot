"""Build one Cove Savings branch at a time with the existing bank furnishing kit."""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "bay_exchange/interior"))
from build_exchange import prop, room

# South entrances and vaults are specified in 32 px floor tiles. Furniture uses
# native pixel foot positions measured from the northwest corner of each room.
PLANS = {
    "bluff": dict(name="BluffSavings", grid=(12, 9), entry=5, vault=(0, 4, 3, 2),
                  counters=[286], service=286, line=113, safes=[(166, 39)],
                  racks=[(60, 26)], atm=(349, 194), guard=(161, 169), client=(83, 187)),
    "meadow": dict(name="CoveSavings", grid=(15, 9), entry=6, vault=(11, 15, 4, 13),
                   counters=[82, 210], service=210, line=115, safes=[(305, 40)],
                   racks=[(417, 35)], atm=(451, 217), guard=(314, 190), client=(76, 250)),
    "highway": dict(name="HighwaySavings", grid=(17, 8), entry=7, vault=(0, 5, 3, 3),
                    counters=[426], service=426, line=108, safes=[(195, 40), (251, 40)],
                    racks=[(43, 29), (114, 29)], atm=(500, 183), guard=(337, 70), client=(289, 154)),
}


def plan_walls(p):
    w,h = p["grid"]
    left,right,depth,door = p["vault"]
    e = p["entry"]
    runs = [("NorthWest",0,left,0,False), ("NorthVault",left,right,0,True),
            ("NorthEast",right,w,0,False), ("VaultLintelW",left,door-1,depth,True),
            ("VaultLintelE",door+1,right,depth,True), ("SouthWest",0,e,h,False),
            ("SouthEast",e+3,w,h,False)]
    room.HORIZONTAL = [run for run in runs if run[2] > run[1]]
    room.VERTICAL = [("VaultWest",left,0,depth,True), ("VaultEast",right,0,depth,True),
                     ("WestSide",0,depth if left == 0 else 0,h,False),
                     ("EastSide",w,depth if right == w else 0,h,False)]
    atlas = room.HALL_ATLAS.copy()
    for width in room.hall_atlas_offsets():
        room.HALL_ATLAS[width] = atlas[min((k for k in atlas if k >= width), default=max(atlas))]


def shell(p):
    w, h = p["grid"]
    left, right, depth, door = p["vault"]
    e = p["entry"]
    # Lay disjoint floors from the back wall up to the public lobby.
    room.repeated("PublicFloor", "floor_public", 0, h*32, w*32, (h-depth)*32, -4)
    room.repeated("VaultFloor", "floor_vault", left*32, depth*32, (right-left)*32, depth*32, -4)
    for name, a, b in (("WestOffice", 0, left), ("EastOffice", right, w)):
        if a < b:
            room.repeated(name, "floor_staff", a*32, depth*32, (b-a)*32, depth*32, -4)
    for wall in room.HORIZONTAL:
        room.hwall(*wall)
    for wall in room.VERTICAL:
        room.vwall(*wall)
    entry_x = e*32+48
    prop("EntryLeaves","entry_leaves",entry_x,h*32+3,-44,-54,extra="hframes = 7")
    prop("EntryTrim","entry_trim",entry_x,h*32+3,-50,-62)
    room.solid("ExitStop",e*32,h*32+6,96,6)
    prop("VaultTrim","vault_trim",door*32,depth*32+3,-41,-77)
    prop("VaultLeaf","vault_leaf",door*32,depth*32+3,-41,-77,extra="hframes = 9")
    room.solid("VaultDoor",(door-1)*32,depth*32-14,64,17)


def cases_and_windows(p):
    for i,(x,y) in enumerate(p["safes"], 1):
        name = f"Safe{i}"
        if p["name"] == "BluffSavings":
            prop(name,"safe",x,y,-21,-39,extra="hframes = 3")
            room.solid(name,x-18,y-11,36,11)
        else:
            room.sprite(name,room.texture("safe"),x,y,-32,-50,extra="hframes = 3")
            room.solid(name,x-23,y-12,46,12)
    for i,(x,y) in enumerate(p["racks"], 1):
        name = f"CashShelf{i}"
        prop(name,"rack",x,y,-27,-40)
        room.solid(name,x-25,y-11,50,11)
        for n,(dx,dy) in enumerate(((-13,-6),(11,-6),(-13,-28),(11,-28))):
            room.sprite(f"Notes{n}",room.texture("vault_cash_bundle"),dx,dy,-9,-13,"Room/"+name)
    y = p["line"]
    for i,x in enumerate(p["counters"], 1):
        name = f"Counter{i}"
        room.sprite(name,room.texture("counter"),x,y,-64,-34,extra="metadata/shadow_depth = 19")
        room.sprite("Terminal",room.texture("terminal"),-27,-33,-15,-26,"Room/"+name)
        prop("Slips","slips",33,-32,-14,-12,"Room/"+name)
        room.sprite("Glass",room.texture("counter_glass"),0,-31,-64,-30,"Room/"+name)
        room.chair(f"TellerSeat{i}",x,y-49)
    x0, x1 = p["counters"][0]-64, p["counters"][-1]+64
    room.solid("TellerLine",x0,y-19,x1-x0,19)
    for name,x in (("WestEnd",x0),("EastEnd",x1-8)):
        room.sprite(name,room.texture("counter_end"),x,y,0,-35)
    room.fixture("LobbyATM","atm",*p["atm"],50,74,(44,16))


def forms_table(x,y):
    room.shop_prop("WritingTable","furniture/DisplayTable",x,y)
    room.sprite("Forms",room.texture("forms"),0,0,-15,-11,"Room/WritingTable/Top")


def files(name,x,y):
    room.shop_prop(name,"furniture/DrawerCabinet",x,y)
    room.instance("Ledgers",room.FITTINGS+"goods/BookStack.tscn",-5,0,parent="Room/"+name+"/Top")


def furnish(branch):
    if branch == "bluff":
        room.border("ReadingBand",15,151,116,109)
        room.shop_prop("MagazineRack","furniture/MagazineRack",29,153)
        forms_table(82,170)
        room.shop_prop("WaitingBench","counter/WaitingBench",67,239)
        files("DayBooks",226,28)
        room.shop_prop("LobbyPalm","walls/FloorPlant",349,248)
    elif branch == "meadow":
        room.border("ConsultationBand",17,167,148,101)
        room.chair("AdviserSeat",92,200)
        room.fixture("AdviserDesk","desk",88,229,108,51,(101,20))
        room.sprite("Forms",room.texture("forms"),16,-38,-15,-11,"Room/AdviserDesk")
        room.fixture("ClientChair","chair_back",115,252,26,33,(23,10))
        room.instance("Succulent",room.FITTINGS+"walls/CounterPlant.tscn",-35,-40,parent="Room/AdviserDesk")
        room.shop_prop("WaitingBench","counter/WaitingBench",347,220)
        room.shop_prop("Periodicals","furniture/MagazineRack",385,218)
        room.shop_prop("OfficePalm","walls/FloorPlant",24,178)
        files("Archives",54,26)
        files("Deposits",108,26)
    else:
        room.border("WaitingBand",19,152,211,77)
        room.shop_prop("WaitingBenchA","counter/WaitingBench",83,200)
        room.shop_prop("WaitingBenchB","counter/WaitingBench",177,200)
        room.shop_prop("Periodicals","furniture/MagazineRack",30,200)
        forms_table(287,138)
        room.shop_prop("PaperBin","counter/Wastebasket",324,140)
        files("CashOfficeFiles",307,28)
        room.shop_prop("LobbyPalm","walls/FloorPlant",511,226)


def occupants(p):
    layer = "z_index = 0\ncollision_layer = 268435456\ncollision_mask = 268435456"
    room.instance("BankGuard","res://characters/security/BankGuard.tscn",*p["guard"],layer+"\ngrade = 1")
    clerk = layer+"\nscale = Vector2(0.5,0.5)"
    for key in ("front","back","side","hand","walk"):
        clerk += f'\n{key}_texture = '+room.resource(f"res://characters/bank_clerk/{key}.png","Texture2D")
    clerk += '\nbody_offset = Vector2(-48,-88)\nfront_hand_offset = Vector2(26,-18)\nside_hand_offset = Vector2(0,-18)'
    room.instance("Clerk","res://characters/CharacterRig.tscn",p["service"],p["line"]-36,clerk)
    room.node("Combat",'type="Node"',"Room/Clerk","script = "+room.resource("res://characters/npc_combat.gd","Script"))
    room.instance("Customer","res://characters/market_regular/MarketRegular.tscn",*p["client"],layer+"\nfacing = 1")
    room.instance("Player","res://characters/polo_man/PoloMan.tscn",p["entry"]*32+48,p["grid"][1]*32-43,
                  "z_index = 0\ncollision_layer = 0\ncollision_mask = 268435456\nfacing = 1")
    room.instance("OcclusionReveal","res://characters/OcclusionReveal.tscn",0,0,parent="Room/Player")


def write(branch):
    p = PLANS[branch]
    folder = HERE/branch
    folder.mkdir(exist_ok=True)
    w,h = p["grid"]
    x,y = p["service"],p["line"]
    # Mount all four fittings on the staff wall, with the beacon near the staff aisle.
    wall = "NorthWest" if branch == "meadow" else "NorthEast"
    plan_walls(p)
    north = next(run for run in room.HORIZONTAL if run[0] == wall)
    spans = list(room.horizontal_spans(*north[1:]))
    def on_wall(x):
        start = next(a for a, width in spans if a <= x < a+width)
        return "Room/"+wall+str(start), x-start
    alarm_x = {"bluff":196,"meadow":266,"highway":359}[branch]
    camera_x = w*32-22 if branch != "meadow" else 24
    alarm_parent, alarm_dx = on_wall(alarm_x)
    camera_parent, camera_dx = on_wall(camera_x)
    paths = ", ".join(f'NodePath("Room/CashShelf{i+1}")' for i in range(len(p["racks"])))
    root = (f'layer = 1\nprocess_mode = 1\nscript = '+room.resource(room.BASE+"branch_interior.gd","Script")+
            f'\nsingle_entrance = &"CoveEntrance"\nroom_size = Vector2({w*32},{h*32})\n'
            f'exit_point = Vector2({p["entry"]*32+48},{h*32-5})\ncustomer_spot = Vector2({x-42},{y+25})\n'
            f'register_area = Rect2({x-32},{y+2},64,31)\nrack_paths = Array[NodePath]([{paths}])\n'
            f'camera_path = NodePath("{camera_parent}/Camera")\nalarm_path = NodePath("{alarm_parent}/Alarm")')
    room.node(p["name"]+"Interior",'type="CanvasLayer"',None,root)
    room.node("Backdrop",'type="Polygon2D"',".","z_index = -5\ncolor = Color(0.19,0.22,0.20,1)\npolygon = "+room.points(room.rectangle(-16384,-16384,32768,32768)))
    room.node("Room",'type="Node2D"',".","texture_filter = 1\ny_sort_enabled = true")
    shell(p)
    cases_and_windows(p)
    furnish(branch)
    # Keep the clock and noticeboard over the counter, apart from the camera and beacon.
    room.sprite("Alarm",room.texture("alarm"),alarm_dx,-31,-12,-12,alarm_parent,"hframes = 3")
    room.node("Sound",'type="AudioStreamPlayer"',alarm_parent+"/Alarm","stream = "+room.resource("res://vehicles/sheriff_cruiser/siren.ogg","AudioStreamOggVorbis")+"\nvolume_db = -15")
    room.instance("Camera",room.FITTINGS+"walls/SecurityCamera.tscn",camera_dx,-17,parent=camera_parent)
    for name,key,dx in (("Clock","WallClock",24),("Notice","Noticeboard",-23)):
        parent, local_x = on_wall(x+dx)
        room.instance(name,room.FITTINGS+"walls/"+key+".tscn",local_x,-19,parent=parent)
    shadow = folder/"fitting_shadows.png"
    if shadow.exists():
        room.sprite("FittingShadows",room.resource(f"res://buildings/cove_savings/interior/{branch}/fitting_shadows.png","Texture2D"),0,0,extra="z_index = -2")
    room.node("Solids",'type="StaticBody2D"',"Room","collision_layer = 268435456\ncollision_mask = 0")
    for name,vertices in room.solids:
        attrs = "polygon = "+room.points(vertices)
        if name in room.wall_heights:
            attrs += f"\nmetadata/shadow_height = {room.wall_heights[name]}"
        room.node(name,'type="CollisionPolygon2D"',"Room/Solids",attrs)
    occupants(p)
    header = ['[gd_scene format=3]']+[f'[ext_resource type="{kind}" path="{path}" id="{key}"]'
                for path,(kind,key) in room.resources.items()]
    (folder/(p["name"]+"Interior.tscn")).write_text("\n".join(header)+"\n\n"+"\n\n".join(room.nodes)+"\n")


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("branch", choices=PLANS)
    write(args.parse_args().branch)
