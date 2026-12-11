"""Section-built skins and surface inlays for authored native-pixel vehicle bodies."""
from math import cos, sin, tau



class Skin:
    """Longitudinal stations describe half-width and height at fixed lateral fractions."""

    def __init__(self, lateral, stations):
        self.lateral = lateral
        self.stations = stations

    def station(self, y):
        if y <= self.stations[0][0]:
            return self.stations[0][1:]
        for a, b in zip(self.stations, self.stations[1:]):
            if y <= b[0]:
                t = (y-a[0])/(b[0]-a[0])
                return tuple(v+(w-v)*t for v, w in zip(a[1:], b[1:]))
        return self.stations[-1][1:]

    def at(self, u, y, lift=0):
        width, *heights = self.station(y)
        distance = abs(u)
        for i, (a,b) in enumerate(zip(self.lateral,self.lateral[1:])):
            if distance <= b:
                t = (distance-a)/(b-a)
                return u*width, y, heights[i]+(heights[i+1]-heights[i])*t+lift
        return u*width, y, heights[-1]+lift

    def draw(self, model, bands, side=None, sill=None):
        for sign in (-1, 1):
            for a, b in zip(self.stations, self.stations[1:]):
                y0, y1 = a[0], b[0]
                for i, material in enumerate(bands):
                    u, v = (sign*q for q in self.lateral[i:i+2])
                    model.face([self.at(u,y0),self.at(u,y1),self.at(v,y1),self.at(v,y0)],material)
                if side is not None:
                    top, end = self.at(sign,y0),self.at(sign,y1)
                    low = (top[0]-.4*sign,y0,6.4)
                    far = (end[0]-.4*sign,y1,6.4)
                    model.face([top,end,far,low],side)
                    model.face([low,far,(far[0]-.7*sign,y1,3.8),(low[0]-.7*sign,y0,3.8)],sill)
            if side is not None:
                for row in (self.stations[0], self.stations[-1]):
                    face = [self.at(sign*u,row[0]) for u in self.lateral]
                    model.face(face+[(face[-1][0]-.7*sign,row[0],3.8),(0,row[0],3.8)],side)

    def inlay(self, model, points, material, lift=.23):
        model.face([self.at(u,y,lift) for u,y in points],material)

    def oval(self, model, u, y, ru, ry, material, lift=.3):
        self.inlay(model, [(u+ru*cos(i*tau/16),y+ry*sin(i*tau/16)) for i in range(16)],material,lift)
