"""Modelling kit for the Deep Dominion Blender sprite pipeline.

Everything here builds real meshes in the current Blender scene. Models are
authored in a unit space: Z up, feet on z=0, facing the camera along -Y, and
the "weapon hand" on +X (screen right). Colours are 0-255 sRGB tuples; any
primitive accepts either a tuple (matte) or a material from `M`.
"""

from contextlib import contextmanager
from math import cos, pi, radians, sin, sqrt

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

SKIN = (230, 190, 150)
WOOD = (139, 90, 43)
STEEL = (175, 178, 190)
GOLD = (255, 205, 40)
BONE = (232, 225, 200)
DARK = (25, 22, 30)
FIRE = (255, 110, 20)
FIRE2 = (255, 220, 90)
STONE = (150, 145, 135)

# kind -> (metallic, roughness, emission strength)
_KINDS = {
    "matte": (0.0, 0.75, 0.0),
    "leather": (0.0, 0.55, 0.0),
    "flesh": (0.0, 0.5, 0.0),
    "bone": (0.0, 0.6, 0.0),
    "stone": (0.0, 0.92, 0.0),
    "metal": (0.55, 0.3, 0.0),
    "glow": (0.0, 0.5, 1.6),
}

_materials = {}
_parents = []
_collection = None


def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def M(rgb, kind="matte"):
    """Cached Principled material for an sRGB colour."""
    key = (tuple(rgb), kind)
    if key in _materials:
        return _materials[key]
    mat = bpy.data.materials.new("%s_%02x%02x%02x" % ((kind,) + tuple(rgb)))
    if mat.node_tree is None:
        mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        nodes.clear()
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        out = nodes.new("ShaderNodeOutputMaterial")
        mat.node_tree.links.new(bsdf.outputs[0], out.inputs[0])
    metallic, rough, emit = _KINDS[kind]
    col = (_lin(rgb[0]), _lin(rgb[1]), _lin(rgb[2]), 1.0)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if emit:
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = emit
    mat["dd_rgb"] = [int(c) for c in rgb]  # read back by the mesh exporter
    mat["dd_kind"] = kind
    _materials[key] = mat
    return mat


def metal(rgb=STEEL):
    return M(rgb, "metal")


def glow(rgb):
    return M(rgb, "glow")


def _mat(m):
    return M(m) if isinstance(m, tuple) else m


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def begin(collection):
    """Start a new model; returns its root empty."""
    global _collection
    _collection = collection
    root = bpy.data.objects.new("root", None)
    collection.objects.link(root)
    _parents[:] = [root]
    return root


@contextmanager
def at(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    """Build the enclosed parts in a local frame (rot in degrees)."""
    e = bpy.data.objects.new("grp", None)
    _collection.objects.link(e)
    e.parent = _parents[-1]
    e.location = loc
    e.rotation_euler = [radians(a) for a in rot]
    e.scale = scale
    _parents.append(e)
    try:
        yield e
    finally:
        _parents.pop()


def _emit_mesh(me, m, smooth):
    if smooth == "sides":
        me.polygons.foreach_set("use_smooth", [len(p.vertices) <= 4 for p in me.polygons])
    elif smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(_mat(m))
    ob = bpy.data.objects.new("part", me)
    _collection.objects.link(ob)
    ob.parent = _parents[-1]
    return ob


def _emit(bm, m, smooth):
    me = bpy.data.meshes.new("part")
    bm.to_mesh(me)
    bm.free()
    return _emit_mesh(me, m, smooth)


def ball(m, loc, r, rot=(0, 0, 0)):
    """Sphere or ellipsoid (r may be a 3-tuple of radii)."""
    rr = (r, r, r) if isinstance(r, (int, float)) else r
    mat = (
        Matrix.Translation(loc)
        @ Euler([radians(a) for a in rot]).to_matrix().to_4x4()
        @ Matrix.Diagonal((rr[0], rr[1], rr[2], 1.0))
    )
    # Detail follows size: these meshes are drawn in-game, every frame.
    big = max(rr)
    u, v = (8, 5) if big < 0.08 else (12, 7) if big < 0.3 else (16, 9)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0, matrix=mat)
    return _emit(bm, m, True)


