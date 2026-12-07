"""Building blocks: materials and simple shapes. Every shape's origin is at the centre of its base."""
import math
import os
import warnings
import bmesh
import bpy


# ---------- colour ----------

def rgb(colour):
    """'#e8a33d' or (r, g, b) in 0..1 as seen on screen -> the linear colour Blender wants."""
    if isinstance(colour, str):
        h = colour.lstrip("#")
        colour = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (lin(colour[0]), lin(colour[1]), lin(colour[2]), 1.0)


# ---------- materials ----------

def _nodes(material):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            material.use_nodes = True
        except AttributeError:
            pass
    tree = material.node_tree
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    return tree, bsdf


def mat(name, colour, rough=0.5, metal=0.0, coat=0.0, glow=0.0, glow_colour=None,
        soft=0.0, bump=0.0, bump_size=0.05, mottle=0.0):
    """A material.

    rough: 0 mirror .. 1 chalk.  coat: clear glossy layer (toy plastic = 0.6).
    glow: light it gives off (a lit window = 3, a lamp bulb = 20).
    soft: light gets under the surface (skin, wax, bread = 0.2).
    bump: fine surface grain so light catches it; bump_size is the grain size in metres.
    mottle: 0..1 uneven colour, so big surfaces do not look like flat paint.
    """
    material = bpy.data.materials.new(name)
    tree, bsdf = _nodes(material)
    base = rgb(colour)
    bsdf.inputs["Base Color"].default_value = base
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Coat Roughness"].default_value = 0.12
    bsdf.inputs["Emission Color"].default_value = rgb(glow_colour) if glow_colour else base
    bsdf.inputs["Emission Strength"].default_value = glow
    if soft:
        bsdf.inputs["Subsurface Weight"].default_value = soft
        bsdf.inputs["Subsurface Radius"].default_value = (0.08, 0.04, 0.02)
        bsdf.inputs["Subsurface Scale"].default_value = 0.2
    if bump or mottle:
        coords = tree.nodes.new("ShaderNodeTexCoord")
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.0 / max(bump_size, 1e-4)
        noise.inputs["Detail"].default_value = 6.0
        tree.links.new(coords.outputs["Object"], noise.inputs["Vector"])
        if bump:
            bump_node = tree.nodes.new("ShaderNodeBump")
            bump_node.inputs["Strength"].default_value = bump
            bump_node.inputs["Distance"].default_value = bump_size * 0.5
            tree.links.new(noise.outputs["Fac"], bump_node.inputs["Height"])
            tree.links.new(bump_node.outputs["Normal"], bsdf.inputs["Normal"])
        if mottle:
            big = tree.nodes.new("ShaderNodeTexNoise")
            big.inputs["Scale"].default_value = 0.25 / max(bump_size, 1e-4)
            big.inputs["Detail"].default_value = 3.0
            tree.links.new(coords.outputs["Object"], big.inputs["Vector"])
            ramp = tree.nodes.new("ShaderNodeMix")
            ramp.data_type = "RGBA"
            dark = tuple(c * (1 - 0.55 * mottle) for c in base[:3]) + (1.0,)
            ramp.inputs["A"].default_value = dark
            ramp.inputs["B"].default_value = base
            tree.links.new(big.outputs["Fac"], ramp.inputs["Factor"])
            tree.links.new(ramp.outputs["Result"], bsdf.inputs["Base Color"])
    material["kit_kind"] = "plain"
    material["kit_colour"] = colour if isinstance(colour, str) else list(colour)
    material["kit_glow"] = glow
    return material


def mat_water(name="water", tint="#1a2228"):
    """Standing water (a puddle, a harbour): dark, mirror-smooth, a little see-through."""
    material = bpy.data.materials.new(name)
    tree, bsdf = _nodes(material)
    bsdf.inputs["Base Color"].default_value = rgb(tint)
    bsdf.inputs["Roughness"].default_value = 0.02
    bsdf.inputs["Alpha"].default_value = 0.82
    try:
        material.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        pass
    material["kit_kind"] = "water"
    material["kit_colour"] = tint
    return material


