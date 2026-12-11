"""Dual-stream street bin. The north/south lid depth matches its ground footprint."""

from pixel_prop import Prop, INK, STEEL

p = Prop(57, 45, (24, 34))
d = p.d
# Feet under the front corners and the recessed plinth cast a short contact shadow.
for left in (8, 35):
    d.rectangle((left, 34, left + 4, 39), fill="#6f6b60", outline=INK)
d.rounded_rectangle((6, 31, 42, 37), radius=2, fill="#938d7e", outline=INK)
d.line((9, 35, 40, 35), fill="#aeaa94")
d.rounded_rectangle((6, 9, 42, 34), radius=3, fill="#637474", outline=INK)
d.rounded_rectangle((8, 12, 23, 32), radius=2, fill="#839fac", outline="#667f89")
d.rounded_rectangle((24, 12, 40, 32), radius=2, fill="#a1ac91", outline="#76816e")
# Recessed bottle mouth and the lip that carries the swinging waste flap.
d.ellipse((11, 13, 20, 21), fill="#acb9b2", outline="#718b91")
d.ellipse((12, 14, 19, 20), fill="#37494c")
d.arc((12, 14, 19, 20), 180, 300, fill="#566362")
d.rectangle((26, 15, 38, 19), fill="#404f47", outline="#687566")
d.polygon([(26, 13), (36, 13), (38, 16), (25, 16)], fill="#bec0a7", outline="#6f796a")
d.line((27, 14, 35, 14), fill="#d0d1b7")
d.polygon([(17, 22), (19, 23), (17, 25), (18, 26), (14, 30), (11, 28), (14, 24), (16, 24)], fill="#dedbc0")
d.polygon([(30, 22), (34, 22), (33, 24), (36, 27), (35, 29), (28, 29), (28, 26), (31, 24)], fill="#e0dbb8")
# Both top edges run east/west. Only the moulded corners and lip are bevelled.
d.rounded_rectangle((4, 1, 44, 13), radius=2, fill="#918e80", outline=INK)
d.rounded_rectangle((4, 1, 44, 11), radius=2, fill="#cbbfa8", outline=INK)
d.line((7, 2, 41, 2), fill="#dfd1b8")
d.line((7, 10, 41, 10), fill="#b8ac96")
p.cast_outline = [(8, 31), (40, 29), (54, 33), (54, 38), (47, 40), (11, 39)]
p.save("DualStreamBin", (32, 10))