def tube(m, p1, p2, r1, r2=None, seg=None, spin=0.0):
    """Capped (optionally tapered) cylinder from p1 to p2; r2=0 gives a cone."""
    r2 = r1 if r2 is None else r2
    if seg is None:
        big = max(r1, r2)
        seg = 6 if big < 0.05 else 10 if big < 0.3 else 14
    a, b = Vector(p1), Vector(p2)
    d = b - a
    rot = Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
    mat = Matrix.Translation((a + b) / 2) @ rot @ Matrix.Rotation(radians(spin), 4, "Z")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=seg,
        radius1=max(r1, 1e-4), radius2=max(r2, 1e-4), depth=d.length, matrix=mat,
    )
    return _emit(bm, m, "sides" if seg >= 6 else False)


def limb(m, p1, p2, r1, r2=None):
    r2 = r1 if r2 is None else r2
    ball(m, p1, r1)
    ball(m, p2, r2)
    return tube(m, p1, p2, r1, r2)


def chain(m, pts, r1, r2=None):
    """Tapering run of limbs through pts (tails, whips, tentacles)."""
    r2 = r1 * 0.35 if r2 is None else r2
    n = len(pts) - 1
    for i in range(n):
        a = r1 + (r2 - r1) * i / n
        b = r1 + (r2 - r1) * (i + 1) / n
        limb(m, pts[i], pts[i + 1], a, b)


def box(m, loc, size, rot=(0, 0, 0)):
    mat = (
        Matrix.Translation(loc)
        @ Euler([radians(a) for a in rot]).to_matrix().to_4x4()
        @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    )
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    return _emit(bm, m, False)


def poly(m, pts):
    """Flat n-gon through pts (wing membranes, flags, fletching)."""
    me = bpy.data.meshes.new("part")
    me.from_pydata([tuple(p) for p in pts], [], [list(range(len(pts)))])
    me.update()
    return _emit_mesh(me, m, False)


def ring(m, loc, R, r, rot=(0, 0, 0), n=14, k=5):
    """Torus of major radius R, tube radius r, axis along local Z."""
    xf = Matrix.Translation(loc) @ Euler([radians(a) for a in rot]).to_matrix().to_4x4()
    verts, faces = [], []
    for i in range(n):
        u = 2 * pi * i / n
        for j in range(k):
            w = 2 * pi * j / k
            p = Vector(((R + r * cos(w)) * cos(u), (R + r * cos(w)) * sin(u), r * sin(w)))
            verts.append(tuple(xf @ p))
    for i in range(n):
        for j in range(k):
            a, b = i * k + j, i * k + (j + 1) % k
            c, d = ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j
            faces.append((a, d, c, b))
    me = bpy.data.meshes.new("part")
    me.from_pydata(verts, [], faces)
    me.update()
    return _emit_mesh(me, m, True)


def gable(m, loc, size):
    """Triangular-prism roof: ridge along X, base centred at loc."""
    x, y, z = loc
    hx, hy, h = size[0] / 2, size[1] / 2, size[2]
    v = [(x - hx, y - hy, z), (x + hx, y - hy, z), (x + hx, y + hy, z), (x - hx, y + hy, z),
         (x - hx, y, z + h), (x + hx, y, z + h)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)]
    me = bpy.data.meshes.new("part")
    me.from_pydata(v, [], f)
    me.update()
    return _emit_mesh(me, m, False)


def pyramid(m, loc, w, h):
    """Square pyramid roof aligned to the axes."""
    return tube(m, loc, add(loc, (0, 0, h)), w / sqrt(2), 0, seg=4, spin=45)


def flame(loc, s, outer=FIRE, inner=FIRE2):
    ball(glow(outer), loc, (s * 0.6, s * 0.6, s))
    tube(glow(outer), add(loc, (0, 0, s * 0.5)), add(loc, (s * 0.15, 0, s * 1.7)), s * 0.42, 0)
    ball(glow(inner), add(loc, (0, -s * 0.3, -s * 0.2)), (s * 0.34, s * 0.34, s * 0.6))


# ---------------------------------------------------------------- bodies

