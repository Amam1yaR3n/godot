"""Assemble the hand-painted shop layers with the existing indoor visitor and door system."""
from pathlib import Path
import json
from case_contents import CONTENTS
from pixel_furniture import PANE_OUTLINES
from registers import REGISTERS
from PIL import Image
from sill_displays import CELL, KINDS, window_displays


def write_room(folder,name,size,door,cases,cash,cash_value, *, restock=240, ceiling=2, standing_props=(), wall_props=(), clerk_depth=22):
    w,h=size
    uri='res://'+folder.relative_to(Path(__file__).resolve().parents[2]).as_posix()
    # Inside faces of the street windows: same trim, merchandise and entrance side as the facade.
    finishes = {
        "MagpieInterior": ("#ae957a","#829b91","#bcb7a6",2),
        "MorrowInterior": ("#a98270","#879e94","#c3a68b",2),
        "OrlaInterior": ("#cfa669","#a0ada0","#e0bd7e",4),
        "NacreInterior": ("#d1bea7","#99b5a7","#e1d8b9",2),
        "TavenInterior": ("#8b705d","#92a199","#c8ab77",4)}[name]
    windows = window_displays(folder, size, door, cases, finishes)
    lines=['[gd_scene format=3]']
    def resource(kind,key,path):
        lines.append(f'[ext_resource type="{kind}" path="{path}" id="{key}"]')
    def node(header,props):
        lines.extend(['',f'[node {header}]',*props])
    resource("Script","script","res://buildings/jewelry/jewelry_interior.gd")
    tools_name = name.removesuffix("Interior") + "Tools"
    resource("PackedScene","bench_tools",f"res://buildings/jewelry/worktops/{tools_name}.tscn")
    resource("PackedScene","player","res://characters/polo_man/PoloMan.tscn")
    resource("PackedScene","reveal","res://characters/OcclusionReveal.tscn")
    resource("PackedScene","rig","res://characters/CharacterRig.tscn")
    for part in ("front","back","side","walk","hand"):
        resource("Texture2D","clerk_"+part,"res://characters/coffee_clerk/"+part+".png")
    shared={"StaffDoor":"walls/StaffDoor","Camera":"walls/SecurityCamera","Chair":"counter/WaitingChair",
            "Cartons":"service/StackedCartons","GiftBox":"goods/GiftBox","Bags":"counter/FoldedBags","Paper":"goods/RolledPaperBag","Bin":"counter/Wastebasket"}
    props={
        "MagpieInterior":[("StaffDoor",194,58),("Cartons",309,104),("Paper",216,54),("Bin",18,118)],
        "MorrowInterior":[("LockedDoor",271,59),("GiftBox",321,60),("Cartons",340,118)],
        "OrlaInterior":[("StaffDoor",366,51),("Bags",89,54),("GiftBox",257,58),("Camera",44,30)],
        "NacreInterior":[("StaffDoor",114,59),("Camera",143,32)],
        "TavenInterior":[("StaffDoor",361,55),("Chair",512,198),("Bags",78,52),("Camera",451,32)]
    }[name]
    door_texture = Path("buildings/shop_fittings/locked_doors") / (folder.parent.name + ".png")
    resource("Texture2D", "locked_leaf", "res://" + door_texture.as_posix())
    for key,_,_ in props:
        if key != "LockedDoor":
            resource("PackedScene",key,"res://buildings/shop_fittings/"+shared[key]+".tscn")
    security = {
        "OrlaInterior": ([(258,29)], [(226,154,226154),(351,214,351214)]),
        "NacreInterior": ([(308,30)], [(113,197,153146),(304,223,280223)]),
        "TavenInterior": ([(33,30),(149,32)], [(126,164,126164),(264,209,264209),(394,243,394243)]),
    }.get(name)
    if security:
        resource("PackedScene","guard","res://characters/security/SecurityGuard.tscn")
    for tex in ["room","fitting_shadows","cashier","cashier_desk"]+[f'case{i}' for i in range(len(cases))]:
        resource("Texture2D",tex,uri+'/'+tex+'.png')
    resource("Texture2D","window_stock","res://buildings/jewelry/window_stock.png")
    for key in sorted({display[1] for display in windows}):
        resource("Texture2D",key,uri+"/"+key+".png")
    for key in sorted({prop[1] for prop in wall_props}):
        resource("Texture2D",key,uri+"/"+key+".png")
    node(f'name="{name}" type="CanvasLayer"',[
        'layer = 1','process_mode = 1','script = ExtResource("script")',
        f'room_size = Vector2({w},{h})',f'exit_point = Vector2({door},{h-5})',
        f'customer_spot = Vector2({door+10},{h-54})',f'ceiling_lamps = PackedVector2Array({w//3},{h//2},{2*w//3},{h//2})',
        f'restock_seconds = {restock}',*(['high_value = true'] if security else []),f'risk_ceiling = {ceiling}'])
    node('name="Backdrop" type="Polygon2D" parent="."',[
        'z_index = -3','color = Color(0.17,0.18,0.17,1)',
        'polygon = PackedVector2Array(-16384,-16384,16384,-16384,16384,16384,-16384,16384)'])
    node('name="Room" type="Node2D" parent="."',['texture_filter = 1','y_sort_enabled = true'])
    node('name="Shell" type="Sprite2D" parent="Room"',['centered = false','z_index = -2','texture = ExtResource("room")'])
    for label,key,x,y,w,goods in windows:
        node(f'name="{label}" type="Sprite2D" parent="Room/Shell"', [
            f'position = Vector2({x}, {y})', 'centered = false', f'texture = ExtResource("{key}")'])
        for i,kind in enumerate(goods):
            u = round((i+0.5)*(w-1)/len(goods))-CELL//2
            row = CELL if name == "OrlaInterior" else 0
            node(f'name="Piece{i+1}" type="Sprite2D" parent="Room/Shell/{label}"', [
                f'position = Vector2({u}, -2)', 'centered = false', 'texture = ExtResource("window_stock")',
                'region_enabled = true', f'region_rect = Rect2({KINDS.index(kind)*CELL}, {row}, {CELL}, {CELL})'])
    for label,key,x,y in wall_props:
        path, _, leaf = label.rpartition("/")
        parent = "Room/Shell" + ("/"+path if path else "")
        node(f'name="{leaf}" type="Sprite2D" parent="{parent}"', [
            f'position = Vector2({x}, {y})', 'centered = false', f'texture = ExtResource("{key}")'])
    node('name="FittingShadows" type="Sprite2D" parent="Room"',[
        'z_index = -1','centered = false','texture = ExtResource("fitting_shadows")'])
    for key,x,y in props:
        placement = [f'position = Vector2({x},{y})']
        if key in ("StaffDoor", "LockedDoor"):
            with Image.open(Path(__file__).resolve().parents[2] / door_texture) as leaf:
                placement += ['texture = ExtResource("locked_leaf")', 'centered = false',
                              f'offset = Vector2({-(leaf.width//2)}, {-leaf.height})', 'region_enabled = false']
        kind = 'type="Sprite2D"' if key == "LockedDoor" else f'instance=ExtResource("{key}")'
        node(f'name="{key}" parent="Room" {kind}', placement)
    if security:
        cameras, guards = security
        for i,(x,y) in enumerate(cameras, 2):
            node(f'name="Camera{i}" parent="Room" instance=ExtResource("Camera")',[f'position = Vector2({x},{y})'])
        # Appearance and equipment stay tied to the guard when a display moves its post.
        for i,(x,y,seed) in enumerate(guards, 1):
            node(f'name="Guard{i}" parent="Room" instance=ExtResource("guard")',[
                f'position = Vector2({x},{y})', 'z_index = 0', 'collision_layer = 0', 'collision_mask = 268435456',
                f'appearance_seed = {seed}'])
    furnishings = {"MagpieInterior":("sundries",250,66), "MorrowInterior":("workbench",54,79),
                   "OrlaInterior":("sundries",260,79), "NacreInterior":("sundries",218,80),
                   "TavenInterior":("workbench",215,83)}
    fitting,x,y = furnishings[name]
    lines.insert(1,f'[ext_resource type="Texture2D" path="{uri}/{fitting}.png" id="special_fitting"]')
    width,height=Image.open(folder/(fitting+".png")).size
    node(f'name="SpecialtyBench" type="Sprite2D" parent="Room"',[
        f'position = Vector2({x},{y})','centered = false',f'offset = Vector2({-width//2},{-height})','texture = ExtResource("special_fitting")'])
    node('name="Tools" parent="Room/SpecialtyBench" instance=ExtResource("bench_tools")', [])
    fixtures=[]
    for i,(label,kinds,price,pos) in enumerate(cases):
        fixtures.append((f"case{i}",label,price,pos,76,54,0,kinds[-1]))
    fixtures.append(("cashier","收银机",cash_value,cash,80,59,1,"cash"))
    north_wall_depth = 60
    walls=[("North",0,0,w,north_wall_depth),("West",0,56,9,h),("East",w-9,56,w,h),
           ("FrontLeft",0,h-16,door-20,h+4),("FrontRight",door+20,h-16,w,h+4),
           ("Sill",door-20,h+2,door+20,h+7)]
    walls.append(("SpecialtyBench",x-width//2+4,y-11,x+width//2-4,y))
    for key,px,py,depth in standing_props:
        texture = folder / (key + ".png")
        with Image.open(texture) as image:
            prop_width, prop_height = image.size
        lines.insert(1,f'[ext_resource type="Texture2D" path="{uri}/{texture.name}" id="{key}"]')
        node(f'name="{key}" type="Sprite2D" parent="Room"',[
            f'position = Vector2({px},{py})','centered = false',
            f'offset = Vector2({-prop_width//2},{-prop_height})',f'texture = ExtResource("{key}")'])
        walls.append((key,px-prop_width//2+2,py-depth,px+prop_width//2-2,py))
    for key,label,price,(x,y),width,height,kind,icon in fixtures:
        solo = name=="TavenInterior" and key in ("case8","case9","case10") or name=="NacreInterior" and key in ("case1","case2","case3","case4")
        outline = PANE_OUTLINES.get(folder / key)
        glass_case = outline is not None
        if name=="TavenInterior" and key=="case9":icon="tiara"
        items=[]
        icons=[]
        if kind==0:
            index=int(key[4:])
            items=CONTENTS[name][index]
            icons=cases[index][1][:]
            if name=="NacreInterior":
                icons=[["earring","earring"],["pearls"],["pearls"],["brooch"],["pendant"],["parcel","ring"]][index]
            if name=="NacreInterior" and index==2:icons=["triple"]
            if name=="TavenInterior" and index in (8,9):icons=["hunter" if index==8 else "tiara"]
            if name=="OrlaInterior" or name=="TavenInterior" and (index%2 or index>=8):
                icons=["gold_"+item for item in icons]
            assert len(items)==len(icons)
            icon=icons[-1]
        if kind == 1:
            with Image.open(folder / "cashier_desk.png") as desk:
                width, height = desk.size
            node('name="CashierDesk" type="Sprite2D" parent="Room"', [
                f'position = Vector2({x},{y})', 'centered = false',
                f'offset = Vector2({-width//2},{-height+2})', 'texture = ExtResource("cashier_desk")'])
            cx, foot = REGISTERS[folder.parent.name][0]
            with Image.open(folder / "cashier.png") as atlas:
                frame_width = atlas.width // 3
                frame_height = atlas.height
            offset_x = (cx + (-width//2)) * 1.5 - frame_width/2
            offset_y = (foot-height+2) * 1.5 - frame_height
            placement = [f'offset = Vector2({offset_x:g},{offset_y:g})',
                         'scale = Vector2(0.666666667,0.666666667)', 'metadata/cash_slot = Vector2(28,5)']
        else:
            with Image.open(folder / (key + ".png")) as atlas:
                width, height = atlas.width // 3, atlas.height
            placement = [f'offset = Vector2({-width//2},{-height+2})']
        pane = []
        if glass_case and (folder / (key + "_glass.png")).is_file():
            lines.insert(1,f'[ext_resource type="Texture2D" path="{uri}/{key}_glass.png" id="{key}_glass"]')
            pane.append(f'metadata/pane = ExtResource("{key}_glass")')
            coords = ",".join(str(n) for point in outline for n in point)
            pane.append(f"metadata/pane_outline = PackedVector2Array({coords})")
        node(f'name="{key}" type="Sprite2D" parent="Room" groups=["jewelry_fixtures"]',[
            f'position = Vector2({x},{y})','centered = false',*placement,
            f'texture = ExtResource("{key}")','hframes = 3',f'metadata/label = "{label}"',
            f'metadata/price = {price}',f'metadata/kind = {kind}',f'metadata/icon = "{icon}"',
            f'metadata/items = {json.dumps(items,ensure_ascii=False)}',f'metadata/icons = {json.dumps(icons)}',f'metadata/glass = {str(glass_case).lower()}',*pane,f'metadata/solo = {str(solo).lower()}',f'metadata/width = {width-8}'])
        # Leave a walkable aisle for the player's 9-pixel footprint at the north wall.
        back = max(y-15, north_wall_depth+11) if kind == 1 else y-15
        walls.append((key,x-width//2+4,back,x+width//2-4,y))
    node('name="Player" parent="Room" instance=ExtResource("player")',[
        f'position = Vector2({door},{h-28})','z_index = 0','collision_layer = 0','collision_mask = 268435456','facing = 1'])
    node('name="OcclusionReveal" parent="Room/Player" instance=ExtResource("reveal")',[])
    # Leave the clerk's face visible between the display pieces and the till.
    clerk_x = cash[0] - (6 if name == "MagpieInterior" else 2)
    node('name="Clerk" parent="Room" instance=ExtResource("rig")',[
        f'position = Vector2({clerk_x},{cash[1]-clerk_depth})','z_index = 0','scale = Vector2(0.5,0.5)',
        'collision_layer = 0','collision_mask = 0',*[f'{part}_texture = ExtResource("clerk_{part}")' for part in ("front","back","side","walk","hand")],
        'body_offset = Vector2(-48,-88)','front_hand_offset = Vector2(20,-15)','side_hand_offset = Vector2(0,-15)'])
    node('name="Solids" type="StaticBody2D" parent="Room"',['collision_layer = 268435456','collision_mask = 0'])
    for k,l,t,r,b in walls:
        node(f'name="{k}" type="CollisionPolygon2D" parent="Room/Solids"',[f'polygon = PackedVector2Array({l},{t},{r},{t},{r},{b},{l},{b})'])
    (folder/(name+'.tscn')).write_text('\n'.join(lines)+'\n')
