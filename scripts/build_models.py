"""Build Deep Dominion's unit, building and projectile models.

Run headless with Blender 5.0 from the project root:

    & "C:\\Program Files\\Blender Foundation\\Blender 5.0\\blender.exe" -b --factory-startup `
        -P scripts/build_models.py -- [options]

Options (after the bare `--`):
    --category monsters,heroes,buildings,projectiles   limit to categories
    --only orc,knight                                  limit to model names
    --out assets                                       asset root to write into
    --sheet <file.png>                                 also write a contact sheet
    --glb <dir>                                        also export each model as .glb

Each model in `blender_models/` is built from mesh primitives and written out
twice:

* `assets/models/<category>/<name>.mesh` - the geometry the game draws in its
  3D world. Shading is baked into vertex colours because macroquad's default
  pipeline has no lighting. See `export_mesh` for the format.
* a PNG portrait on the sprite path the game already used, for 2D UI (the
  minion held on the cursor) and as the fallback if a mesh is missing. It is
  rendered with a fixed orthographic camera at 4x, outlined, given a ground
  shadow and downsampled (64px units and buildings, 32px projectiles).
"""

import argparse
import os
import struct
import sys
import tempfile
from math import cos, pi, radians, sin

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blender_models import buildings, heroes, kit, monsters, projectiles  # noqa: E402,F401
from blender_models.registry import MODELS  # noqa: E402

SUPER = 4  # supersampling factor
OUTLINE_RGB = (0.07, 0.05, 0.09)

CATEGORIES = {
    "monsters": dict(dir="sprites/monsters", size=64, frame=2.3, ground=7 / 64, elev=18,
                     fit="shrink", shadow=True, outline=3, prefix="", mesh_scale=0.55),
    "heroes": dict(dir="sprites/heroes", size=64, frame=2.3, ground=7 / 64, elev=18,
                   fit="shrink", shadow=True, outline=3, prefix="", mesh_scale=0.55),
    "buildings": dict(dir="tiles/hero_buildings", size=64, frame=2.5, ground=7 / 64, elev=24,
                      fit="fill", shadow=True, outline=3, prefix="", mesh_scale=None),
    "projectiles": dict(dir="sprites/projectiles", size=32, frame=1.0, ground=0.5, elev=0,
                        fit="fill", shadow=False, outline=2, prefix="projectile_", mesh_scale=0.5),
}


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="build_models.py")
    p.add_argument("--category", default="")
    p.add_argument("--only", default="")
    p.add_argument("--out", default="assets")
    p.add_argument("--sheet", default="")
    p.add_argument("--glb", default="")
    return p.parse_args(argv)


