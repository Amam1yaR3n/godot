"""Two physical mounts and a three-by-five bitmap alphabet for editable shelf prices."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROWS = {
    "0": (7,5,5,5,7), "1": (2,6,2,2,7), "2": (7,1,7,4,7),
    "3": (7,1,7,1,7), "4": (5,5,7,1,1), "5": (7,4,7,1,7),
    "6": (7,4,7,5,7), "7": (7,1,2,2,2), "8": (7,5,7,5,7),
    "9": (7,5,7,1,7), ".": (0,0,0,0,4),
}


def tags():
    atlas = Image.new("RGBA",(36,16))
    for frame in range(2):
        face = Image.new("RGBA",(18,16))
        d = ImageDraw.Draw(face)
        if frame:
            d.polygon([(7,7),(10,7),(10,13),(8,15),(7,14)],
                      fill="#b59671",outline="#826c53")
        else:
            d.rounded_rectangle((5,8,12,12),1,fill="#8a9c8e",outline="#53695e")
            d.line((7,11,10,11),fill="#bdc4ae")
        d.rounded_rectangle((0,0,17,9),1,fill="#f0ddaf",outline="#98856a")
        d.line((1,0,16,0),fill="#a46351")
        d.line((1,1,16,1),fill="#ca8c6f")
        atlas.paste(face,(frame*18,0))
    atlas.save(HERE/"price_tags.png")


def font():
    image = Image.new("RGBA",(len(ROWS)*4,5))
    d = ImageDraw.Draw(image)
    glyphs = []
    for index,(char, rows) in enumerate(ROWS.items()):
        x = index*4
        for y,row in enumerate(rows):
            for col in range(3):
                if row & (4 >> col):
                    d.point((x+col,y),fill="white")
        width = 1 if char == "." else 3
        glyphs.append(f"char id={ord(char)} x={x} y=0 width={width} height=5 "
                      f"xoffset=0 yoffset=0 xadvance={width+1} page=0 chnl=15")
    image.save(HERE/"price_digits.png")
    lines = ['info face="Produce Price" size=5 padding=0,0,0,0 spacing=1,1',
             f'common lineHeight=5 base=5 scaleW={image.width} scaleH=5 pages=1 packed=0',
             'page id=0 file="price_digits.png"', f'chars count={len(glyphs)}', *glyphs]
    (HERE/"price_digits.fnt").write_text("\n".join(lines)+"\n")


if __name__ == "__main__":
    tags()
    font()
