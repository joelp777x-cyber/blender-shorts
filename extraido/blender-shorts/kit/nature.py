"""Living things for the world: real grass blades, leafy trees, bushes and clouds."""
import math
import random
import bmesh
import bpy
import numpy as np
from .build import rgb, mat, cylinder, _nodes

LAWNS = []  # every lawn asked for, so the scene can be handed to another renderer


def grass(name="grass", area=(-5, -5, 5, 5), per_m2=3000, height=0.07, colour="#6f9a3c", shade="#27401a",
          holes=(), seed=1, at_z=0.0, blade=0.0045, patchy=0.6, dry=0.07):
    """A lawn of real blades (each one a small bent leaf), so light and shadows catch it.

    area: (x min, y min, x max, y max). holes: areas of the same form to leave bare (a path, a house).
    per_m2: 3000 to 5000 for a real lawn right in front of the camera, 800 to 1500 a few metres away,
            200 to 400 far away. Keep big lawns in pieces: thick near the camera, thin far off.
    blade: width of one blade in metres (0.0045 is real; 0.011 is a chunky cartoon lawn).
    patchy: 0..1, how uneven the lawn is (longer and shorter, lighter and darker patches). Real lawns are uneven.
    dry: share of blades that are yellow-brown.
    For a cartoon lawn: colour="#58b530", shade="#1d5c1a", blade=0.011, patchy=0, per_m2=1500, height=0.09.
    """
    LAWNS.append(dict(area=list(area), per_m2=per_m2, height=height, colour=colour, shade=shade,
                      holes=[list(h) for h in holes], seed=seed, blade=blade, patchy=patchy, dry=dry))
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = area
    count = int((x1 - x0) * (y1 - y0) * per_m2)
    px = rng.uniform(x0, x1, count)
    py = rng.uniform(y0, y1, count)
    keep = np.ones(count, dtype=bool)
    for hx0, hy0, hx1, hy1 in holes:
        keep &= ~((px > hx0) & (px < hx1) & (py > hy0) & (py < hy1))
    px, py = px[keep], py[keep]
    n = len(px)
    # Slow waves across the lawn: where they are high the grass is longer and greener.
    wave = (np.sin(px * 1.3 + 0.7 * seed) * np.cos(py * 0.9 + 1.9) + np.sin(px * 0.37 + py * 0.53 + seed)
            + 0.6 * np.sin(px * 3.1 - py * 2.3)) / 2.6
    lush = 1.0 + patchy * 0.45 * wave
    yaw = rng.uniform(0, 2 * math.pi, n)
    tall = height * rng.uniform(0.5, 1.4, n) * lush
    wide = blade * rng.uniform(0.7, 1.3, n)
    lean = tall * rng.uniform(0.15, 0.75, n)
    lean_way = rng.uniform(0, 2 * math.pi, n)
    dx, dy = np.cos(yaw) * wide / 2, np.sin(yaw) * wide / 2
    lx, ly = np.cos(lean_way) * lean, np.sin(lean_way) * lean

    co = np.zeros((n, 5, 3), dtype=np.float32)
    co[:, 0] = np.stack([px - dx, py - dy, np.full(n, at_z)], axis=1)
    co[:, 1] = np.stack([px + dx, py + dy, np.full(n, at_z)], axis=1)
    co[:, 2] = np.stack([px - dx * 0.7 + lx * 0.35, py - dy * 0.7 + ly * 0.35, at_z + tall * 0.55], axis=1)
    co[:, 3] = np.stack([px + dx * 0.7 + lx * 0.35, py + dy * 0.7 + ly * 0.35, at_z + tall * 0.55], axis=1)
    co[:, 4] = np.stack([px + lx, py + ly, at_z + tall], axis=1)

    base = np.arange(n, dtype=np.int32)[:, None] * 5
    corners = (base + np.array([0, 1, 3, 0, 3, 2, 2, 3, 4], dtype=np.int32)[None, :]).ravel()

    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(n * 5)
    mesh.vertices.foreach_set("co", co.ravel())
    mesh.loops.add(len(corners))
    mesh.loops.foreach_set("vertex_index", corners)
    mesh.polygons.add(n * 3)
    mesh.polygons.foreach_set("loop_start", np.arange(0, n * 9, 3, dtype=np.int32))
    mesh.polygons.foreach_set("loop_total", np.full(n * 3, 3, dtype=np.int32))
    mesh.update(calc_edges=True)

    light, dark = np.array(rgb(colour)), np.array(rgb(shade))
    blade_tint = (rng.uniform(0.7, 1.25, n) * (1.0 + patchy * 0.3 * wave))[:, None]
    is_dry = rng.uniform(0, 1, (n, 1)) < dry
    tip = light * blade_tint
    tip = np.where(is_dry, tip * np.array([1.55, 1.15, 0.55, 1.0]), tip)
    colours = np.zeros((n, 5, 4), dtype=np.float32)
    colours[:, 0] = colours[:, 1] = dark
    colours[:, 2] = colours[:, 3] = dark * 0.45 + tip * 0.55
    colours[:, 4] = tip
    colours[:, :, 3] = 1.0
    tint = mesh.color_attributes.new("tint", "FLOAT_COLOR", "POINT")
    tint.data.foreach_set("color", colours.ravel())

    material = bpy.data.materials.new(name + " blades")
    tree_, bsdf = _nodes(material)
    attribute = tree_.nodes.new("ShaderNodeAttribute")
    attribute.attribute_name = "tint"
    tree_.links.new(attribute.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.5
    bsdf.inputs["Sheen Weight"].default_value = 0.3      # the soft shine of a lawn seen at a low angle
    try:
        bsdf.inputs["Transmission Weight"].default_value = 0.0
        bsdf.inputs["Subsurface Weight"].default_value = 0.15   # light glows a little through thin blades
        bsdf.inputs["Subsurface Radius"].default_value = (0.02, 0.04, 0.01)
        bsdf.inputs["Subsurface Scale"].default_value = 0.05
    except KeyError:
        pass
    mesh.materials.append(material)
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob["kit_ignore"] = True  # the checks see through grass
    return ob


def _clump(name, radius, at, material, rng, rough=0.22, squash=(1, 1, 0.8)):
    """A faceted lump: every facet catches the sun differently, which reads as leaves."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radius)
    for v in bm.verts:
        v.co *= 1 + rng.uniform(-rough, rough)
        v.co.x *= squash[0]
        v.co.y *= squash[1]
        v.co.z *= squash[2]
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = at
    ob.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
    return ob


def _leaf_materials(name, colour):
    base = rgb(colour)
    made = []
    for i, factor in enumerate((0.7, 1.0, 1.3)):
        shade = tuple(min(1.0, (c ** (1 / 2.2)) * factor) for c in base[:3])
        made.append(mat(f"{name} leaves {i}", shade, rough=0.6, bump=0.5, bump_size=0.08, mottle=0.5))
    return made


def tree(name, at=(0, 0), height=6.0, crown=2.4, colour="#3f9a2c", trunk="#5b3d24", seed=1):
    """A leafy tree: a bark trunk and a crown of many faceted leaf clumps."""
    rng = random.Random(seed)
    bark = mat(f"{name} bark", trunk, rough=0.9, bump=0.9, bump_size=0.04, mottle=0.6)
    cylinder(f"{name} trunk", 0.09 * crown + 0.1, height - crown * 0.9, at=(at[0], at[1], 0), material=bark, top_radius=0.05 * crown + 0.05, sides=12)
    leaves = _leaf_materials(name, colour)
    top = height - crown * 0.75
    parts = []
    for i in range(22):
        a, b = rng.uniform(0, 2 * math.pi), rng.uniform(-0.5, 1.0)
        reach = crown * rng.uniform(0.25, 0.95) * math.cos(b * 0.9)
        spot = (at[0] + reach * math.cos(a), at[1] + reach * math.sin(a), top + crown * 0.75 * math.sin(b))
        parts.append(_clump(f"{name} clump {i}", crown * rng.uniform(0.32, 0.55), spot, rng.choice(leaves), rng))
    return parts


def bush(name, at=(0, 0), size=0.7, colour="#2f8a2a", seed=1):
    """A round bush made of leaf clumps."""
    rng = random.Random(seed)
    leaves = _leaf_materials(name, colour)
    return [_clump(f"{name} clump {i}", size * rng.uniform(0.45, 0.7),
                   (at[0] + rng.uniform(-0.5, 0.5) * size, at[1] + rng.uniform(-0.4, 0.4) * size, size * rng.uniform(0.35, 0.75)),
                   rng.choice(leaves), rng, rough=0.18) for i in range(7)]


def clouds(count=7, distance=(90, 260), height=(45, 90), spread=220, seed=3, size=14):
    """Puffy white clouds, far away and high, in front of where the camera looks (+y)."""
    rng = random.Random(seed)
    white = mat("cloud", "#ffffff", rough=1.0, glow=0.55)
    made = []
    for c in range(count):
        cx, cy, cz = rng.uniform(-spread, spread), rng.uniform(*distance), rng.uniform(*height)
        big = size * rng.uniform(0.7, 1.6)
        for i in range(rng.randint(5, 8)):
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=big * rng.uniform(0.45, 1.0))
            mesh = bpy.data.meshes.new(f"cloud {c} {i}")
            bm.to_mesh(mesh)
            bm.free()
            mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
            mesh.materials.append(white)
            ob = bpy.data.objects.new(f"cloud {c} {i}", mesh)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = (cx + rng.uniform(-1.6, 1.6) * big, cy + rng.uniform(-0.4, 0.4) * big, cz + rng.uniform(-0.15, 0.3) * big)
            ob.scale = (1.3, 1.0, 0.62)
            ob.visible_shadow = False
            made.append(ob)
    return made


def rain(name="rain", area=(-8, -6, 8, 10), top=9.0, per_m2=14, length=0.28, speed=9.0, slant=(0.12, 0.0),
         colour="#cbd8dc", seed=7, strength=0.5):
    """Falling rain: thin pale streaks all through `area` (x min, y min, x max, y max), from the ground up to `top`.

    per_m2: streaks above each square metre of ground (14 is steady rain, 30 a downpour).
    speed: metres a second. slant: how far a streak leans in x and y for every metre it falls (wind).
    Keep the area just a little bigger than what the cameras see.
    """
    from .stage import frame
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = area
    n = int((x1 - x0) * (y1 - y0) * per_m2)
    px, py = rng.uniform(x0, x1, n), rng.uniform(y0, y1, n)
    pz = rng.uniform(0, top, n)
    long = length * rng.uniform(0.6, 1.3, n)
    w = 0.0022
    # Two stacked copies, so the sheet can slide down by `top` and start again without a jump.
    px, py, long = np.tile(px, 2), np.tile(py, 2), np.tile(long, 2)
    pz = np.concatenate([pz, pz + top])
    m = 2 * n
    co = np.zeros((m, 8, 3), dtype=np.float32)
    for k, (ax, ay) in enumerate(((w, 0), (0, w))):          # two crossed strips: visible from every side
        for j, (side, end) in enumerate(((-1, 0), (1, 0), (1, 1), (-1, 1))):
            co[:, k * 4 + j, 0] = px + side * ax + end * long * slant[0]
            co[:, k * 4 + j, 1] = py + side * ay + end * long * slant[1]
            co[:, k * 4 + j, 2] = pz + end * long
    corners = (np.arange(m, dtype=np.int32)[:, None] * 8 + np.arange(8, dtype=np.int32)[None, :]).ravel()
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(m * 8)
    mesh.vertices.foreach_set("co", co.ravel())
    mesh.loops.add(m * 8)
    mesh.loops.foreach_set("vertex_index", corners)
    mesh.polygons.add(m * 2)
    mesh.polygons.foreach_set("loop_start", np.arange(0, m * 8, 4, dtype=np.int32))
    mesh.polygons.foreach_set("loop_total", np.full(m * 2, 4, dtype=np.int32))
    mesh.update(calc_edges=True)
    material = bpy.data.materials.new(name)
    tree_, bsdf = _nodes(material)
    bsdf.inputs["Base Color"].default_value = rgb(colour)
    bsdf.inputs["Emission Color"].default_value = rgb(colour)
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Alpha"].default_value = 0.45
    try:
        material.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        pass
    material["kit_kind"] = "rain"
    material["kit_colour"] = colour
    mesh.materials.append(material)
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = False
    ob["kit_see_through"] = True
    scene = bpy.context.scene
    for f in range(scene.frame_start, scene.frame_end + 1):
        ob.location = (0, 0, -(((f - 1) / scene.render.fps * speed) % top))
        ob.keyframe_insert("location", frame=f)
    return ob
