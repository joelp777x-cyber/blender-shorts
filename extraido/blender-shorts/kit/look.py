"""The film look: sky, sun, air (haze), lamps and a camera with a real lens."""
import math
import warnings
import bpy
from mathutils import Vector
from .build import rgb, group

# One line per time of day. Angles in degrees; sun_power in Blender's sun units.
MOODS = {
    #            sun height, sun power, sun colour, sky power, haze,  exposure
    "morning": dict(height=18, power=3.0, colour="#ffe2bd", sky=0.35, haze=0.010, exposure=0.0),
    "sunny":   dict(height=47, power=5.0, colour="#fff3dc", sky=0.07, haze=0.0, exposure=0.0),
    "day":     dict(height=52, power=4.0, colour="#fff6e8", sky=0.30, haze=0.003, exposure=-0.3),
    "evening": dict(height=9,  power=3.2, colour="#ffb877", sky=0.45, haze=0.014, exposure=0.3),
    "dusk":    dict(height=2,  power=0.6, colour="#ff9a66", sky=0.9,  haze=0.016, exposure=1.2),
    "night":   dict(height=35, power=0.08, colour="#9db8ff", sky=0.0, haze=0.012, exposure=1.5),
    # rainy: a flat grey-blue sky, weak cool daylight from above; lamps and lit windows do the work.
    "rainy":   dict(height=55, power=0.6, colour="#a9c2dc", sky=0.6, haze=0.007, exposure=0.2, flat_sky="#5d7790",
                    sky_top="#34495f", sky_low="#8c9fae"),
}


SKY_SPAN = 0.55  # how far up (0 = level, 1 = straight up) an overcast sky reaches its darkest
SUN = {}  # what light_the_scene set up, for handing the scene to another renderer
LAMPS = []  # every lamp, for the same reason


def light_the_scene(mood="evening", sun_from=135, haze=None, haze_box=(120, 120, 30), contrast="medium", film="soft"):
    """Sky + sun + air for a time of day.

    sun_from: compass direction the sun shines FROM, in degrees, seen from above
              (0 = from +y, 90 = from +x, 180 = from -y). Put it to one side of the
              camera, never straight behind it: side light is what shows shape.
    haze: thickness of the air (0 = none, 0.01 = a soft evening, 0.03 = fog). None = the mood's own.
    film: "soft" keeps highlights gentle like a movie camera; "vivid" keeps colours bright and
          saturated like a cartoon or a game.
    """
    scene = bpy.context.scene
    m = MOODS[mood]
    SUN.update(mood=mood, sun_from=sun_from, height=m["height"], colour=m["colour"], power=m["power"])
    world = bpy.data.worlds.new("sky")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            world.use_nodes = True
        except AttributeError:
            pass
    scene.world = world
    tree = world.node_tree
    background = next(n for n in tree.nodes if n.type == "BACKGROUND")
    if mood == "night":
        background.inputs["Color"].default_value = rgb("#0b1230")
        background.inputs["Strength"].default_value = 0.15
        SUN.update(sky_colour="#0b1230", sky_strength=0.15)
    elif m.get("flat_sky"):
        background.inputs["Color"].default_value = rgb(m["flat_sky"])
        background.inputs["Strength"].default_value = m["sky"]
        SUN.update(sky_colour=m["flat_sky"], sky_strength=m["sky"])
        if m.get("sky_top"):       # an overcast sky is paler near the rooftops and darker overhead
            coords = tree.nodes.new("ShaderNodeTexCoord")
            split = tree.nodes.new("ShaderNodeSeparateXYZ")
            span = tree.nodes.new("ShaderNodeMapRange")
            span.inputs["From Min"].default_value = 0.0
            span.inputs["From Max"].default_value = SKY_SPAN
            blend = tree.nodes.new("ShaderNodeMix")
            blend.data_type = "RGBA"
            blend.inputs["A"].default_value = rgb(m["sky_low"])
            blend.inputs["B"].default_value = rgb(m["sky_top"])
            tree.links.new(coords.outputs["Generated"], split.inputs[0])
            tree.links.new(split.outputs["Z"], span.inputs["Value"])
            tree.links.new(span.outputs["Result"], blend.inputs["Factor"])
            tree.links.new(blend.outputs["Result"], background.inputs["Color"])
            SUN.update(sky_top=m["sky_top"], sky_low=m["sky_low"], sky_span=SKY_SPAN)
    else:
        sky = tree.nodes.new("ShaderNodeTexSky")
        for kind in ("MULTIPLE_SCATTERING", "NISHITA", "HOSEK_WILKIE"):
            try:
                sky.sky_type = kind
                break
            except TypeError:
                continue
        if hasattr(sky, "sun_elevation"):
            sky.sun_elevation = math.radians(m["height"])
            sky.sun_rotation = math.radians(sun_from)
            sky.sun_disc = False
            if hasattr(sky, "aerosol_density"):
                sky.aerosol_density = 3.0 if mood in ("evening", "dusk", "morning") else 1.0
        tree.links.new(sky.outputs[0], background.inputs["Color"])
        background.inputs["Strength"].default_value = m["sky"]

    # The sun as a real lamp, so shadows and warmth are under our control.
    sun_data = bpy.data.lights.new("sun", "SUN")
    sun_data.energy = m["power"]
    sun_data.color = rgb(m["colour"])[:3]
    sun_data.angle = math.radians(40.0 if m.get("flat_sky") else 3.0)  # an overcast sky casts very soft shadows
    sun = bpy.data.objects.new("sun", sun_data)
    scene.collection.objects.link(sun)
    # A sun lamp shines along its own -z. Tip it down by (90 - height), then turn it to the compass direction.
    sun.rotation_euler = (math.radians(90 - m["height"]), 0, math.radians(180 - sun_from))

    density = m["haze"] if haze is None else haze
    if density > 0:
        add_haze(density, haze_box, colour=m.get("flat_sky") and "#dfe8ee" or "#ffffff")
    SUN.update(haze=density, exposure=m["exposure"])

    view = scene.view_settings
    for transform in (("Khronos PBR Neutral", "Standard") if film == "vivid" else ("AgX", "Filmic", "Standard")):
        try:
            view.view_transform = transform
            break
        except TypeError:
            continue
    wanted = {"soft": "Medium Low Contrast", "medium": "Medium High Contrast", "strong": "High Contrast", "punchy": "Punchy"}[contrast]
    for look_name in (f"AgX - {wanted}", wanted, "None"):
        try:
            view.look = look_name
            break
        except TypeError:
            continue
    view.exposure = m["exposure"]
    return sun


