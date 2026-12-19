import os
import FreeCAD
import Part
from FreeCAD import Vector

OUT_DIR = "out"


def block(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0))


def rbox(w, h, z0, z1, r=0.0, cx=0.0, cy=0.0):
    if r == 0.0:
        return block(cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2, z0, z1)
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - h / 2, cy + h / 2
    d = r * (2 ** 0.5) / 2

    def P(x, y):
        return Vector(x, y, z0)

    def line(a, b):
        return Part.LineSegment(a, b).toShape()

    def arc(a, m, b):
        return Part.Arc(a, m, b).toShape()

    edges = [
        line(P(x0 + r, y0), P(x1 - r, y0)),
        arc(P(x1 - r, y0), P(x1 - r + d, y0 + r - d), P(x1, y0 + r)),
        line(P(x1, y0 + r), P(x1, y1 - r)),
        arc(P(x1, y1 - r), P(x1 - r + d, y1 - r + d), P(x1 - r, y1)),
        line(P(x1 - r, y1), P(x0 + r, y1)),
        arc(P(x0 + r, y1), P(x0 + r - d, y1 - r + d), P(x0, y1 - r)),
        line(P(x0, y1 - r), P(x0, y0 + r)),
        arc(P(x0, y0 + r), P(x0 + r - d, y0 + r - d), P(x0 + r, y0)),
    ]
    return Part.Face(Part.Wire(edges)).extrude(Vector(0, 0, z1 - z0))


def cyl(d, p0, p1):
    base = Vector(p0[0], p0[1], p0[2])
    direction = Vector(p1[0], p1[1], p1[2]) - base
    return Part.makeCylinder(d / 2, direction.Length, base, direction)


def cut_all(base, tools):
    if not tools:
        return base
    return base.cut(list(tools))


def fuse_all(shapes):
    shapes = list(shapes)
    if not shapes:
        raise ValueError("fuse_all: empty list")
    result = shapes[0]
    if len(shapes) > 1:
        result = result.fuse(shapes[1:])
    return result


def chamfer_edges(shape, size, pick):
    try:
        edges = [e for e in shape.Edges if pick(e)]
    except Exception:
        print("WARNING: chamfer_edges: could not select edges, keeping original shape")
        return shape
    if not edges:
        print("WARNING: chamfer_edges: no edges matched, keeping original shape")
        return shape
    try:
        result = shape.makeChamfer(size, edges)
    except Exception:
        print("WARNING: chamfer_edges: operation failed, keeping original shape")
        return shape
    if result is None or not result.isValid():
        print("WARNING: chamfer_edges: operation produced an invalid shape, keeping original shape")
        return shape
    return result


def fillet_edges(shape, radius, pick):
    try:
        edges = [e for e in shape.Edges if pick(e)]
    except Exception:
        print("WARNING: fillet_edges: could not select edges, keeping original shape")
        return shape
    if not edges:
        print("WARNING: fillet_edges: no edges matched, keeping original shape")
        return shape
    try:
        result = shape.makeFillet(radius, edges)
    except Exception:
        print("WARNING: fillet_edges: operation failed, keeping original shape")
        return shape
    if result is None or not result.isValid():
        print("WARNING: fillet_edges: operation produced an invalid shape, keeping original shape")
        return shape
    return result


def report(name, shape, expect_bbox=None, expect_volume=None, tol=0.01):
    b = shape.BoundBox
    print("%s: valid=%s volume=%.3f bbox=(%s, %s, %s)-(%s, %s, %s)" % (
        name, shape.isValid(), shape.Volume,
        b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax))
    ok = shape.isValid()
    if expect_bbox is not None:
        got = (b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax)
        if all(abs(g - e) <= tol for g, e in zip(got, expect_bbox)):
            print("  bbox PASS")
        else:
            print("  bbox FAIL, expected %s" % (expect_bbox,))
            ok = False
    if expect_volume is not None:
        if abs(shape.Volume - expect_volume) <= tol:
            print("  volume PASS")
        else:
            print("  volume FAIL, expected %s" % (expect_volume,))
            ok = False
    return ok


def export(name, shape):
    os.makedirs(OUT_DIR, exist_ok=True)
    step_path = os.path.join(OUT_DIR, name + ".step")
    stl_path = os.path.join(OUT_DIR, name + ".stl")
    shape.exportStep(step_path)
    shape.exportStl(stl_path)
    print(step_path)
    print(stl_path)
    return (step_path, stl_path)
