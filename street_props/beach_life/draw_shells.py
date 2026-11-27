"""Shells drawn at their final size, with individual hinge, rib and lip shapes."""
from pixel_drawing import paint


def scallop_shell():
    paint('scallop_shell', """
.....kk..kk
..kkkppkkppk
.kppLppLLpppk
.kpLLLpLLHpLk
kpppLLpLLHHLk
kpLLpLLpLHHpk
.kLLLpLLpHLk
..kkLLLpLHLk
....kkLLppHpk
......kkkhpk
.........kk
    """, {"k":"#836c64","p":"#da9b85","L":"#efd2ab","H":"#fff0d3","h":"#b88c73"})


def buried_scallop():
    paint('buried_scallop', """
......kk..kk
...kkkppkkppk
..kppLLpLLpppk
.kpHLLLpLHHppk
.kpppLLppHHLLk
.kbpppLLpLHLbk
..bb..bbbLLbb
.......bb.bb
    """, {"k":"#896f62","p":"#d59a83","L":"#eac49c","H":"#f9dfb4","b":"#bf9c7d"})


def turret_shell():
    paint('turret_shell', """
kk
.kLkk
..kaHLkk
...kLaHLkk
....kaHLaaLkk
.....kLaaLHHak
......kLaaHkkLk
.......kLaHsssk
........kkLssLk
..........kHLk
...........kk
    """, {"k":"#755c50","L":"#ecbb83","H":"#ffe1a5","a":"#c59368","s":"#976e57"})


def buried_turret():
    paint('buried_turret', """
.........kk
.......kkHk
.....kkHLaK
...kkLHaaK
..kLLHaaLK
.kHLssLLK
.kHsssLBb
..bssbb
...bb
    """, {"k":"#80685b","K":"#9c7962","L":"#e0b491","H":"#f4d7a9","a":"#b99072","s":"#89695a","B":"#c6a486","b":"#b2957c"})


def moon_shell():
    paint('moon_shell', """
....kkkkk
..kkLHHHakk
.kLHssLLLaak
.kHsLHsLHLaak
kLLsHLsLLHLak
kLLLssLaLHLak
kaLLLaasLHLak
.ksasssLHLask
..ksLLHHLaHk
...kkaaLHkk
.....kkkk
    """, {"k":"#775f51","s":"#9c7557","a":"#c69465","L":"#eabb83","H":"#f8dcb0"})


def buried_moon():
    paint('buried_moon', """
....kkkk
..kkLLHLkk
.kLHsssLLak
kLHsaHsLLHk
kLHasLsLLHk
.bsLssLaLbb
..bbLLbbb
....bb
    """, {"k":"#856b5a","s":"#a27f61","a":"#c19a77","L":"#dcb58c","H":"#f5d8b3","b":"#b7997c"})


def open_clam():
    paint('open_clam', """
..kkk
.kHHLk
kHLvvLk......kkk
kHvLvsk....kkLLHkk
.kLvvsk..kkHHLvvLLk
..kLvsskkHLvvvssvHk
...kLsvksLvvvsssHk
....kkLksLLssvLLk
......kk.kLLLLkk
..........kkkk
    """, {"k":"#776d70","L":"#e9d8cb","H":"#fbecdc","v":"#c7b8c7","s":"#aa9cae"})


def buried_clam():
    paint('buried_clam', """
...........kkkk
.........kkHLLLk
..kkk...kHHLvvvk
.kHLLk.kHLvvvssk
kHvvvLkLvvssLLk
kvssLksvssLLbb
.bLLbbLLLbb
..bb..bbb
    """, {"k":"#8c7978","L":"#ded0bc","H":"#f3e3c9","v":"#c7b7ba","s":"#ad9da1","b":"#bd9c7f"})


def mussel_shell():
    paint('mussel_shell', """
.........kkkk
.......kkbbPHk
.....kkbLLbbPk
...kkbLLbbbssk
..kbLbbbbsssk
.kbbbbsssPkk
kbbsssPkkk
.kkkkkk
    """, {"k":"#51535a","s":"#626576","b":"#777c8b","L":"#959bb0","P":"#acb6ba","H":"#dce0d2"})


def cowrie_shell():
    paint('cowrie_shell', """
.......kkkkk
....kkkHHLLLkk
..kkHHLLaLaassk
.kHLLasaasssLLk
kLLsssLsLLHHsk
.kLLLHHHLsskk
..kkLLsskkk
....kkkk
    """, {"k":"#88776a","L":"#e8d5b9","H":"#fff0d6","a":"#c1a387","s":"#a1826a"})


if __name__ == '__main__':
    scallop_shell()
    buried_scallop()
    turret_shell()
    buried_turret()
    moon_shell()
    buried_moon()
    open_clam()
    buried_clam()
    mussel_shell()
    cowrie_shell()
