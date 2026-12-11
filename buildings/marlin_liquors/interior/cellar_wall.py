"""Blue brickwork and the sunken stockroom opening shared by both stores."""


def paint_cellar_wall(d):
    ink, plum = "#62514e", "#835956"
    d.rectangle((18,22,383,83),fill="#bac1b3")
    for i,y in enumerate(range(23,83,6)):
        for x in range(18-i%2*8,384,16):
            left,right=max(18,x),min(383,x+14)
            d.rectangle((left,y,right,y+4),fill=("#8c9d9e","#93a3a3","#96a4a1")[(x//16+i)%3])
    d.rectangle((19,80,382,85),fill=plum,outline=ink)
    # Steps lead to the independently mounted cellar rack.
    d.polygon([(25,59),(33,59),(33,48),(44,48),(44,40),(80,40),(80,46),
               (93,46),(93,54),(102,54),(102,103),(25,103)],fill="#d7c29c",outline=ink)
    d.polygon([(29,62),(37,62),(37,51),(48,51),(48,44),(76,44),(76,50),
               (89,50),(89,58),(98,58),(98,97),(29,97)],fill="#705b4f",outline=ink)
    for y,half in ((81,24),(87,28),(94,32),(101,35)):
        d.rectangle((64-half,y,64+half,y+4),fill="#ad967b",outline="#876f5c")
        d.line((65-half,y,63+half,y),fill="#d1b58e")
