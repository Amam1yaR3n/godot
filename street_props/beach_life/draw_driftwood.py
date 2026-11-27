"""Individual pieces of wood washed up on the main island strand."""
from PIL import Image, ImageDraw
from pixel_drawing import ROOT

INK = '#776656'
BARK = '#a59077'
WOOD = '#c7b496'
LIGHT = '#e6d3b0'
DARK = '#947d68'


def branch(draw, edge, highlights):
    draw.polygon(edge, fill=WOOD, outline=INK)
    for points in highlights:
        draw.line(points, fill=LIGHT)


def fork_driftwood():
    art = Image.new('RGBA', (36, 20))
    d = ImageDraw.Draw(art)
    branch(d, [(13,13),(16,9),(17,5),(20,1),(22,1),(21,4),(19,6),(19,10),(17,13)],
           [[(17,9),(18,5),(20,3)]])
    branch(d, [(1,15),(6,13),(10,12),(16,9),(21,8),(26,8),(32,5),(34,5),(34,7),
               (29,9),(24,10),(19,11),(13,14),(7,17),(3,18),(1,17)],
           [[(4,15),(8,14),(15,11)], [(21,9),(25,9),(31,7)]])
    d.line([(5,16),(9,15),(12,13)], fill=DARK)
    d.point((2,16), fill=BARK)
    art.save(ROOT / 'fork_driftwood.png')


def buried_log():
    art = Image.new('RGBA', (33, 15))
    d = ImageDraw.Draw(art)
    d.polygon([(3,7),(7,5),(16,4),(23,1),(27,1),(30,3),(31,6),
               (28,7),(23,7),(19,9),(12,10),(8,12),(3,12)], fill=BARK, outline=INK)
    d.line([(8,6),(15,5),(19,4)], fill=WOOD)
    d.polygon([(19,4),(21,2),(26,2),(24,4),(20,5)], fill=DARK)
    d.line([(10,8),(13,8),(16,7)], fill=DARK)
    d.polygon([(2,8),(4,6),(6,6),(8,8),(8,11),(6,13),(2,12)], fill=WOOD, outline=INK)
    d.line([(3,10),(4,8),(6,8),(6,10)], fill=DARK)
    d.line([(2,12),(4,12),(5,13),(9,12),(11,12)], fill='#c7a989')
    d.line([(14,10),(17,10),(18,9)], fill='#d1b393')
    art.save(ROOT / 'buried_log.png')


def kelp_branch():
    art = Image.new('RGBA', (36, 18))
    d = ImageDraw.Draw(art)
    branch(d, [(2,6),(5,3),(10,2),(14,3),(14,5),(9,5),(6,7),(7,9),
               (12,10),(19,10),(24,8),(29,4),(31,1),(32,1),(32,4),(34,4),(32,7),
               (27,10),(24,12),(18,14),(10,14),(5,12),(2,10)],
           [[(3,7),(7,4),(10,4)], [(20,11),(24,9),(29,6)]])
    kelp_ink, olive, light = '#626446', '#939458', '#b4ac70'
    d.line([(8,3),(10,2),(12,3),(13,5)], fill=kelp_ink, width=2)
    d.line([(9,3),(11,3),(12,4)], fill=olive)
    d.line([(13,10),(17,11),(21,10),(25,7),(26,7),(27,9)], fill=kelp_ink, width=2)
    for edge in [[(12,10),(15,10),(14,13),(14,15),(11,17),(10,15)],
                 [(20,10),(22,10),(21,12),(22,14),(20,16),(18,13)]]:
        d.polygon(edge, fill=olive, outline=kelp_ink)
    d.line([(13,11),(12,13),(12,14)], fill=light)
    d.point((20,12), fill=light)
    art.save(ROOT / 'kelp_branch.png')


def root_snag():
    art = Image.new('RGBA', (28, 20))
    d = ImageDraw.Draw(art)
    d.polygon([(8,9),(10,5),(13,4),(14,2),(17,1),(19,3),(20,6),(23,8),
               (26,12),(25,13),(21,10),(18,10),(15,13),(12,13),(8,15),
               (5,16),(2,16),(1,14),(4,12)], fill=BARK, outline=INK)
    branch(d, [(12,8),(14,7),(18,9),(18,12),(16,15),(12,18),(10,18),
               (11,15),(14,12),(14,10)], [[(15,13),(12,16)]])
    d.ellipse((13,1,18,4), fill=WOOD, outline=INK)
    d.line([(3,14),(7,12),(10,9),(12,8)], fill=WOOD)
    d.ellipse((16,6,21,10), fill=BARK, outline=INK)
    d.point((18,8), fill=WOOD)
    art.save(ROOT / 'root_snag.png')


def split_plank():
    art = Image.new('RGBA', (32, 13))
    d = ImageDraw.Draw(art)
    branch(d, [(1,4),(3,1),(7,1),(14,3),(22,5),(29,7),(29,8),(22,7),
               (25,9),(31,11),(29,12),(19,10),(10,8),(3,7),(1,6)],
           [[(4,2),(7,2),(11,3)], [(18,8),(22,9)]])
    d.line([(3,6),(10,7),(15,9),(21,10)], fill=BARK)
    d.polygon([(12,4),(16,4),(20,6),(19,7),(15,6),(15,7),(13,6)], fill='#839d99')
    d.point((6,4), fill=INK)
    d.point((5,4), fill=DARK)
    art.save(ROOT / 'split_plank.png')


def buried_fork():
    art = Image.new('RGBA', (27, 13))
    d = ImageDraw.Draw(art)
    branch(d, [(2,4),(5,4),(9,5),(13,7),(17,7),(20,4),(24,1),(25,2),
               (22,5),(20,7),(17,9),(12,10),(8,8),(5,7),(2,6)],
           [[(4,5),(8,6)],[(18,7),(22,4)]])
    d.line([(11,8),(11,6),(9,3),(8,2)], fill=INK, width=2)
    d.line([(10,5),(9,3)], fill=WOOD)
    d.line([(4,7),(7,7),(9,8),(11,8)], fill='#c7a98b')
    d.line([(13,10),(15,9),(16,9)], fill='#bc9b7d')
    art.save(ROOT / 'buried_fork.png')


if __name__ == '__main__':
    fork_driftwood()
    buried_log()
    kelp_branch()
    root_snag()
    split_plank()
    buried_fork()