def eyes(hc, r, color, glowing=False, size=0.17, spread=0.40, up=0.10):
    m = glow(color) if glowing else M(color)
    fwd = sqrt(max(0.0, 1 - spread * spread - up * up)) * 0.97
    for s in (-1, 1):
        ball(m, add(hc, (s * spread * r, -fwd * r, up * r)), size * r)


def humanoid(skin, body, *, legs=None, arms=None, hands=None, feet=None, b=1.0, hr=0.30,
             robe=False, eye=DARK, eye_glow=False, ra="hold", la="down"):
    """Chunky biped. Returns anchors: hr/hl hands, head centre, r, top, b."""
    legs, arms, hands = legs or body, arms or body, hands or skin
    if robe:
        tube(body, (0, 0, 0.02), (0, 0, 0.66), 0.38 * b, 0.24 * b)
    else:
        for s in (-1, 1):
            tube(legs, (s * 0.13 * b, 0, 0.58), (s * 0.15 * b, 0, 0.10), 0.11 * b, 0.09 * b)
            ball(feet or legs, (s * 0.15 * b, -0.06, 0.07), (0.11 * b, 0.17, 0.08))
    ball(body, (0, 0, 0.86), (0.30 * b, 0.22 * b, 0.36))
    A = {}
    for s, pose, key in ((1, ra, "hr"), (-1, la, "hl")):
        sh = (s * 0.33 * b, 0, 1.04)
        if pose == "hold":
            el, h = (s * 0.45 * b, 0, 0.84), (s * 0.47 * b, -0.22, 0.82)
        elif pose == "up":
            el, h = (s * 0.50 * b, 0, 1.14), (s * 0.56 * b, -0.06, 1.38)
        elif pose == "fwd":
            el, h = (s * 0.34 * b, -0.20, 1.00), (s * 0.30 * b, -0.44, 0.98)
        else:
            el, h = (s * 0.42 * b, 0, 0.83), (s * 0.43 * b, -0.04, 0.64)
        ball(arms, sh, 0.115 * b)
        tube(arms, sh, el, 0.09 * b, 0.08 * b)
        ball(arms, el, 0.08 * b)
        tube(arms, el, h, 0.08 * b, 0.07 * b)
        ball(hands, h, 0.085 * b)
        A[key] = h
    hc = (0, -0.02, 1.14 + hr * 0.9)
    ball(skin, hc, hr)
    if eye:
        eyes(hc, hr, eye, eye_glow)
    A.update(head=hc, r=hr, top=hc[2] + hr, b=b)
    return A


def quadruped(body, *, L=0.95, H=0.52, r=0.22, hr=0.2, leg=None, leg_r=0.07, snout=0.2,
              ear=0.14, eye=(255, 220, 60), tail=None, belly=None):
    """Four-legged beast facing -X. Returns anchors: head, r, back (top z)."""
    leg = leg or body
    ball(body, (0, 0, H), (L / 2, r, r * 0.92))
    if belly:
        ball(belly, (0, 0, H - r * 0.25), (L * 0.42, r * 0.85, r * 0.75))
    for sx in (-1, 1):
        for sy in (-1, 1):
            top = (sx * L * 0.32, sy * r * 0.7, H - 0.05)
            foot = (sx * L * 0.36, sy * r * 0.8, 0.05)
            limb(leg, top, foot, leg_r * 1.3, leg_r)
            ball(leg, add(foot, (-0.04, 0, 0)), (leg_r * 1.6, leg_r * 1.2, leg_r * 0.9))
    neck = (-L * 0.42, 0, H + r * 0.35)
    hc = (-L / 2 - hr * 0.55, 0, H + r * 0.75)
    limb(body, neck, hc, r * 0.7, hr * 0.8)
    ball(body, hc, hr)
    if snout:
        limb(body, add(hc, (-hr * 0.5, 0, -hr * 0.25)), add(hc, (-hr * 0.5 - snout, 0, -hr * 0.35)),
             hr * 0.62, hr * 0.42)
    if ear:
        for sy in (-1, 1):
            tube(body, add(hc, (hr * 0.2, sy * hr * 0.6, hr * 0.6)),
                 add(hc, (hr * 0.45, sy * hr * 0.85, hr * 0.6 + ear)), hr * 0.32, 0)
    if eye:
        for sy in (-1, 1):
            ball(glow(eye), add(hc, (-hr * 0.72, sy * hr * 0.5, hr * 0.28)), hr * 0.2)
    if tail:
        chain(tail, [(L / 2 - 0.05, 0, H + 0.05), (L / 2 + 0.25, 0, H + 0.2), (L / 2 + 0.45, 0, H + 0.45)],
              leg_r * 1.1)
    return {"head": hc, "r": hr, "back": H + r * 0.9, "L": L, "H": H}


