from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'art_tools'))
from commercial_pixel import Facade, draw_views, LIGHT, CREAM, SAND, TRIM, INK, FRAME, GLASS, GLINT, CORAL

from shop_fittings import showcase, clerestory, till
import nacre

HALL=(-17,-184,158,52)
IVORY='#eee0c7'
TERRA='#bd846a'


def draw(b):
    b.ground((-20,-188,164,73))
    b.shadow(HALL)
    b.layer('Gallery',HALL,solid=True)
    b.box(HALL,0,119,IVORY,'#e6d5bb')
    f=Facade(b,HALL)
    if b.view=='Front':
        front=Facade(b,HALL)
        front.x-=59  # Preserve the pearl window and entrance on the original threshold.
        nacre.display(front)
        b.instance("NacreEntrance","res://buildings/shell_gallery/entrance/NacreDoor.tscn",13,54)
        showcase(f,84,165,9,57,("pearl","brooch","chain"),glass="#839a94",trim=IVORY,velvet="#827379")
        f.window(16,77,73,105,3,"#91aaa0")
        f.window(88,162,73,105,4,"#94aba5")
        f.rect(79,4,82,107,TERRA,TRIM)
        f.line(85,62,166,62,TERRA,2)
        till(f,153,18)
    elif b.view=='Back':
        f.door(24,22,glass=False); f.window(65,126,61,95,3)
        f.rect(61,55,130,62,IVORY,TRIM)
    else:
        f.window(16,63,73,101,2); f.window(21,49,13,44,1)
    b.roof(HALL,119)
    b.box((-17,24,50,52),120,127,IVORY,CREAM)
    b.unit((39,-23,59,-6),120)
    clerestory(b,(-7,-173,113,-110),121,19)
    # A terracotta brise-soleil shades the glazed rear exhibition wing.
    for x in range(48,211,12):
        b.box((x-61,-86,x-57,-47),120,125,"#d4a086",TERRA,TRIM)
    b.box((71,-138,137,-113),120,125,IVORY,SAND)
    b.face([(75,-134,125),(133,-134,125),(133,-117,125),(75,-117,125)],"#94aba5",FRAME)


if __name__=='__main__':
    nacre.draw_leaf()
    draw_views(__file__,'ShellGallery',draw)
