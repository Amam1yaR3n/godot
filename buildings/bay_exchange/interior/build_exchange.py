"""Assemble the 20 x 11 branch with the bank's existing stone wall and floor modules."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCAL = "res://buildings/bay_exchange/interior/"
ALARM_WALL = "Room/CountingSouth421"
ALARM_PATH = ALARM_WALL + "/Alarm"
CITY = HERE.parents[1] / "city_bank/interior"
sys.path.insert(0, str(CITY))
import build_room as room


def prop(name, key, x, y, ox=0, oy=0, parent="Room", extra=""):
    tex = room.resource(LOCAL + key + ".png", "Texture2D")
    room.sprite(name, tex, x, y, ox, oy, parent, extra)


def shell():
    room.repeated("PublicFloor", "floor_public", 0, 352, 640, 128, -4)
    room.repeated("TellerFloor", "floor_public", 0, 224, 416, 224, -4)
    room.repeated("SafeFloor", "floor_staff", 416, 128, 96, 128, -4)
    room.repeated("VaultFloor", "floor_vault", 512, 128, 128, 128, -4)
    room.repeated("CountingFloor", "floor_staff", 416, 224, 224, 96, -4)
    room.border("LobbyBand", 89, 153, 301, 160)
    hall_atlas = room.HALL_ATLAS.copy()
    room.HORIZONTAL = (
        ("LobbyNorth",0,13,0,False), ("CountingNorth",13,16,0,False),
        ("VaultNorth",16,20,0,True), ("VaultFrontWest",16,17,4,True),
        ("VaultFrontEast",19,20,4,True), ("CountingSouth",13,20,7,False),
        ("SouthWest",0,8,11,False), ("SouthEast",11,20,11,False),
    )
    room.VERTICAL = (
        ("WestWall",0,0,11,False), ("BackOfficeWest",13,0,4,False),
        ("BackOfficeReturn",13,6,7,False), ("VaultWest",16,0,4,True),
        ("VaultEast",20,0,4,True), ("EastWall",20,4,11,False),
    )
    for size in room.hall_atlas_offsets():
        suitable = [w for w in hall_atlas if w >= size]
        width = min(suitable) if suitable else max(hall_atlas)
        room.HALL_ATLAS[size] = hall_atlas[width]
    for wall in room.HORIZONTAL:
        room.hwall(*wall)
    for wall in room.VERTICAL:
        room.vwall(*wall)
    prop("EntryLeaves","entry_leaves",304,355,-44,-54,extra="hframes = 7")
    prop("EntryTrim","entry_trim",304,355,-50,-62)
    room.solid("ExitStop",256,357,96,6)
    prop("VaultTrim","vault_trim",576,131,-41,-77)
    prop("VaultLeaf","vault_leaf",576,131,-41,-77,extra="hframes = 9")
    room.solid("VaultDoor",544,114,64,17)


def service_counter():
    # Keep the sightline from the entrance to the exchange board clear.
    prop("RateBoard","rates",212,4,-60,-48)
    for i,x in enumerate((154,270),1):
        name = f"Counter{i}"
        parent = "Room/" + name
        prop(name,"counter_base",x,137,-58,-41,extra="metadata/shadow_depth = 21")
        prop("StoneTop","counter_top",0,-41,-58,0,parent)
        room.sprite("Terminal",room.texture("terminal"),-37,-35,-15,-26,parent)
        if i == 1:
            prop("Machine","machine",30,-36,-14,-26,parent,"hframes = 5")
        else:
            prop("Tray","tray",30,-33,-14,-15,parent)
            prop("Slips","slips",0,0,-14,-15,parent+"/Tray")
        prop("Window","counter_glass",0,-36,-58,-29,parent)
    for name, key, x in (("WestCap","counter_end",96),("Seam","counter_join",211),
                         ("EastCap","counter_end",323)):
        prop(name,key,x,137,0,-40)
    room.solid("TellerLine",96,116,232,21)

    # Staff work from the north side of the windows. Supplies stay within reach
    # of the records counter, away from the public queue and the guard post.
    room.chair("WindowSeat1",154,89)
    room.chair("WindowSeat2",266,94)
    room.shop_prop("LedgerDrawers","furniture/DrawerCabinet",84,40)
    room.shop_prop("VoucherDrawers","furniture/DrawerCabinet",132,40)
    room.instance("DayBooks",room.FITTINGS+"goods/BookStack.tscn",-12,-1,parent="Room/LedgerDrawers/Top")
    prop("VoucherTray","tray",5,0,-14,-13,"Room/VoucherDrawers/Top")
    prop("Vouchers","slips",0,0,-14,-13,"Room/VoucherDrawers/Top/VoucherTray")
    room.instance("OfficeNotices",room.FITTINGS+"walls/Noticeboard.tscn",86,-12,parent="Room/LobbyNorth5")
    room.instance("Clock",room.FITTINGS+"walls/WallClock.tscn",123,-18,parent="Room/LobbyNorth5")
    room.shop_prop("OfficePalm","walls/FloorPlant",33,56)


def public_lobby():
    room.shop_prop("ReadingRack","furniture/MagazineRack",27,175)
    room.shop_prop("WaitingBenchNorth","counter/WaitingBench",77,177)
    room.shop_prop("WaitingBench","counter/WaitingBench",67,227)
    room.shop_prop("WritingDesk","furniture/DisplayTable",65,286)
    room.sprite("Forms",room.texture("forms"),0,0,-15,-11,"Room/WritingDesk/Top")
    room.shop_prop("WritingChair","counter/WaitingChair",65,262)
    room.shop_prop("Wastebasket","counter/Wastebasket",111,280)
    # The east bay faces the street entrance. Leave the approach to the alarm
    # open between the front of the consultation desk and the western end wall.
    room.fixture("LobbyATM","atm",585,255,50,74,(44,16))
    room.shop_prop("EastPlant","walls/FloorPlant",624,277)
    room.chair("AdviserSeat",478,264)
    room.fixture("ConsultationDesk","desk",477,294,108,51,(101,20))
    room.sprite("Forms",room.texture("forms"),14,-39,-15,-11,"Room/ConsultationDesk")
    room.instance("DeskPlant",room.FITTINGS+"walls/CounterPlant.tscn",-37,-40,parent="Room/ConsultationDesk")
    room.fixture("ClientSeat","chair_back",494,313,26,33,(23,10))


def back_office():
    room.shop_prop("Worktable","furniture/DisplayTable",452,122)
    prop("Machine","machine",0,-21,-14,-26,"Room/Worktable","hframes = 5")
    room.shop_prop("CountingFiles","furniture/DrawerCabinet",457,19)
    room.instance("ReconciliationBooks",room.FITTINGS+"goods/BookStack.tscn",8,0,parent="Room/CountingFiles/Top")
    room.chair("CountingSeat",451,99)
    prop("WorkSlips","slips",19,0,-14,-11,"Room/Worktable/Top")
    prop("Safe1","safe",462,63,-21,-39,extra="hframes = 3")
    room.solid("Safe1",444,52,36,11)
    for name,x in (("WestRack",546),("EastRack",607)):
        prop(name,"rack",x,40,-27,-40)
        room.solid(name,x-25,29,50,11)
        for i,(dx,dy) in enumerate(((-13,-6),(11,-6),(-13,-28),(11,-28))):
            room.sprite("Notes"+str(i), room.texture("vault_cash_bundle"),
                        dx,dy,-9,-13,"Room/"+name)
    room.instance("Camera",room.FITTINGS+"walls/SecurityCamera.tscn",116,-17,parent="Room/LobbyNorth275")
    room.sprite("Alarm",room.texture("alarm"),52,-33,-12,-12,parent=ALARM_WALL,extra="hframes = 3")
    room.node("Sound",'type="AudioStreamPlayer"',ALARM_PATH,
              "stream = "+room.resource("res://vehicles/sheriff_cruiser/siren.ogg","AudioStreamOggVorbis")+"\nvolume_db = -15")


def occupants():
    for index,(x,y) in enumerate(((355, 247), (369, 110)),1):
        room.instance(f"BankGuard{index}","res://characters/security/BankGuard.tscn",x,y,
                 "grade = 1\nz_index = 0\ncollision_layer = 268435456\ncollision_mask = 268435456")

    props = 'z_index = 0\ncollision_layer = 268435456\ncollision_mask = 268435456'
    clerk = props + '\nscale = Vector2(0.5,0.5)'
    for key in ("front","back","side","hand","walk"):
        clerk += f'\n{key}_texture = '+room.resource(f"res://characters/bank_clerk/{key}.png","Texture2D")
    clerk += '\nbody_offset = Vector2(-48,-88)\nfront_hand_offset = Vector2(26,-18)\nside_hand_offset = Vector2(0,-18)'
    room.instance("Clerk","res://characters/CharacterRig.tscn",154,98,clerk)
    room.node("Combat",'type="Node"',"Room/Clerk","script = "+room.resource("res://characters/npc_combat.gd","Script"))
    room.instance("CounterCustomer","res://characters/market_regular/MarketRegular.tscn",153,157,props+"\nfacing = 1")
    room.instance("WaitingCustomer","res://characters/tailor/Tailor.tscn",153,194,props+"\nfacing = 1")
    room.instance("Player","res://characters/polo_man/PoloMan.tscn",304,307,
                  "z_index = 0\ncollision_layer = 0\ncollision_mask = 268435456\nfacing = 1")
    room.instance("OcclusionReveal","res://characters/OcclusionReveal.tscn",0,0,parent="Room/Player")


def write():
    script = room.resource(LOCAL+"exchange_interior.gd","Script")
    room.node("BayExchangeInterior",'type="CanvasLayer"',None,
              'layer = 1\nprocess_mode = 1\nscript = '+script+'\nsingle_entrance = &"LobbyEntrance"\n'
              'exit_point = Vector2(304,342)\nroom_size = Vector2(640,352)\ncustomer_spot = Vector2(268,156)\n'
              'camera_path = NodePath("Room/LobbyNorth275/Camera")\nalarm_path = NodePath("' + ALARM_PATH + '")\nregister_area = Rect2(120,142,60,26)')
    room.node("Backdrop",'type="Polygon2D"',".","z_index = -5\ncolor = Color(0.19,0.22,0.20,1)\npolygon = "
              +room.points(room.rectangle(-16384,-16384,32768,32768)))
    room.node("Room",'type="Node2D"',".","texture_filter = 1\ny_sort_enabled = true")
    shell()
    service_counter()
    public_lobby()
    back_office()
    prop("FittingShadows","fitting_shadows",0,0,extra="z_index = -2")
    room.node("Solids",'type="StaticBody2D"',"Room","collision_layer = 268435456\ncollision_mask = 0")
    for name, vertices in room.solids:
        details = "polygon = "+room.points(vertices)
        if name in room.wall_heights:
            details += f"\nmetadata/shadow_height = {room.wall_heights[name]}"
        room.node(name,'type="CollisionPolygon2D"',"Room/Solids",details)
    occupants()
    header = ['[gd_scene format=3]']+[f'[ext_resource type="{kind}" path="{path}" id="{key}"]'
                for path,(kind,key) in room.resources.items()]
    (HERE/"BayExchangeInterior.tscn").write_text("\n".join(header)+"\n\n"+"\n\n".join(room.nodes)+"\n")


if __name__ == "__main__":
    write()
