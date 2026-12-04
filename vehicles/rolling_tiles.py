"""Pack a native rolling sheet losslessly, sharing bodywork between the twelve wheel phases."""
from math import ceil
from PIL import Image, ImageChops


def pack(directory, sheet):
    width, height = sheet.size
    frame_width = width // 12
    base = sheet.crop((0,0,frame_width,height))
    base.save(directory/"body.png")
    # Tiles span the continuous atlas, including non-tile-aligned frame boundaries.
    reference = Image.new("RGBA", sheet.size)
    for phase in range(12):
        reference.paste(base,(phase*frame_width,0))
    if ImageChops.difference(reference.getchannel("A"), sheet.getchannel("A")).getbbox():
        raise ValueError("Wheel phases must share the body silhouette used for occlusion.")
    assert width % 8 == 0 and height % 8 == 0
    lookup = Image.new("RGB",(width//8,height//8))
    indexes = {}
    blocks = []
    for y in range(0,height,8):
        for x in range(0,width,8):
            rect = (x,y,x+8,y+8)
            block = sheet.crop(rect)
            key = block.tobytes()
            if key == reference.crop(rect).tobytes():
                continue
            index = indexes.get(key)
            if index is None:
                index = len(blocks)+1  # (0,0) selects the ordinary body strip.
                indexes[key] = index
                blocks.append(block)
            lookup.putpixel((x//8,y//8),(index%64,index//64,0))
    rows = ceil((len(blocks)+1)/64)
    assert rows <= 256
    tiles = Image.new("RGBA",(512,rows*8))
    for index,block in enumerate(blocks,1):
        tiles.paste(block,(index%64*8,index//64*8))
    tiles.save(directory/"wheel_tiles.png")
    lookup.save(directory/"wheel_map.png")