def add_haze(density=0.012, size=(120, 120, 30), colour="#ffffff"):
    """Air you can see: sunbeams, soft distance, glow around lamps."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z = (v.co.z + 0.5) * size[2] - 0.5
    mesh = bpy.data.meshes.new("haze")
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new("haze", mesh)
    bpy.context.scene.collection.objects.link(ob)
    material = bpy.data.materials.new("haze")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            material.use_nodes = True
        except AttributeError:
            pass
    tree = material.node_tree
    for node in list(tree.nodes):
        if node.type != "OUTPUT_MATERIAL":
            tree.nodes.remove(node)
    out = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
    scatter = tree.nodes.new("ShaderNodeVolumeScatter")
    scatter.inputs["Color"].default_value = rgb(colour)
    scatter.inputs["Density"].default_value = density
    scatter.inputs["Anisotropy"].default_value = 0.55  # light glows when you look toward it
    tree.links.new(scatter.outputs[0], out.inputs["Volume"])
    mesh.materials.append(material)
    ob["kit_ignore"] = True       # the checks see through it
    ob.display_type = "WIRE"
    return ob


def lamp(name, at, colour="#ffc98a", power=60, size=0.08, kind="POINT", aim=None, spread=60):
    """A lamp. power in watts (a street lamp = 150 to 400, a candle = 5). kind: POINT, SPOT or AREA."""
    data = bpy.data.lights.new(name, kind)
    data.energy = power
    data.color = rgb(colour)[:3]
    if kind == "AREA":
        data.size = size
    else:
        data.shadow_soft_size = size
    if kind == "SPOT":
        data.spot_size = math.radians(spread)
        data.spot_blend = 0.4
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = at
    LAMPS.append(dict(name=name, at=list(at), colour=colour, power=power, kind=kind))
    if aim is not None:
        direction = Vector(aim) - Vector(at)
        ob.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return ob


def switch_lamp(lamp_object, t, power, over=0.12):
    """Turn a lamp on, off, up or down at second t (power in watts; 0 = off), taking `over` seconds."""
    from .move import key_value
    data = lamp_object.data
    entry = next((l for l in LAMPS if l["name"] == lamp_object.name), None)
    if entry is not None and "keys" not in entry:
        entry["keys"] = [[0.0, data.energy]]
    key_value(data, "energy", t, data.energy, ease="linear")
    key_value(data, "energy", t + over, max(power, 0.01), ease="linear")
    if entry is not None:
        entry["keys"] += [[t, entry["keys"][-1][1]], [t + over, max(power, 0.01)]]
    return lamp_object


def camera(name, at, look_at, lens=35, fstop=2.8, focus=None, near=None):
    """A camera with a real lens.

    lens: 24 wide (places), 35 normal, 50 to 85 for faces (flatters, melts the background).
    fstop: 1.8 very soft background, 2.8 soft, 8 everything sharp.
    look_at: a point (x, y, z) or an object. focus: what must be sharp (defaults to look_at).
    near: for a camera that gets very close to something (a screen, a face), how near it can see, in metres
    (e.g. 0.05). Leave it out otherwise: the quick draw then keeps its tighter range, which stops flicker in big places.
    Returns the camera; cam["target"] is the handle it looks at (move it to pan).
    """
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.sensor_width = 36
    data.clip_start = near or 0.05
    data.clip_end = 2000
    cam = bpy.data.objects.new(name, data)
    if near:
        cam["kit_near"] = near
    bpy.context.scene.collection.objects.link(cam)
    cam.location = at
    if hasattr(look_at, "matrix_world"):
        target = look_at
    else:
        target = group(name + " target", at=look_at)
    aim = cam.constraints.new("TRACK_TO")
    aim.target = target
    aim.track_axis = "TRACK_NEGATIVE_Z"
    aim.up_axis = "UP_Y"
    data.dof.use_dof = True
    data.dof.aperture_fstop = fstop
    data.dof.focus_object = focus if focus is not None else target
    cam["target_name"] = target.name
    return cam


def target_of(cam):
    return bpy.data.objects[cam["target_name"]]