# ---------------------------------------------------------- head pieces

def horns(A, m, L=0.3, out=0.5, thick=0.3):
    hc, r = A["head"], A["r"]
    for s in (-1, 1):
        base = add(hc, (s * 0.55 * r, 0, 0.65 * r))
        tube(m, base, add(base, (s * out * L, -0.04, L)), thick * r, 0)


def ears(A, m, L=0.3, up=0.35):
    hc, r = A["head"], A["r"]
    for s in (-1, 1):
        base = add(hc, (s * 0.85 * r, 0, 0.15 * r))
        tube(m, base, add(base, (s * L, 0.03, L * up)), 0.34 * r, 0)


def hood(A, m, point=True):
    hc, r = A["head"], A["r"]
    ball(m, add(hc, (0, 0.09, 0.03)), r * 1.13)
    ball(m, (0, 0.03, hc[2] - r * 0.95), (0.36 * A["b"], 0.24, 0.16))
    if point:
        tube(m, add(hc, (0, 0.12, r * 0.85)), add(hc, (0, 0.36, r * 1.4)), r * 0.45, 0)


def helm(A, m, visor=DARK, plume=None, style="full"):
    hc, r = A["head"], A["r"]
    if style == "full":
        ball(m, hc, r * 1.07)
        if visor:
            box(visor, add(hc, (0, -r * 0.93, r * 0.08)), (r * 1.25, r * 0.4, r * 0.22))
            box(m, add(hc, (0, -r * 1.02, r * 0.08)), (r * 0.16, r * 0.3, r * 0.9))
    else:
        ball(m, add(hc, (0, 0, r * 0.45)), (r * 1.08, r * 1.08, r * 0.72))
        ring(m, add(hc, (0, 0, r * 0.32)), r * 1.0, r * 0.08)
    if plume:
        ball(plume, add(hc, (0, 0.08, r * 1.2)), (r * 0.2, r * 0.7, r * 0.42))


def hat_point(A, m, H=0.6, brim=1.5, band=None):
    hc, r = A["head"], A["r"]
    z = hc[2] + r * 0.5
    tube(m, (hc[0], hc[1], z), (hc[0], hc[1], z + 0.05), r * brim)
    tube(m, (hc[0], hc[1], z + 0.04), (hc[0], hc[1] + 0.12, z + H), r * 0.82, 0)
    if band:
        tube(band, (hc[0], hc[1], z + 0.05), (hc[0], hc[1], z + 0.12), r * 0.8, r * 0.72)
    return (hc[0], hc[1] + 0.12, z + H)


def hat_wide(A, m, band=None):
    hc, r = A["head"], A["r"]
    z = hc[2] + r * 0.5
    tube(m, (hc[0], hc[1], z), (hc[0], hc[1], z + 0.05), r * 1.75)
    tube(m, (hc[0], hc[1], z + 0.04), (hc[0], hc[1], z + r * 0.75), r * 0.8, r * 0.7)
    if band:
        tube(band, (hc[0], hc[1], z + 0.05), (hc[0], hc[1], z + 0.11), r * 0.84)


def hair(A, m, long=False):
    hc, r = A["head"], A["r"]
    ball(m, add(hc, (0, 0.08, 0.08 * r)), (1.06 * r, 1.02 * r, 1.03 * r))
    if long:
        tube(m, add(hc, (0, 0.2, 0)), add(hc, (0, 0.26, -0.62)), 0.24, 0.13)


def beard(A, m, L=0.3):
    hc, r = A["head"], A["r"]
    ball(m, add(hc, (0, -0.72 * r, -0.5 * r)), 0.5 * r)
    tube(m, add(hc, (0, -0.74 * r, -0.5 * r)), add(hc, (0, -0.8 * r, -0.5 * r - L)), 0.46 * r, 0.04)


