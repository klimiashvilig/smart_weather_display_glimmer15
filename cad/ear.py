import os, sys
sys.path.insert(0, os.getcwd())
from cad.params import *
from cad.helpers import *
import Part
import math
from FreeCAD import Vector

OVERSHOOT = 1.0


def build_ear(side):
    x0 = EAR_GAP / 2
    foot = block(x0, x0 + EAR_FOOT_W, -LUG_Y / 2, LUG_Y / 2, D_TOTAL, D_TOTAL + EAR_FOOT_T)
    lug = block(x0, x0 + LUG_T, -LUG_Y / 2, LUG_Y / 2, D_TOTAL + EAR_FOOT_T - OVERSHOOT, D_TOTAL + EAR_FOOT_T + LUG_H)
    shape = fuse_all([foot, lug])
    tools = []
    tools.append(cyl(PIV_D, (x0 - OVERSHOOT, 0, PIV_Z), (x0 + LUG_T + OVERSHOOT, 0, PIV_Z)))
    for sy in (-1, 1):
        tools.append(cyl(EAR_INSERT_D, (EAR_SCR_X, sy * EAR_SCR_Y, D_TOTAL - OVERSHOOT), (EAR_SCR_X, sy * EAR_SCR_Y, D_TOTAL + EAR_INSERT_DEPTH)))
    shape = cut_all(shape, tools)
    if side == 1:
        return cut_all(shape, [cyl(EAR_CB_D, (x0 + LUG_T - EAR_CB_DEPTH, 0, PIV_Z), (x0 + LUG_T + OVERSHOOT, 0, PIV_Z))])
    shape = shape.mirror(Vector(0, 0, 0), Vector(1, 0, 0))
    # Hexagonal nut pocket on the mirrored (left) lug's outer face.
    # A corner along +Y and one along -Y, flats perpendicular to Z (top and bottom).
    # Circumradius = across-flats / sqrt(3).
    circum = EAR_NUT_AF / math.sqrt(3)
    points = []
    for k in range(6):
        angle = math.pi * k / 3
        points.append(Vector(-(x0 + LUG_T) - OVERSHOOT, circum * math.cos(angle), PIV_Z + circum * math.sin(angle)))
    wire = Part.makePolygon(points + [points[0]])
    hex_prism = Part.Face(wire).extrude(Vector(EAR_NUT_DEPTH + OVERSHOOT, 0, 0))
    return cut_all(shape, [hex_prism])
