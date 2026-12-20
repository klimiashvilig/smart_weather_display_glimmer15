import os, sys
sys.path.insert(0, os.getcwd())
from cad.params import *
from cad.helpers import *
import Part

OVERSHOOT = 1.0


def cover_body():
    plate = rbox(OUT_W, OUT_H, Z_SPLIT, D_TOTAL, OUT_R)
    outer_w = CAV_W - 2 * PLUG_CLR
    outer_h = CAV_H - 2 * PLUG_CLR
    outer_r = CAV_R - PLUG_CLR
    ring_outer = rbox(outer_w, outer_h, Z_SPLIT - PLUG_H, Z_SPLIT + OVERSHOOT, outer_r)
    inner_w = outer_w - 2 * PLUG_WALL
    inner_h = outer_h - 2 * PLUG_WALL
    inner_r = outer_r - PLUG_WALL
    ring_inner = rbox(inner_w, inner_h, Z_SPLIT - PLUG_H - OVERSHOOT, Z_SPLIT + OVERSHOOT, inner_r)
    ring = cut_all(ring_outer, [ring_inner])
    posts = [cyl(POST_D, (sx * HOLE_X, sy * HOLE_Y, Z_SPLIT - POST_L), (sx * HOLE_X, sy * HOLE_Y, Z_SPLIT + OVERSHOOT))
             for sx in (-1, 1) for sy in (-1, 1)]
    return fuse_all([plate, ring] + posts)


def cover_holes(shape):
    tools = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * HOLE_X, sy * HOLE_Y
            tools.append(cyl(POST_RECESS_D, (x, y, Z_SPLIT - POST_L - OVERSHOOT), (x, y, Z_SPLIT - POST_L + POST_RECESS_L)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * SCR_X, sy * SCR_Y
            tools.append(cyl(COV_SCR_CLR, (x, y, Z_SPLIT - OVERSHOOT), (x, y, D_TOTAL + OVERSHOOT)))
            tools.append(cyl(COV_SCR_CB_D, (x, y, D_TOTAL - COV_SCR_CB_H), (x, y, D_TOTAL + OVERSHOOT)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * EAR_SCR_X, sy * EAR_SCR_Y
            tools.append(cyl(COV_SCR_CLR, (x, y, Z_SPLIT - OVERSHOOT), (x, y, D_TOTAL + OVERSHOOT)))
    return cut_all(shape, tools)


def cover_chamfers(shape):
    def pick(e):
        bb = e.BoundBox
        if not ((abs(bb.ZMin - D_TOTAL) <= 1e-6 and abs(bb.ZMax - D_TOTAL) <= 1e-6)
                or (abs(bb.ZMin - Z_SPLIT) <= 1e-6 and abs(bb.ZMax - Z_SPLIT) <= 1e-6)):
            return False
        radius = getattr(e.Curve, "Radius", None)
        if radius is not None:
            return abs(radius - OUT_R) <= 1e-6
        com = e.CenterOfMass
        return (abs(com.x - OUT_W / 2) <= 1e-6 or abs(com.x + OUT_W / 2) <= 1e-6
                or abs(com.y - OUT_H / 2) <= 1e-6 or abs(com.y + OUT_H / 2) <= 1e-6)
    return chamfer_edges(shape, EDGE_CH, pick)


def build_cover():
    return cover_chamfers(cover_holes(cover_body()))
