import os, sys
sys.path.insert(0, os.getcwd())
from cad.params import *
from cad.helpers import *
import Part

OVERSHOOT = 1.0


def frame_body():
    outer = rbox(OUT_W, OUT_H, 0, Z_SPLIT, OUT_R)
    cavity = rbox(CAV_W, CAV_H, PLATE_T, Z_SPLIT + OVERSHOOT, CAV_R)
    return cut_all(outer, [cavity])


def apply_window(shape):
    land = rbox(WIN_W, WIN_H, WIN_BEVEL, PLATE_T + OVERSHOOT, WIN_R, 0, AA_CY)
    grow = WIN_BEVEL + OVERSHOOT

    def outline_wire(w, h, r, z):
        thin = rbox(w, h, z, z + 1, r, 0, AA_CY)
        for face in thin.Faces:
            if abs(face.BoundBox.ZMin - z) <= 1e-6 and abs(face.BoundBox.ZMax - z) <= 1e-6:
                return face.OuterWire
        raise ValueError("outline wire not found")

    front_wire = outline_wire(WIN_W + 2 * grow, WIN_H + 2 * grow, WIN_R + grow, -OVERSHOOT)
    back_wire = outline_wire(WIN_W, WIN_H, WIN_R, WIN_BEVEL)
    bevel = Part.makeLoft([front_wire, back_wire], True, True)
    return cut_all(shape, [land, bevel])


def build_frame():
    return apply_window(frame_body())
