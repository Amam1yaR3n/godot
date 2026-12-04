"""Beach-court tenant selling shell-patterned sweet buns from the bakery counter."""
from PIL import ImageDraw
from draw_bakery import View,scene,wall,LINE,CREAM,LIGHT


def bun(d,x,y,icing):
    d.pieslice((x-7,y-6,x+7,y+7),180,360,fill=icing,outline="#9a7d66")
    d.line((x-7,y,x+7,y),fill="#c3976f",width=2)
    for dx in (-4,0,4):
        d.line((x+dx-2,y-4,x+dx+1,y-1),fill="#b48c73")


class Concha(View):
    stripes=(("#a3b6b0","#839d99"),("#e9d8b9","#ccbfa4"))

    @staticmethod
    def elevation(face,width):
        im=wall(face,width)
        if face!='front':
            return im
        d=ImageDraw.Draw(im)
        d.rectangle((16,16,140,50),fill="#b9a390",outline=LINE)
        d.rectangle((19,18,137,47),fill="#847776",outline=LINE)
        d.rectangle((20,39,136,47),fill="#ad937e")
        for tray in (27,61,95):
            d.rounded_rectangle((tray,32,tray+29,42),2,fill="#c6b8a1",outline="#7f7b71")
        for i,x in enumerate((34,47,68,81,102,115)):
            bun(d,x,36,("#e2c3a1","#d9ab9c","#e8d2b0")[i//2])
        d.line((20,25,136,25),fill="#b69d8c")
        d.rectangle((19,45,137,49),fill="#98a69b",outline=LINE)
        for x in (22,57,92,135): d.line((x,18,x,46),fill="#abaaa0")
        d.line((24,24,29,19),fill="#d1cabc")
        return im

    def sign(self,im):
        d=ImageDraw.Draw(im)
        x,y=self.p(-25,77,104)
        d.polygon([(x-57,y+6),(x-53,y-5),(x-37,y-5),(x-33,y-12),(x+32,y-12),
                   (x+37,y-5),(x+50,y-5),(x+55,y+6),(x+50,y+10),(x-52,y+10)],
                  fill="#8c777e",outline=LINE)
        d.line((x-49,y+8,x+47,y+8),fill="#cbb29c")
        d.pieslice((x-47,y-8,x-23,y+14),180,360,fill="#e7b89c",outline="#705e59")
        for dx in (-5,0,5):
            d.line((x-36,y+3,x-36+dx,y-5),fill="#ab8174")
        glyphs={"C":(7,8,8,8,7),"O":(6,9,9,9,6),"N":(9,13,11,9,9),
                "H":(9,9,15,9,9),"A":(6,9,15,9,9)}
        for index,ch in enumerate("CONCHA"):
            for row,mask in enumerate(glyphs[ch]):
                for col in range(4):
                    if mask&(8>>col):
                        px,py=x-20+index*11+col*2,y-5+row*2
                        d.rectangle((px,py,px+1,py+1),fill="#f2e2c7")


if __name__=="__main__":
    scene("Front",Concha("Front"),"ConchaBakery","concha_")
