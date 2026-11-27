"""The roof and wall footprint turn back together around the entrance court."""
STATIONS = (-174,-145,-116,-87,-70,-56,-42,-21,0,21,42,56,70,87,116,145,174)

def front_y(x):
    return round(-14 + 76*min(1,max(0,(abs(x)-42)/40)))

def height(x):
    return round(79 + 37*(1-(x/174)**2))

def ring():
    return [(-174,-100),(174,-100)]+[(x,front_y(x)) for x in reversed(STATIONS)]
