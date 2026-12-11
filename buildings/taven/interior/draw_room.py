"""TAVEN watchmaker: walnut collectors' cases, enamel hunter and fitted travel casket."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"jewelry"))
from room_parts import shell,INK,IVORY
from room_scene import write_room
from parquet import dress_shell, runner
from cabinets import draw_cases
from service import draw_service
from wall_fittings import regulator, drawers
from longcase_clock import draw as draw_longcase

NUT="#82614f";BRONZE="#bb9869";WINE="#82596b";GREEN="#667e70";DARK="#594b47"


def build():
    size=(540,330);door=270
    im,p=shell(size,door,"#bca78c","#ac8b74","#947460",BRONZE,True)
    dress_shell(im,door)
    runner().save(HERE/"runner.png")
    regulator()
    drawers()
    draw_longcase().save(HERE/"longcase_clock.png")
    im.save(HERE/'room.png')
    draw_service(HERE)
    cases=[("古董腕表",["watch","chrono","watch"],880,(79,279),"cushion"),
           ("链式怀表",["pocket","pocket","pocket"],1120,(196,279),"stand"),
           ("古董胸针",["brooch","pendant","brooch"],980,(345,279),"box"),
           ("古董珍珠",["pearls","chain","pearls"],860,(464,279),"neck"),
           ("正装腕表",["watch"]*3,1020,(79,204),"cushion"),
           ("计时腕表",["chrono"]*3,1300,(196,204),"cushion"),
           ("珐琅首饰",["brooch","pendant","earring"],1220,(345,204),"tray"),
           ("古董戒指",["ring"]*3,940,(464,204),"box"),
           ("典藏珐琅猎表",["pocket"],3500,(156,125),"dome"),
           ("祖母绿冠饰套匣",["brooch"],4200,(309,125),"casket"),
           ("鉴赏台旅行表匣",["chrono"],3200,(427,125),"casket")]
    draw_cases(HERE)
    write_room(HERE,"TavenInterior",size,door,[c[:4] for c in cases],(60,89),850,restock=1500,ceiling=5,
               wall_props=[("Runner","runner",241,64), ("WallClock","regulator_clock",389,5), ("PartsCabinet","movement_drawers",174,14)],
               standing_props=[("longcase_clock",119,82,11)],clerk_depth=28)
if __name__=="__main__":build()
