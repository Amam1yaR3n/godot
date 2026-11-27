"""Each stone has its own silhouette and wet upper face."""
from pixel_drawing import paint


def skipping_stone():
    paint('skipping_stone', """
.....kkkkkk
..kkkbbbbbbkk
.kbHHbbbbbbssk
kbbbbbbbssssk
.ksssssskkkk
..kkkkkk
    """, {"k":"#5d6866","s":"#778584","b":"#9ba9a5","H":"#c4d1c5"})


def quartz_pebble():
    paint('quartz_pebble', """
....kkkkk
..kkPbbHHkk
.kbbPPbbbbbk
kbbbbPPbbbsk
kbbsbbPPPssk
.kssssssPsk
..kkssssPkk
....kkkkk
    """, {"k":"#565456","s":"#69676a","b":"#838183","H":"#a4acac","P":"#e4dac2"})


def amber_pebble():
    paint('amber_pebble', """
..kkkk
.kHHbbkk
kbbbbbbsk
kbbbbbssk
.ksssssk
..kkkkk
    """, {"k":"#816652","s":"#9b735d","b":"#bd926e","H":"#dfbb93"})


def hole_stone():
    paint('hole_stone', """
........kkkk
...kkk.klLbbk
..kLHLkllkksbk
.kHllbbbk..ksk
kbbbsbbbk..klk
kbbsHbbbbkklbk
.kbbbbbssllsk
..kssssssskk
...kkkkkkk
    """, {"k":"#7c7467","s":"#a29988","b":"#c2b8a3","l":"#d6cdb3","L":"#e6d9b8","H":"#f3e5c3"})


def loose_pebbles():
    paint('loose_pebbles', """
.........................vv
........................vHHv
.......................vDdddv
......................vdddddsv
......................vsssvvv
...............oo......vvv
..............oGgg
...kkkkk......oggo
.kkHHbbbkk.....oo
kbbbbbbssk
.kssssskk
..kkkkk
    """, {"v":"#756975","H":"#c5c6bf","d":"#978c99","D":"#b5aab5","s":"#77817c","o":"#907758","G":"#e6c195","g":"#be996d","k":"#65736a","b":"#95a292"})


def buried_gravel():
    paint('buried_gravel', """
.........kkkkkk
.......kkLgggggkk
.....kkLggggggggsk
....kgggggggsssssK
..ooogggggssssKKK
.ooHaoooksssKKVVVK
..oaaaooKkkKVVVWVVK
..booooobbKVVVWVsK
.bbb..bb.bVsWWssK
...........bbbsbb..b
    """, {"k":"#6d7468","K":"#635f60","g":"#969d86","L":"#bdbea3","s":"#818476","o":"#876c56","a":"#ae8260","H":"#c99e76","V":"#878087","W":"#d8cbb5","b":"#ba9a7f"})


def buried_flatstone():
    paint('buried_flatstone', """
...kkkkkk
.kkHHggggkk
kggggggggssk
.bbgssbbggb
....bbb..b
    """, {"k":"#797d70","s":"#8d9386","g":"#a8ad99","H":"#d0d2b6","b":"#b59b80"})


def split_band_pebble():
    paint('split_band_pebble', """
...kkkk
.kkbHHsk
kbbPbbbsk
kbPbPbbsk
kPbbPbsPk
.kbsPPkk
..kkkk
    """, {"k":"#645d62","b":"#908087","s":"#786c77","H":"#b7a5aa","P":"#decebb"})


if __name__ == '__main__':
    skipping_stone()
    quartz_pebble()
    amber_pebble()
    hole_stone()
    loose_pebbles()
    buried_gravel()
    buried_flatstone()
    split_band_pebble()