def puddle(name, at=(0, 0), size=(1.2, 0.8), seed=1, material=None, lift=0.004):
    """A puddle: an uneven flat pool lying just above the ground. size = (across x, across y) in metres."""
    import random
    rng = random.Random(seed)
    bm = bmesh.new()
    count = 40
    wobble = [rng.uniform(0.72, 1.0) for _ in range(8)]
    ring = []
    for i in range(count):
        a = 2 * math.pi * i / count
        k = i * 8 / count
        r = wobble[int(k) % 8] * (1 - (k % 1)) + wobble[(int(k) + 1) % 8] * (k % 1)
        ring.append(bm.verts.new((size[0] / 2 * r * math.cos(a), size[1] / 2 * r * math.sin(a), 0)))
    bm.faces.new(ring)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material or mat_water())
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (at[0], at[1], lift)
    ob["kit_see_through"] = True
    return ob


def mat_glass(name, tint="#dfeaf0", rough=0.0):
    """Clear window glass: it reflects the sky and you can see what is behind it."""
    material = bpy.data.materials.new(name)
    tree, bsdf = _nodes(material)
    bsdf.inputs["Base Color"].default_value = rgb(tint)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["IOR"].default_value = 1.5
    material["kit_kind"] = "glass"
    material["kit_colour"] = tint
    return material


def mat_bricks(name, colour, mortar="#b9ad9c", brick=(0.42, 0.14), rough=0.85, depth=0.6):
    """A wall of bricks (or planks, or tiles): brick = (width, height) in metres."""
    material = bpy.data.materials.new(name)
    tree, bsdf = _nodes(material)
    coords = tree.nodes.new("ShaderNodeTexCoord")
    bricks = tree.nodes.new("ShaderNodeTexBrick")
    base = rgb(colour)
    bricks.inputs["Color1"].default_value = base
    bricks.inputs["Color2"].default_value = tuple(c * 0.72 for c in base[:3]) + (1.0,)
    bricks.inputs["Mortar"].default_value = rgb(mortar)
    bricks.inputs["Scale"].default_value = 1.0
    bricks.inputs["Mortar Size"].default_value = 0.012
    bricks.inputs["Brick Width"].default_value = brick[0]
    bricks.inputs["Row Height"].default_value = brick[1]
    # The brick pattern is drawn on a flat (across, up) sheet. Across = x + y and up = z,
    # so every upright wall gets real bricks whichever way it faces.
    split = tree.nodes.new("ShaderNodeSeparateXYZ")
    across = tree.nodes.new("ShaderNodeMath")
    across.operation = "ADD"
    sheet = tree.nodes.new("ShaderNodeCombineXYZ")
    tree.links.new(coords.outputs["Object"], split.inputs[0])
    tree.links.new(split.outputs["X"], across.inputs[0])
    tree.links.new(split.outputs["Y"], across.inputs[1])
    tree.links.new(across.outputs[0], sheet.inputs["X"])
    tree.links.new(split.outputs["Z"], sheet.inputs["Y"])
    tree.links.new(sheet.outputs[0], bricks.inputs["Vector"])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = depth
    bump.inputs["Distance"].default_value = 0.02
    tree.links.new(bricks.outputs["Fac"], bump.inputs["Height"])
    bump.invert = True
    tree.links.new(bricks.outputs["Color"], bsdf.inputs["Base Color"])
    tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = rough
    material["kit_kind"] = "bricks"
    material["kit_colour"], material["kit_mortar"], material["kit_brick"] = colour, mortar, list(brick)
    return material


