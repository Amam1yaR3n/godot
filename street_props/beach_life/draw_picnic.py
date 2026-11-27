"""Toys and personal belongings on the dry beach."""
from pixel_drawing import paint


def tipped_bucket():
    paint('tipped_bucket', """
...........kkkk
.....kkkkkkHrrrk
....kHrrrkHrrrsk
...kHsssrHrrrrsk
..kHsssssrHrrssk
..krsssssrHsssk
..krsrrssrPrsk
..krsSSTsrPkk
.kPkrSTTrrPk
.P..krrrkkP
.P...kkk.P
..P.....P
...PPPPP
    """, {"k":"#855853","H":"#f3a491","s":"#a96356","r":"#d78270","T":"#e5c398","S":"#c6a078","P":"#ba9e7a"})


def sand_spade():
    paint('sand_spade', """
.....oooo
....oHyyyo
....oy..yo
....oy..o
.....oyyo
.....oWo
.....oWo
....oWo
....oWo
....oWo
..kkkGkk
.kLGGGGGk
.kLGggGgk
.kGgggggk
.kGggggk
..sSSsssk
..ss..ss
    """, {"o":"#89704e","H":"#f6d88a","y":"#d8ad5f","W":"#e2bd92","k":"#567b70","L":"#b7d7bd","G":"#93beaa","g":"#7ca594","s":"#bd9d77","S":"#e0c298"})


def star_mould():
    paint('star_mould', """
....kk
....kHk
....kLLk..kk
.kkkLHLLkkLsk
kHHLLLLLLLsk
.kssLLLLssk
..kkLLLLsk
...kLLsLLsk
..kLLskkLssk
..kssk..kkk
...kk
    """, {"k":"#587c8b","L":"#9ac7c8","H":"#d8e6d7","s":"#78a8b5"})


def sand_pat():
    paint('sand_pat', """
....kkkkkk
..kkLbbbbbkk
.kHbbLLLLbbLk
.kLbbLLLLbbLk
.kbLLbbbbLLsk
kbbbbbssbbssk
kbbbsLbbbsssk
.kkbbbsssssks
.sskkkkkkk.s
    """, {"k":"#987953","L":"#e0be8e","H":"#eed39d","b":"#cba571","s":"#b08d65"})


def flip_flops():
    paint('flip_flops', """
..kkk
.kHggk......kk
.kgrgk.....kHgk
.krgrk....kgrgk
krggrk...krrgrk
kggggk..krgggrk
.kggsk..kgggrk
.kgssk.kgggsk
..kkk..kgssk
.......kssk
........kk
    """, {"k":"#62756c","s":"#799486","g":"#9ab6a2","H":"#c2d1b9","r":"#bc7968"})


def beach_ball():
    paint('beach_ball', """
......kkkkk
....kkYBBbbkk
...kYYHBBbbbbk
..krHkYYBBbbbk
..krrYYYBbbbbbK
.krRrYYYYBbbbbK
.krRrYYYYYBbbbK
.krrrYYYYYYbbbK
.krrrYYYYYYbbK
..krrrYYYYyybK
..kSrrrYyyyyK
...kSSrryyyK
..s.kkSSyyKss
...ssskkkkss
.....SSsss
    """, {"k":"#8b7266","K":"#627c80","B":"#aed6cf","b":"#83b5b9","r":"#db8d78","R":"#f2b89a","S":"#bf846c","Y":"#ecd39c","y":"#dcb581","H":"#fff1c7","s":"#bda07c"})


if __name__ == '__main__':
    tipped_bucket()
    sand_spade()
    star_mould()
    sand_pat()
    flip_flops()
    beach_ball()
