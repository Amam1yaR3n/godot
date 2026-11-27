"""Bake seedable, editable placements along the sampled dry-sand edge."""
import argparse
from math import atan2, pi
from pathlib import Path
from random import Random

ROOT=Path(__file__).resolve().parent
RES="res://street_props/tidal_details/"


# Eastern dry-sand edge in artwork pixels, one x coordinate per row from y = -151.
COAST_X = (
    810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810,
    810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 810, 809, 808, 806,
    805, 804, 802, 801, 798, 796, 795, 794, 793, 792, 791, 790, 789, 788, 787, 786, 786, 785,
    784, 784, 783, 783, 782, 782, 781, 780, 779, 779, 778, 777, 776, 774, 773, 772, 770, 769,
    766, 764, 763, 762, 761, 760, 759, 758, 757, 756, 755, 754, 754, 753, 752, 752, 751, 751,
    750, 750, 749, 748, 747, 747, 746, 745, 744, 742, 741, 740, 738, 737, 702, 700, 699, 698,
    697, 696, 695, 694, 693, 692, 691, 690, 690, 689, 688, 688, 689, 689, 690, 691, 691, 692,
    693, 694, 695, 696, 698, 699, 700, 702, 705, 706, 708, 709, 710, 711, 712, 713, 714, 715,
    716, 717, 718, 718, 719, 720, 720, 720, 721, 721, 722, 723, 723, 724, 725, 726, 727, 728,
    730, 731, 732, 734, 737, 738, 740, 741, 742, 743, 744, 745, 746, 747, 748, 749, 750, 750,
    751, 752, 752, 752, 753, 753, 754, 755, 755, 756, 757, 758, 759, 760, 762, 763, 764, 766,
    769, 770, 772, 773, 774, 775, 776, 777, 778, 779, 780, 781, 782, 782, 783, 784, 784, 784,
    784, 784, 784, 784, 784, 783, 783, 783, 783, 783, 783, 783, 783, 783, 783, 783, 783, 784,
    784, 784, 784, 784, 784, 784, 784, 784, 784, 784, 784, 784, 784, 784, 783, 783, 782, 782,
    781, 780, 779, 779, 778, 777, 776, 774, 773, 772, 770, 769, 766, 764, 763, 762, 761, 760,
    759, 758, 757, 756, 755, 754, 754, 753, 752, 752, 751, 751, 750, 750, 749, 748, 747, 747,
    746, 745, 744, 742, 741, 740, 738, 737, 734, 732, 731, 730, 729, 728, 727, 726, 725, 724,
    723, 722, 722, 721, 720, 720, 719, 719, 718, 718, 717, 716, 715, 715, 714, 713, 712, 710,
    709, 708, 706, 705, 665, 604, 603, 602, 601, 600, 599, 598, 597, 596, 595, 594, 594, 593,
    592, 592, 591, 591, 590, 590, 589, 588, 587, 587, 586, 585, 584, 582, 581, 580, 578, 577,
    569, 540, 539, 538, 537, 536, 535, 534, 533, 532, 531, 530, 530, 529, 528, 528, 527, 527,
    526, 526, 525, 524, 523, 523, 522, 521, 520, 518, 517, 516, 514, 513, 478, 476, 475, 474,
    473, 472, 471, 470, 469, 468, 467, 466, 466, 465, 464, 464, 463, 463, 462, 462, 461, 460,
)


def place(seed):
    coast=dict(enumerate(COAST_X, start=-151))
    root='[gd_scene format=3]\n'
    for name in ("wrack","oil","patch"):
        root+=f'\n[ext_resource type="Texture2D" path="{RES}{name}.png" id="{name}"]'
    root+='\n[ext_resource type="PackedScene" path="res://street_props/beach/RescueFlag.tscn" id="flag"]\n'
    root+='\n[node name="TidalDetails" type="Node2D"]\ny_sort_enabled = true\ntexture_filter = 1\n'
    nodes=[]
    def decal(kind,x,y,frame):
        i=len(nodes)
        nodes.append(f'\n[node name="{kind.capitalize()}{i:02}" type="Sprite2D" parent="."]\n'
                     f'position = Vector2({x}, {y})\nz_index = 1\ntexture = ExtResource("{kind}")\n'
                     'hframes = 4\n'+('vframes = 5\n' if kind=="wrack" else '')+f'frame = {frame}\n')
    # Wrack collects near the upper tideline, with short rafts followed by bare stretches.
    rng=Random(seed+31)
    y=-142
    while y<251:
        for n in range(rng.randint(2,7)):
            if y>=251:break
            x=coast[y]+rng.randint(0,6)
            slope=(coast[y+5]-coast[y-5])/10
            axis=max(0,min(4,round(atan2(1,slope)*6/pi)-1))
            decal("wrack",x,y,axis*4+rng.randrange(4))
            y+=rng.randint(4,11)
        y+=rng.randint(17,42)

    # Bounds sit inside individual bays; accessible hatch markings and the concrete ramp stay clear.
    # Local features of the motel and launch are each sampled from separate parking rectangles.
    for kind,salt,slots in [
        ("patch",83,[(-628,60,-618,66),(-724,76,-712,83),(339,390,359,394)]),
        ("oil",119,[(-633,44,-624,49),(-609,53,-592,58),(243,394,257,397),(275,387,282,391)])]:
        rng=Random(seed+salt)
        for x0,y0,x1,y1 in slots:
            decal(kind,rng.randint(x0,x1),rng.randint(y0,y1),rng.randrange(4))

    # The permanent entrance flag anchors the station. Two more mark the limits of its patrol area.
    rng=Random(seed+239)
    for i,(x0,y0,x1,y1) in enumerate([(487,-131,500,-121),(438,188,460,209)]):
        x,y=rng.randint(x0,x1),rng.randint(y0,y1)
        nodes.append(f'\n[node name="PatrolBoundary{i+1}" parent="." instance=ExtResource("flag")]\n'
                     f'position = Vector2({x}, {y})\n')
    (ROOT/"TidalDetails.tscn").write_text(root+"".join(nodes))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--seed",type=int,default=71107)
    place(parser.parse_args().seed)