def snout(A, m, L=0.2, rad=0.5, nose=DARK):
    hc, r = A["head"], A["r"]
    end = add(hc, (0, -0.7 * r - L, -0.28 * r))
    limb(m, add(hc, (0, -0.6 * r, -0.2 * r)), end, rad * r, rad * 0.7 * r)
    if nose:
        ball(nose, add(end, (0, -rad * 0.6 * r, 0.03)), rad * 0.32 * r)


def tusks(A, m, L=0.4):
    hc, r = A["head"], A["r"]
    for s in (-1, 1):
        tube(m, add(hc, (s * 0.32 * r, -0.86 * r, -0.5 * r)), add(hc, (s * 0.42 * r, -0.98 * r, -0.5 * r + L * r)),
             0.13 * r, 0)


def halo(A, m, up=1.5):
    hc, r = A["head"], A["r"]
    ring(m, add(hc, (0, 0, r * up)), r * 0.78, 0.035, rot=(12, 0, 0))


def crown(A, m, gem=None):
    hc, r = A["head"], A["r"]
    z = hc[2] + r * 0.62
    tube(m, (hc[0], hc[1], z), (hc[0], hc[1], z + r * 0.3), r * 0.76, r * 0.8)
    for i in range(6):
        a = 2 * pi * i / 6
        p = (hc[0] + cos(a) * r * 0.76, hc[1] + sin(a) * r * 0.76, z + r * 0.28)
        tube(m, p, add(p, (0, 0, r * 0.4)), r * 0.14, 0)
    if gem:
        ball(gem, (hc[0], hc[1] - r * 0.78, z + r * 0.15), r * 0.14)


# ---------------------------------------------------------- body pieces

def cape(A, m, collar=False):
    b = A["b"]
    ball(m, (0, 0.2 * b + 0.04, 0.66), (0.36 * b, 0.07, 0.56))
    if collar:
        hc, r = A["head"], A["r"]
        for s in (-1, 1):
            poly(m, [(s * 0.1, 0.2, 1.05), (s * 0.5 * b, 0.12, 1.1), (s * 0.42 * b, 0.1, hc[2] + r * 0.5),
                     (s * 0.12, 0.24, hc[2] + r * 0.2)])


def wings(m, z=1.0, span=0.8, h=0.6, bone=None, y=0.24):
    for s in (-1, 1):
        root, top = (s * 0.1, y, z), (s * span * 0.72, y + 0.06, z + h)
        tip, mid, low = (s * span, y + 0.08, z + h * 0.3), (s * span * 0.7, y + 0.07, z), (s * span * 0.45, y + 0.06, z - h * 0.35)
        poly(m, [root, top, tip, mid, low])
        tube(bone or m, root, top, 0.04, 0.015)
        tube(bone or m, top, tip, 0.025, 0.008)
        tube(bone or m, top, mid, 0.02, 0.008)


def tail(m, pts, r=0.05, tip=None):
    chain(m, pts, r)
    if tip:
        a, b = Vector(pts[-2]), Vector(pts[-1])
        d = (b - a).normalized() * 0.14
        tube(tip, pts[-1], tuple(b + d), r * 1.6, 0, seg=4)


def pads(A, m, s=1.0):
    b = A["b"]
    for sx in (-1, 1):
        ball(m, (sx * 0.35 * b, 0, 1.1), (0.17 * b * s, 0.16 * b * s, 0.11 * s))


def belt(A, m, z=0.62, buckle=None):
    b = A["b"]
    tube(m, (0, 0, z - 0.035), (0, 0, z + 0.035), 0.285 * b, 0.275 * b)
    if buckle:
        box(buckle, (0, -0.25 * b, z), (0.09, 0.05, 0.08))


# -------------------------------------------------------------- weapons
# Each builds at a hand anchor; `tilt` leans the top outward (degrees).

def sword(h, blade=None, hilt=GOLD, L=0.75, w=0.1, tilt=12, lean=-8):
    blade = blade or metal((215, 218, 228))
    with at(h, (lean, tilt, 0)):
        tube(hilt, (0, 0, -0.11), (0, 0, 0.07), 0.03)
        ball(hilt, (0, 0, -0.12), 0.045)
        box(hilt, (0, 0, 0.09), (w * 2.6, 0.06, 0.05))
        box(blade, (0, 0, 0.11 + L / 2), (w, 0.035, L))
        tube(blade, (0, 0, 0.11 + L), (0, 0, 0.11 + L + w * 1.2), w * 0.7, 0, seg=4, spin=0)


