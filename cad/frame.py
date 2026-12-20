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


def add_internals(shape):
    bosses = [cyl(BOSS_D, (sx * HOLE_X, sy * HOLE_Y, PLATE_T), (sx * HOLE_X, sy * HOLE_Y, Z_PCB_F))
              for sx in (-1, 1) for sy in (-1, 1)]
    pins = [cyl(PIN_D, (-HOLE_X, HOLE_Y, PLATE_T), (-HOLE_X, HOLE_Y, PIN_TOP_Z)),
            cyl(PIN_D, (HOLE_X, -HOLE_Y, PLATE_T), (HOLE_X, -HOLE_Y, PIN_TOP_Z))]
    shape = fuse_all([shape] + bosses + pins)
    pilots = [cyl(SCR_PILOT, (sx * SCR_X, sy * SCR_Y, Z_SPLIT - SCR_DEPTH), (sx * SCR_X, sy * SCR_Y, Z_SPLIT + OVERSHOOT))
              for sx in (-1, 1) for sy in (-1, 1)]
    return cut_all(shape, pilots)


def add_ports(shape):
    tools = []
    for y in BTN_Y:
        tools.append(cyl(BTN_D, (CAV_W / 2 - OVERSHOOT, y, MID_Z), (OUT_W / 2 + OVERSHOOT, y, MID_Z)))
        tools.append(cyl(BTN_CB_D, (OUT_W / 2 - BTN_CB_DEPTH, y, MID_Z), (OUT_W / 2 + OVERSHOOT, y, MID_Z)))
    tools.append(block(-OUT_W / 2 - OVERSHOOT, -CAV_W / 2 + OVERSHOOT,
                       USB_Y - USB_THRU[0] / 2, USB_Y + USB_THRU[0] / 2,
                       MID_Z - USB_THRU[1] / 2, MID_Z + USB_THRU[1] / 2))
    tools.append(block(-OUT_W / 2 - OVERSHOOT, -OUT_W / 2 + USB_FUNNEL[2],
                       USB_Y - USB_FUNNEL[0] / 2, USB_Y + USB_FUNNEL[0] / 2,
                       MID_Z - USB_FUNNEL[1] / 2, MID_Z + USB_FUNNEL[1] / 2))
    for i in range(VENT_N):
        vx = VENT_X + (i - (VENT_N - 1) / 2) * VENT_PITCH
        tools.append(block(vx - VENT_W / 2, vx + VENT_W / 2,
                           -OUT_H / 2 - OVERSHOOT, -CAV_H / 2 + OVERSHOOT,
                           VENT_Z0, VENT_Z0 + VENT_L))
    return cut_all(shape, tools)


def apply_chamfers(shape):
    def pick(e):
        bb = e.BoundBox
        if not ((abs(bb.ZMin) <= 1e-6 and abs(bb.ZMax) <= 1e-6)
                or (abs(bb.ZMin - Z_SPLIT) <= 1e-6 and abs(bb.ZMax - Z_SPLIT) <= 1e-6)):
            return False
        radius = getattr(e.Curve, "Radius", None)
        if radius is not None:
            return abs(radius - OUT_R) <= 1e-6
        com = e.CenterOfMass
        return (abs(com.x - OUT_W / 2) <= 1e-6 or abs(com.x + OUT_W / 2) <= 1e-6
                or abs(com.y - OUT_H / 2) <= 1e-6 or abs(com.y + OUT_H / 2) <= 1e-6)
    return chamfer_edges(shape, EDGE_CH, pick)


def build_frame():
    return apply_chamfers(add_ports(add_internals(apply_window(frame_body()))))