def setup_scene():
    scene = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = 32
    else:
        try:
            scene.eevee.taa_render_samples = 32
        except Exception:
            pass
    scene.render.film_transparent = True
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "Standard"
    try:
        scene.view_settings.look = "None"
    except Exception:
        pass
    settings = scene.render.image_settings
    try:
        settings.media_type = "IMAGE"
    except Exception:
        pass
    settings.file_format = "PNG"
    settings.color_mode = "RGBA"
    settings.color_depth = "8"

    world = bpy.data.worlds.new("world")
    if world.node_tree is None:
        world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.62, 0.66, 0.8, 1.0)
    bg.inputs[1].default_value = 0.34
    scene.world = world

    rig = bpy.data.collections.new("rig")
    scene.collection.children.link(rig)
    # (travel direction, strength, colour): key from upper left, cool fill, warm rim.
    for direction, strength, colour in (
        ((0.55, 0.7, -0.75), 2.5, (1.0, 0.96, 0.9)),
        ((-0.8, 0.5, -0.25), 0.7, (0.75, 0.82, 1.0)),
        ((-0.2, -0.9, -0.5), 1.4, (1.0, 0.85, 0.7)),
    ):
        data = bpy.data.lights.new("sun", "SUN")
        data.energy = strength
        data.color = colour
        data.angle = radians(12)
        ob = bpy.data.objects.new("sun", data)
        ob.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
        rig.objects.link(ob)

    cam_data = bpy.data.cameras.new("cam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("cam", cam_data)
    rig.objects.link(cam)
    scene.camera = cam

    models = bpy.data.collections.new("model")
    scene.collection.children.link(models)
    return scene, cam, models


def aim_camera(scene, cam, cfg):
    e = radians(cfg["elev"])
    forward = Vector((0, cos(e), -sin(e)))
    up = Vector((0, sin(e), cos(e)))
    cam.data.ortho_scale = cfg["frame"]
    cam.location = -forward * 12 + up * (cfg["frame"] * (0.5 - cfg["ground"]))
    cam.rotation_euler = forward.to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x = scene.render.resolution_y = cfg["size"] * SUPER


def clear_models(coll):
    for ob in list(coll.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)


def fit_root(root, coll, cam, cfg, design_scale):
    """Scale the model about its ground origin so it sits inside the frame.

    Anything reaching toward the camera (a spider's legs, a building's front
    step) projects below the ground origin, so the origin is first lifted just
    far enough to keep that inside the frame. Returns the model's half-width in
    camera units and the ground line as a fraction of frame height (both for
    the ground shadow).
    """
    root.location = (0, 0, 0)
    root.scale = (design_scale,) * 3
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    origin_y = (inv @ Vector((0, 0, 0))).y
    half = cfg["frame"] / 2
    pad = cfg["frame"] * 2.5 / cfg["size"]
    pts = []
    for ob in coll.objects:
        if ob.type == "MESH":
            for corner in ob.bound_box:
                p = inv @ (ob.matrix_world @ Vector(corner))
                pts.append((p.x, p.y - origin_y))

    below = max(0.0, -min(dy for _, dy in pts))
    lift = min(max(0.0, below - (origin_y + half - pad)), cfg["frame"] * 0.3)
    root.location = cam.matrix_world.to_3x3() @ Vector((0, lift, 0))
    origin_y += lift

    limit = 1e9
    for x, dy in pts:
        if abs(x) > 1e-6:
            limit = min(limit, (half - pad) / abs(x))
        if dy > 1e-6:
            limit = min(limit, (half - pad - origin_y) / dy)
        elif dy < -1e-6:
            limit = min(limit, (-half + pad - origin_y) / dy)
    factor = limit if cfg["fit"] == "fill" else min(1.0, limit)
    root.scale = (design_scale * factor,) * 3
    bpy.context.view_layer.update()
    return max(abs(x) for x, _ in pts) * factor, (origin_y + half) / cfg["frame"]


# Baked light. The vertical term is the same whichever way a unit turns; the
# small horizontal term (from the model's front-left) is what separates the
# faces of a box, and matters most for buildings, which never turn.
LIGHT_SIDE = Vector((-0.53, -0.85, 0.0))
MESH_MAGIC = b"DDM1"
MAX_VERTS, MAX_INDICES = 20000, 60000  # the game sizes its draw buffers to these


def shade(rgb, kind, normal, height, side_weight):
    if kind == "glow":
        return rgb
    f = 0.56 + 0.34 * normal.z + side_weight * normal.dot(LIGHT_SIDE)
    if kind == "metal":
        f += 0.3 * max(normal.z, 0.0) ** 3
    f *= 0.8 + 0.2 * min(1.0, max(0.0, height) / 0.6)  # settle into the floor
    return tuple(min(255, max(0, round(c * f))) for c in rgb)


def export_mesh(root, coll, spec, category, path):
    """Write the model as a `.mesh` the game loads.

    Layout, little-endian: b"DDM1", u32 vertex count, u32 index count, then
    per vertex 3 x f32 position + 4 x u8 RGBA, then u16 triangle indices.
    Positions are in game space: Y up, one unit per tile, feet on y=0, facing
    +Z. Units are scaled by a fixed factor so their relative sizes survive;
    buildings are normalised to a one-tile footprint centred on the origin.
    """
    cfg = CATEGORIES[category]
    root.location = (0, 0, 0)
    root.rotation_euler = (0, 0, radians(spec["forward"]))
    root.scale = (spec["scale"],) * 3
    bpy.context.view_layer.update()

    side_weight = 0.2 if category == "buildings" else 0.12
    alpha = round(255 * spec["alpha"])
    corners = []  # (world position, colour)
    for ob in coll.objects:
        if ob.type != "MESH":
            continue
        me, world = ob.data, ob.matrix_world
        normal_matrix = world.to_3x3().inverted_safe().transposed()
        material = me.materials[0]
        rgb, kind = tuple(material["dd_rgb"]), material["dd_kind"]
        me.calc_loop_triangles()
        normals = me.corner_normals
        for tri in me.loop_triangles:
            for loop, vert in zip(tri.loops, tri.vertices):
                p = world @ me.vertices[vert].co
                n = (normal_matrix @ normals[loop].vector).normalized()
                corners.append((p, shade(rgb, kind, n, p.z / spec["scale"], side_weight) + (alpha,)))

    xs, ys = [p.x for p, _ in corners], [p.y for p, _ in corners]
    if cfg["mesh_scale"] is None:  # one-tile footprint
        scale = 0.96 / max(max(xs) - min(xs), max(ys) - min(ys))
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    else:
        scale, cx, cy = cfg["mesh_scale"], 0.0, 0.0

    verts, lookup, indices = [], {}, []
    for p, colour in corners:
        # Blender (x, y, z) with Z up -> game (x, z, -y) with Y up.
        key = (round((p.x - cx) * scale, 4), round(p.z * scale, 4), round(-(p.y - cy) * scale, 4)) + colour
        if key not in lookup:
            lookup[key] = len(verts)
            verts.append(key)
        indices.append(lookup[key])

    if cfg["shadow"] and category != "buildings":  # soft blob to ground the unit
        radius = min(0.3, max(0.14, 0.42 * scale * max(max(xs) - min(xs), max(ys) - min(ys))))
        centre = len(verts)
        verts.append((0.0, 0.02, 0.0, 0, 0, 0, 120))
        for i in range(12):
            a = i * pi / 6
            verts.append((round(cos(a) * radius, 4), 0.02, round(sin(a) * radius, 4), 0, 0, 0, 0))
        for i in range(12):
            indices += [centre, centre + 1 + i, centre + 1 + (i + 1) % 12]

    if len(verts) >= MAX_VERTS or len(indices) >= MAX_INDICES:
        raise SystemExit("%s is too dense for the game's draw buffers: %d vertices, %d indices"
                         % (path, len(verts), len(indices)))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(MESH_MAGIC + struct.pack("<II", len(verts), len(indices)))
        for v in verts:
            f.write(struct.pack("<3f4B", *v))
        f.write(struct.pack("<%dH" % len(indices), *indices))
    return len(verts), len(indices) // 3


def read_pixels(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    arr = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(arr)
    bpy.data.images.remove(img)
    return arr.reshape(h, w, 4)  # rows run bottom-up


def write_pixels(arr, path):
    h, w = arr.shape[:2]
    img = bpy.data.images.new("out", w, h, alpha=True)
    img.pixels.foreach_set(np.clip(arr, 0, 1).astype(np.float32).ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def over(top_rgb, top_a, bot_rgb, bot_a):
    """Premultiplied 'over'."""
    return top_rgb + bot_rgb * (1 - top_a), top_a + bot_a * (1 - top_a)


def finish_sprite(px, cfg, alpha, shadow_half_px, ground):
    """Outline, ground shadow and downsample a supersampled render."""
    h, w = px.shape[:2]
    a = px[..., 3:4] * alpha
    rgb = px[..., :3] * a

    # Dark outline: dilate the silhouette by a small disc.
    radius = cfg["outline"]
    solid = px[..., 3]
    grown = solid.copy()
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            if dx * dx + dy * dy <= radius * radius + 1:
                grown = np.maximum(grown, np.roll(np.roll(solid, dy, axis=0), dx, axis=1))
    line_a = (grown * 0.92 * alpha)[..., None]
    line_rgb = np.array(OUTLINE_RGB, dtype=np.float32) * line_a
    rgb, a = over(rgb, a, line_rgb, line_a)

    if cfg["shadow"]:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        cx, cy = w / 2, ground * h
        rx = float(np.clip(shadow_half_px * 0.85, w * 0.12, w * 0.44))
        ry = rx * 0.3
        d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        sh_a = (np.clip(1.15 - d, 0, 1) * 0.5)[..., None]
        rgb, a = over(rgb, a, np.zeros_like(rgb), sh_a)

    size = cfg["size"]
    rgb = rgb.reshape(size, SUPER, size, SUPER, 3).mean(axis=(1, 3))
    a = a.reshape(size, SUPER, size, SUPER, 1).mean(axis=(1, 3))
    out = np.zeros((size, size, 4), dtype=np.float32)
    out[..., :3] = np.where(a > 1e-4, rgb / np.maximum(a, 1e-4), 0)
    out[..., 3:4] = a
    return out


def write_sheet(sprites, path):
    """Contact sheet of every built sprite at 3x on a dungeon-floor grey."""
    scale, cell, cols = 3, 64 * 3 + 8, 10
    rows = (len(sprites) + cols - 1) // cols
    sheet = np.zeros((rows * cell, cols * cell, 4), dtype=np.float32)
    sheet[..., :3] = (0.26, 0.23, 0.22)
    sheet[..., 3] = 1.0
    for i, sprite in enumerate(sprites):
        big = np.repeat(np.repeat(sprite, scale, axis=0), scale, axis=1)
        if big.shape[0] < 64 * scale:  # projectiles: double again
            big = np.repeat(np.repeat(big, 2, axis=0), 2, axis=1)
        r, c = rows - 1 - i // cols, i % cols
        y, x = r * cell + 4, c * cell + 4
        region = sheet[y:y + big.shape[0], x:x + big.shape[1], :3]
        region[:] = big[..., :3] * big[..., 3:4] + region * (1 - big[..., 3:4])
    write_pixels(sheet, path)


def main():
    args = parse_args()
    cats = [c for c in args.category.split(",") if c]
    only = [n for n in args.only.split(",") if n]
    todo = [(key, spec) for key, spec in MODELS.items()
            if (not cats or key[0] in cats) and (not only or key[1] in only)]
    if not todo:
        raise SystemExit("No models match the given --category/--only filters.")

    scene, cam, coll = setup_scene()
    print("Render engine:", scene.render.engine)
    out_root = os.path.abspath(args.out)
    sprites = []
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, "render.png")
        for (category, name), spec in todo:
            cfg = CATEGORIES[category]
            aim_camera(scene, cam, cfg)
            clear_models(coll)
            root = kit.begin(coll)
            spec["fn"]()
            mesh_path = os.path.join(out_root, "models", category, name + ".mesh")
            nverts, ntris = export_mesh(root, coll, spec, category, mesh_path)
            root.rotation_euler = (0, 0, radians(spec["yaw"]))
            half_width, ground = fit_root(root, coll, cam, cfg, spec["scale"])

            if args.glb:
                os.makedirs(os.path.join(args.glb, category), exist_ok=True)
                bpy.ops.export_scene.gltf(
                    filepath=os.path.join(args.glb, category, name + ".glb"),
                    export_format="GLB", export_cameras=False, export_lights=False)

            scene.render.filepath = raw
            bpy.ops.render.render(write_still=True)
            px_per_unit = cfg["size"] * SUPER / cfg["frame"]
            sprite = finish_sprite(read_pixels(raw), cfg, spec["alpha"], half_width * px_per_unit, ground)
            target = os.path.join(out_root, cfg["dir"], cfg["prefix"] + name + ".png")
            os.makedirs(os.path.dirname(target), exist_ok=True)
            write_pixels(sprite, target)
            sprites.append(sprite)
            print("built %s/%s (%d vertices, %d triangles)" % (category, name, nverts, ntris))
    if args.sheet:
        write_sheet(sprites, os.path.abspath(args.sheet))
    print("Done: %d models." % len(todo))


main()