def axe(h, head=None, shaft=WOOD, L=0.9, double=False, tilt=14, size=0.2):
    head = head or metal()
    with at(h, (-6, tilt, 0)):
        tube(shaft, (0, 0, -0.28), (0, 0, L - 0.28), 0.032)
        z = L - 0.42
        for s in ((1, -1) if double else (1,)):
            edge = [(s * size * (0.9 + 0.5 * cos(radians(a))), 0, z + size * 1.25 * sin(radians(a)))
                    for a in range(-60, 61, 20)]
            for y in (-0.02, 0.02):
                poly(head, [(0, y, z - size * 0.3)] + [(p[0], y, p[2]) for p in edge] + [(0, y, z + size * 0.3)])
        box(head, (0, 0, z), (size * 0.5, 0.08, size * 0.7))


def club(h, m=WOOD, L=0.8, r=0.12, band=None, spikes=None, tilt=18):
    with at(h, (-6, tilt, 0)):
        tube(m, (0, 0, -0.16), (0, 0, L - 0.16), 0.04, r)
        ball(m, (0, 0, L - 0.16), r)
        if band:
            for z in (L * 0.45, L * 0.7):
                tube(band, (0, 0, z - 0.03), (0, 0, z + 0.03), r * 0.86, r * 0.92)
        if spikes:
            for i in range(6):
                a = 2 * pi * i / 6
                p = (cos(a) * r * 0.8, sin(a) * r * 0.8, L - 0.2 - 0.12 * (i % 2))
                tube(spikes, p, (p[0] * 1.9, p[1] * 1.9, p[2] + 0.03), 0.035, 0)


def mace(h, head=None, shaft=WOOD, L=0.7, tilt=14):
    head = head or metal((160, 160, 168))
    with at(h, (-6, tilt, 0)):
        tube(shaft, (0, 0, -0.16), (0, 0, L - 0.2), 0.03)
        top = (0, 0, L - 0.16)
        ball(head, top, 0.12)
        for i in range(6):
            a = 2 * pi * i / 6
            tube(head, add(top, (cos(a) * 0.08, sin(a) * 0.08, 0)), add(top, (cos(a) * 0.2, sin(a) * 0.2, 0)), 0.045, 0)
        tube(head, top, add(top, (0, 0, 0.2)), 0.045, 0)


def staff(h, shaft=WOOD, orb=None, L=1.55, orb_r=0.1, tilt=6, prongs=None):
    with at(h, (-4, tilt, 0)):
        tube(shaft, (0, 0, -0.72), (0, 0, L - 0.72), 0.032, 0.028)
        top = (0, 0, L - 0.72)
        if prongs:
            for s in (-1, 1):
                chain(prongs, [add(top, (0, 0, -0.04)), add(top, (s * 0.13, 0, 0.06)), add(top, (s * 0.09, 0, 0.2))], 0.028)
        if orb:
            ball(orb, add(top, (0, 0, orb_r * 0.9)), orb_r)
    d, lean, t = L - 0.72, radians(4), radians(tilt)  # shaft top, matching the frame above
    return add(h, (d * cos(lean) * sin(t), d * sin(lean), d * cos(lean) * cos(t)))


def spear(h, tip=None, shaft=WOOD, L=1.6, tilt=6):
    tip = tip or metal()
    with at(h, (-4, tilt, 0)):
        tube(shaft, (0, 0, -0.75), (0, 0, L - 0.75), 0.028)
        tube(tip, (0, 0, L - 0.78), (0, 0, L - 0.5), 0.07, 0, seg=4)


def pitchfork(h, tip=None, shaft=WOOD, L=1.45, tilt=6):
    tip = tip or metal()
    with at(h, (-4, tilt, 0)):
        tube(shaft, (0, 0, -0.75), (0, 0, L - 0.75), 0.028)
        z = L - 0.75
        tube(tip, (-0.13, 0, z), (0.13, 0, z), 0.022)
        for x in (-0.13, 0, 0.13):
            tube(tip, (x, 0, z), (x, 0, z + 0.26), 0.022, 0)


