"""Native-pixel water, stone and attached life for the intertidal pools."""
from PIL import Image, ImageDraw
from pixel_drawing import ROOT, paint


def tide_pool():
    art = Image.new('RGBA', (54, 23))
    pen = ImageDraw.Draw(art)
    bank = [(1,14),(6,11),(13,11),(17,8),(24,8),(29,4),(38,4),(44,1),
            (50,1),(53,3),(50,7),(45,9),(41,9),(37,13),(31,13),
            (27,17),(18,17),(13,21),(5,21),(1,18)]
    pen.polygon(bank, fill='#b29e80')
    pen.polygon([(2,14),(9,12),(15,12),(18,9),(25,9),(30,5),(38,5),
                 (46,2),(51,2),(49,6),(43,8),(39,9),(34,12),(29,12),
                 (25,16),(17,16),(12,20),(5,20),(2,18)], fill='#aeb9a2')
    pen.polygon([(3,15),(9,13),(16,13),(20,10),(26,10),(32,6),(39,6),
                 (46,3),(48,3),(45,5),(38,8),(32,9),(27,13),(21,13),
                 (16,16),(9,17),(5,17)], fill='#8caba0')
    for line in [(4,15,8,15),(15,13,18,13),(28,9,32,9),(42,5,44,5)]:
        pen.line(line, fill='#cedcc2')
    for x,y in [(9,18),(13,17),(23,14),(35,10),(48,4)]:
        pen.point((x,y), fill='#919d89')
    art.save(ROOT / 'tide_pool.png')


def barnacle_rock():
    paint('barnacle_rock', """
.......oooooo..................
....ooohhhhhtooo...............
...ohhhtthttttttooo............
..ohttthttttttttsshooo.........
.ohtttttttttttsshtttttoooo.....
.ohheeetttttssttttttttttttoo...
ohteoeettttshttttttttttthtttoo.
ottpepeeeeshttttttttttthhhtttoo
ossppetoepsstttthhhhhmmmssttso.
.osssttppeommmmmmssmmmssmmsso..
..ossshsssommmssmmmmsmmsssoo...
...oossommmsmmmmsmmmsssso......
.....ooooooosssssoooo..........
...........oooooo..............
    """, {"o":"#62574e","h":"#beb09a","t":"#a79b89","s":"#82786b","m":"#938477","e":"#ebd9bf","p":"#c1a18e"})


def sea_star():
    paint('sea_star', """
......h.....
.....ht....h
.....at...ht
.hh..aahhats
.haatahatts.
s..sttaaas..
...hatsta...
..hats.stt..
..ts....at..
........s...
    """, {"h":"#edb180","a":"#cf845e","t":"#ac6a4f","s":"#885c4b"})


def reef_wrack():
    paint('reef_wrack', """
ss.hhh.......
.sgogghhh....
..gsoooogghh.
..hgg...soogh
..ogsghh.....
...gg.ogg....
....gh..go...
.....og.o....
    """, {"s":"#6a6145","g":"#888346","o":"#756f40","h":"#aaa163"})


if __name__ == '__main__':
    tide_pool()
    barnacle_rock()
    sea_star()
    reef_wrack()