def mat_cobbles(name, colour, stone=0.22, rough=0.7, depth=1.0):
    """Rounded stones for a street or path: stone = size of one stone in metres."""
    material = bpy.data.materials.new(name)
    tree, bsdf = _nodes(material)
    coords = tree.nodes.new("ShaderNodeTexCoord")
    cells = tree.nodes.new("ShaderNodeTexVoronoi")
    cells.feature = "F1"
    cells.inputs["Scale"].default_value = 1.0 / stone
    tree.links.new(coords.outputs["Object"], cells.inputs["Vector"])
    base = rgb(colour)
    mix = tree.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = tuple(c * 1.15 for c in base[:3]) + (1.0,)
    mix.inputs["B"].default_value = tuple(c * 0.3 for c in base[:3]) + (1.0,)
    edge = tree.nodes.new("ShaderNodeMapRange")  # dark only in the gaps between stones
    edge.inputs["From Min"].default_value = 0.45
    edge.inputs["From Max"].default_value = 0.75
    tree.links.new(cells.outputs["Distance"], edge.inputs["Value"])
    tree.links.new(edge.outputs[0], mix.inputs["Factor"])
    # Each stone a little lighter or darker than its neighbour (brightness only, never rainbow colours).
    grey = tree.nodes.new("ShaderNodeRGBToBW")
    tree.links.new(cells.outputs["Color"], grey.inputs[0])
    shade = tree.nodes.new("ShaderNodeMapRange")
    shade.inputs["To Min"].default_value = 0.6
    shade.inputs["To Max"].default_value = 1.15
    tree.links.new(grey.outputs[0], shade.inputs["Value"])
    tint = tree.nodes.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 1.0
    tree.links.new(mix.outputs["Result"], tint.inputs["A"])
    tree.links.new(shade.outputs[0], tint.inputs["B"])
    tree.links.new(tint.outputs["Result"], bsdf.inputs["Base Color"])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.invert = True
    bump.inputs["Strength"].default_value = depth
    bump.inputs["Distance"].default_value = stone * 0.25
    tree.links.new(cells.outputs["Distance"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = rough
    return material


def glow_socket(material):
    """The (socket, node tree) to keyframe when a material should light up."""
    tree, bsdf = _nodes(material)
    return bsdf.inputs["Emission Strength"], tree


# ---------- shapes ----------

def _flat_map(bm):
    """Give every face a flat-map (UV) measured in metres, so scanned surfaces lie on it at real size.
    Walls map (across, up); floors and roofs map (x, y)."""
    layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[layer].uv = (co.x, co.y)
            elif ax >= ay:
                loop[layer].uv = (co.y, co.z)
            else:
                loop[layer].uv = (co.x, co.z)


def _finish(name, bm, at, material, smooth, bevel, rot):
    bm.normal_update()
    _flat_map(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = at
    if rot:
        ob.rotation_euler = [math.radians(a) for a in rot]
    if material:
        mesh.materials.append(material)
    if smooth:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    if bevel:
        modifier = ob.modifiers.new("soft edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 3
        modifier.limit_method = "ANGLE"
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        ob.modifiers.new("clean shading", "WEIGHTED_NORMAL").keep_sharp = True
    return ob


def box(name, size, at=(0, 0, 0), material=None, bevel=0.02, rot=None):
    """A box, size = (wide x, deep y, tall z). Real things have soft edges: keep a little bevel."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z = (v.co.z + 0.5) * size[2]
    return _finish(name, bm, at, material, False, min(bevel, min(size) * 0.45), rot)


def cylinder(name, radius, height, at=(0, 0, 0), material=None, top_radius=None, sides=40, bevel=0.0, rot=None):
    """A cylinder, or a cone / tapered post when top_radius differs."""
    bm = bmesh.new()
    top = radius if top_radius is None else top_radius
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=radius, radius2=max(top, 1e-4), depth=height)
    for v in bm.verts:
        v.co.z += height / 2
    ob = _finish(name, bm, at, material, True, bevel, rot)
    if not bevel:
        ob.data.set_sharp_from_angle(angle=math.radians(40))
    return ob


def ball(name, radius, at=(0, 0, 0), material=None, squash=(1, 1, 1), rot=None, centred=False):
    """A ball; squash = (x, y, z) stretches it into an egg, a loaf, a cushion."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=radius)
    for v in bm.verts:
        v.co.x *= squash[0]
        v.co.y *= squash[1]
        v.co.z *= squash[2]
        if not centred:
            v.co.z += radius * squash[2]
    return _finish(name, bm, at, material, True, 0, rot)


def capsule(name, radius, length, at=(0, 0, 0), material=None, rot=None, hang=False):
    """A pill shape, `length` end to end. hang=True puts the origin at the TOP (arms, legs, ropes)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=14, radius=radius)
    straight = max(length - 2 * radius, 0.0)
    for v in bm.verts:
        if v.co.z > 0:
            v.co.z += straight
        v.co.z += radius
        if hang:
            v.co.z -= length
    return _finish(name, bm, at, material, True, 0, rot)


def ground(name="ground", size=200, material=None, at=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2)
    return _finish(name, bm, at, material, False, 0, None)


def roof(name, size, at=(0, 0, 0), material=None, overhang=0.15, rot=None):
    """A pitched roof: size = (wide x, deep y, tall z); the ridge runs along y."""
    w, d, h = size[0] / 2 + overhang, size[1] / 2 + overhang, size[2]
    bm = bmesh.new()
    pts = [(-w, -d, 0), (w, -d, 0), (w, d, 0), (-w, d, 0), (0, -d, h), (0, d, h)]
    v = [bm.verts.new(p) for p in pts]
    for face in ((0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5), (3, 2, 1, 0)):
        bm.faces.new([v[i] for i in face])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(name, bm, at, material, False, 0.03, rot)


def text(name, words, size=0.3, at=(0, 0, 0), material=None, rot=(90, 0, 0), thick=0.02, align="CENTER", font=None):
    """Raised letters for a sign. Stands upright facing -y by default.
    align: "CENTER", "LEFT" or "RIGHT" around `at`. font: a .ttf/.otf/.ttc file (Blender's own font if missing)."""
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = words
    curve.size = size
    curve.extrude = thick
    curve.align_x = align
    if font and os.path.exists(font):
        curve.font = bpy.data.fonts.load(font, check_existing=True)
    if material:
        curve.materials.append(material)
    # Turn the letters into an ordinary mesh: renderers handle plain meshes most reliably.
    letters = bpy.data.objects.new(name + " letters", curve)
    bpy.context.scene.collection.objects.link(letters)
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(letters.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    mesh.name = name
    bpy.data.objects.remove(letters)
    bpy.data.curves.remove(curve)
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = at
    ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


def picture(name, path, size, at=(0, 0, 0), glow=1.0, rot=None):
    """A flat picture (a photo on a wall, a frame on a screen), size = (wide, tall), facing -y.
    glow: 0 for a printed photo lit by the room; for a lit screen showing it, 1 divided by the mood's brightening
    (the "night" mood brightens 2 ** 1.5 times, so about 0.35 there)."""
    material = bpy.data.materials.new(name)
    tree, bsdf = _nodes(material)
    node = tree.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(os.path.abspath(path), check_existing=True)
    tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.3
    if glow:
        tree.links.new(node.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = glow
    material["kit_kind"] = "picture"
    material["kit_glow"] = glow
    ob = box(name, (size[0], 0.0004, size[1]), at=at, material=material, bevel=0.0, rot=rot)
    uv = ob.data.uv_layers.active.data
    for poly in ob.data.polygons:              # the whole picture on each face, not its size in metres
        for i in poly.loop_indices:
            co = ob.data.vertices[ob.data.loops[i].vertex_index].co
            uv[i].uv = (co.x / size[0] + 0.5, co.z / size[1])
    return ob


def group(name, at=(0, 0, 0), rot=None):
    """An invisible handle. Attach parts to it, then move the handle."""
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = 0.2
    bpy.context.scene.collection.objects.link(ob)
    ob.location = at
    if rot:
        ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


def attach(child, parent):
    """Make `child` follow `parent`. The child's position is then measured from the parent."""
    child.parent = parent
    return child