def pick(h, head=None, shaft=WOOD, L=0.7, tilt=16):
    head = head or metal()
    with at(h, (-6, tilt, 0)):
        tube(shaft, (0, 0, -0.2), (0, 0, L - 0.2), 0.03)
        z = L - 0.26
        for s in (-1, 1):
            chain(head, [(0, 0, z), (s * 0.16, 0, z + 0.02), (s * 0.3, 0, z - 0.08)], 0.045, 0.008)


def dagger(h, blade=None, hilt=DARK, tilt=10, L=0.32):
    sword(h, blade or metal((192, 192, 200)), hilt, L=L, w=0.075, tilt=tilt)


def bow(h, m=WOOD, R=0.5, string=(235, 235, 225), tilt=4):
    with at(h, (0, tilt, 0)):
        pts = [(0.05 + R * 0.38 * (1 - cos(radians(a))) - 0.19, -0.02, R * sin(radians(a)))
               for a in range(-75, 76, 25)]
        pts = [(-p[0], p[1], p[2]) for p in pts]
        chain(m, pts, 0.03, 0.03)
        tube(string, pts[0], pts[-1], 0.008)


def shield(h, face, rim=None, r=0.25, emblem=None, kite=False, cross=None):
    rim = rim or metal()
    c = add(h, (-0.02, -0.1, 0.02))
    rz = r * (1.3 if kite else 1.0)
    ball(rim, c, (r, 0.035, rz))
    ball(face, add(c, (0, -0.02, 0)), (r * 0.86, 0.035, rz * 0.88))
    if cross:
        box(cross, add(c, (0, -0.06, 0)), (r * 0.26, 0.02, rz * 1.2))
        box(cross, add(c, (0, -0.06, rz * 0.2)), (r * 1.1, 0.02, r * 0.26))
    elif emblem:
        ball(emblem, add(c, (0, -0.05, 0)), (r * 0.3, 0.03, r * 0.3))


def torch(h, lit=FIRE, stick=WOOD, L=0.45, size=0.12):
    with at(h, (-6, 0, 0)):
        tube(stick, (0, 0, -0.14), (0, 0, L - 0.14), 0.03, 0.04)
        flame((0, 0, L - 0.06), size, lit)


def flask(h, liquid, glass=(210, 230, 235)):
    ball(glow(liquid), add(h, (0, -0.02, 0.14)), 0.12)
    tube(glass, add(h, (0, -0.02, 0.22)), add(h, (0, -0.02, 0.36)), 0.04, 0.045)
    tube(WOOD, add(h, (0, -0.02, 0.36)), add(h, (0, -0.02, 0.4)), 0.035)


def book(h, cover, pages=(235, 228, 205), size=(0.3, 0.09, 0.36), rot=(15, 0, 8)):
    with at(add(h, (0, -0.1, 0.08)), rot):
        box(cover, (0, 0, 0), size)
        box(pages, (0.02, 0, 0), (size[0], size[1] * 0.7, size[2] * 0.9))


def whip(h, m, s=1):
    tube(WOOD, add(h, (0, 0, -0.08)), add(h, (0, 0, 0.12)), 0.035)
    chain(m, [add(h, (0, 0, 0.12)), add(h, (s * 0.18, -0.05, 0.45)), add(h, (s * 0.42, -0.05, 0.5)),
              add(h, (s * 0.55, -0.08, 0.25)), add(h, (s * 0.48, -0.1, 0.02))], 0.03, 0.01)


def crenels(m, loc, w, d, n=4, s=0.16, h=0.16):
    """Battlements around the top edge of a w x d footprint centred at loc."""
    x0, y0, z = loc
    for i in range(n):
        t = -0.5 + (i + 0.5) / n
        for sy in (-1, 1):
            box(m, (x0 + t * w, y0 + sy * (d / 2 - s / 2), z + h / 2), (w / n * 0.55, s, h))
        for sx in (-1, 1):
            box(m, (x0 + sx * (w / 2 - s / 2), y0 + t * d, z + h / 2), (s, d / n * 0.55, h))
