"""Real-world assets from Poly Haven (polyhaven.com): scanned surfaces, sky photos and 3D models.

Everything on Poly Haven is CC0 (public domain): free to use in any video, no credit needed.
A file is downloaded the first time a Short asks for it, checked, and kept in the skill's
`assets/` folder, so later runs work without internet.
If a download fails, the Short still renders: the kit falls back to a plain material or skips the model.

Find asset names at https://polyhaven.com (the name is the last part of the page address),
or list them: https://api.polyhaven.com/assets?t=textures  (also t=hdris, t=models).
"""
import hashlib
import json
import math
import os
import urllib.request
import bpy
from .build import rgb, mat, _nodes, group

API = "https://api.polyhaven.com"
AGENT = "blender-shorts-skill"
STORE = os.environ.get("BLENDER_SHORTS_ASSETS") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
USED = []  # (kind, name, megabytes) for the run's report
_IMPORTED = {}  # (asset, res) -> its objects as first imported, for cheap copies


def _get(url, timeout=60):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as reply:
        return reply.read()


def _files(asset):
    """The asset's file list (kept next to its files, so it is asked for only once)."""
    folder = os.path.join(STORE, asset)
    listing = os.path.join(folder, "files.json")
    if os.path.exists(listing):
        with open(listing) as handle:
            return json.load(handle)
    data = json.loads(_get(f"{API}/files/{asset}"))
    os.makedirs(folder, exist_ok=True)
    with open(listing, "w") as handle:
        json.dump(data, handle)
    return data


def _download(asset, entry, relative):
    """Fetch one file unless a good copy is already here. Returns its path."""
    path = os.path.join(STORE, asset, relative)
    if os.path.exists(path) and os.path.getsize(path) == entry["size"]:
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = _get(entry["url"], timeout=600)
    if entry.get("md5") and hashlib.md5(data).hexdigest() != entry["md5"]:
        raise IOError(f"{relative}: the download does not match Poly Haven's checksum")
    with open(path + ".part", "wb") as handle:
        handle.write(data)
    os.replace(path + ".part", path)
    print(f"  downloaded {asset}/{relative} ({entry['size'] / 1e6:.1f} MB)")
    return path


def _try(what, function):
    try:
        return function()
    except Exception as problem:  # no internet, a renamed asset, a full disk: the Short must still render
        print(f"=== ASSET PROBLEM: {what}: {problem}. Carrying on without it. ===")
        return None


def _image(path, colour=False):
    image = bpy.data.images.load(path, check_existing=True)
    if not colour:
        image.colorspace_settings.name = "Non-Color"
    return image


# ---------- scanned surfaces ----------

def mat_scan(name, asset, size=None, tint=None, tint_amount=1.0, res="2k", bump=1.0, fallback="#9a9a9a", rough_scale=1.0, wet=0.0):
    """A material from a scanned real surface (bricks, roof tiles, concrete, wood, plaster...).

    asset: its Poly Haven name, e.g. "concrete_floor_02".
    size: metres one copy of the photo covers. None = its real size.
    tint: a colour to paint it (white-ish scans take paint best), tint_amount 0..1.
    wet: 0 dry .. 1 soaked by rain (shinier and darker, so lamps and windows mirror in it).
    The surface is laid out by each shape's own flat-map (every kit shape has one, in metres).
    """
    if wet:
        rough_scale = rough_scale * (1 - 0.8 * wet)
        tint = tint or "#ffffff"
        shade = 1 - 0.45 * wet
        r, g, b = (int(tint[i:i + 2], 16) for i in (1, 3, 5))
        tint = "#%02x%02x%02x" % (int(r * shade), int(g * shade), int(b * shade))
    def build():
        files = _files(asset)
        maps = {}
        megabytes = 0.0
        for key, label in (("Diffuse", "colour"), ("Rough", "rough"), ("nor_gl", "normal")):
            if key in files and res in files[key]:
                entry = files[key][res].get("jpg") or next(iter(files[key][res].values()))
                maps[label] = _download(asset, entry, f"{asset}_{label}_{res}.{entry['url'].rsplit('.', 1)[-1]}")
                megabytes += entry["size"] / 1e6
        if "colour" not in maps:
            raise IOError("no colour map in this asset")
        real = size
        if real is None:
            listing = json.loads(_get(f"{API}/info/{asset}"))
            real = (listing.get("dimensions") or [1000])[0] / 1000.0
        material = bpy.data.materials.new(name)
        tree, bsdf = _nodes(material)
        coords = tree.nodes.new("ShaderNodeTexCoord")
        mapping = tree.nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (1.0 / real, 1.0 / real, 1.0)
        tree.links.new(coords.outputs["UV"], mapping.inputs["Vector"])

        def picture(path, colour):
            node = tree.nodes.new("ShaderNodeTexImage")
            node.image = _image(path, colour)
            tree.links.new(mapping.outputs["Vector"], node.inputs["Vector"])
            return node

        colour_node = picture(maps["colour"], True)
        if tint:
            paint = tree.nodes.new("ShaderNodeMix")
            paint.data_type = "RGBA"
            paint.blend_type = "MULTIPLY"
            paint.inputs["Factor"].default_value = tint_amount
            paint.inputs["B"].default_value = rgb(tint)
            tree.links.new(colour_node.outputs["Color"], paint.inputs["A"])
            tree.links.new(paint.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            tree.links.new(colour_node.outputs["Color"], bsdf.inputs["Base Color"])
        if "rough" in maps:
            rough_node = picture(maps["rough"], False)
            if rough_scale != 1.0:
                scale = tree.nodes.new("ShaderNodeMath")
                scale.operation = "MULTIPLY"
                scale.use_clamp = True
                scale.inputs[1].default_value = rough_scale
                tree.links.new(rough_node.outputs["Color"], scale.inputs[0])
                tree.links.new(scale.outputs[0], bsdf.inputs["Roughness"])
            else:
                tree.links.new(rough_node.outputs["Color"], bsdf.inputs["Roughness"])
        if "normal" in maps and bump:
            normal_map = tree.nodes.new("ShaderNodeNormalMap")
            normal_map.inputs["Strength"].default_value = bump
            tree.links.new(picture(maps["normal"], False).outputs["Color"], normal_map.inputs["Color"])
            tree.links.new(normal_map.outputs["Normal"], bsdf.inputs["Normal"])
        material["kit_kind"] = "scan"
        material["kit_tint"] = tint or ""
        material["kit_tile"] = real
        material["kit_rough_scale"] = rough_scale
        USED.append(("surface", asset, round(megabytes, 1)))
        return material

    return _try(f"surface '{asset}'", build) or mat(name, tint or fallback, rough=0.7, bump=0.3, bump_size=0.03, mottle=0.3)


# ---------- sky photos ----------

def _sun_in(image):
    """Where the sun is in a sky photo: (turn in degrees, height in degrees), from its brightest spot."""
    import numpy as np
    width, height = image.size
    pixels = np.empty(width * height * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    light = pixels.reshape(height, width, 4)[:, :, :3].sum(axis=2)
    step = max(1, width // 512)
    small = light[::step, ::step]
    row, column = np.unravel_index(np.argmax(small), small.shape)
    u, v = (column + 0.5) / small.shape[1], (row + 0.5) / small.shape[0]
    return (u - 0.5) * 360.0, (v - 0.5) * 180.0


def sky_photo(asset="kloofendal_48d_partly_cloudy_puresky", sun_from=238, strength=1.0, res="4k", film="vivid",
              exposure=0.0, contrast="medium"):
    """Light the scene with a photo of a real sky: real sun, real clouds, real reflections.

    Use this INSTEAD of light_the_scene(). sun_from works the same way (compass direction the
    sun shines from: 0 = from +y, 90 = from +x, 180 = from -y); the photo is turned to match.
    Good skies: "kloofendal_48d_partly_cloudy_puresky" (midday, some clouds),
    "sunflowers_puresky" (clear noon), "kloppenheim_06_puresky" (golden evening),
    "belfast_sunset_puresky" (soft sunset).
    Returns True, or None when the photo could not be fetched (then call light_the_scene()).
    """
    def build():
        files = _files(asset)
        entry = files["hdri"][res]["hdr"]
        path = _download(asset, entry, f"{asset}_{res}.hdr")
        scene = bpy.context.scene
        world = bpy.data.worlds.new("sky photo")
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                world.use_nodes = True
            except AttributeError:
                pass
        scene.world = world
        tree = world.node_tree
        background = next(n for n in tree.nodes if n.type == "BACKGROUND")
        photo = tree.nodes.new("ShaderNodeTexEnvironment")
        photo.image = bpy.data.images.load(path, check_existing=True)
        turn, sun_height = _sun_in(photo.image)
        # In Blender the middle of a sky photo faces +x (compass 90), and the picture runs clockwise
        # seen from above. So unturned, the photo's sun shines from compass (90 + turn).
        # Checked with a pole's shadow at four compass settings.
        coords = tree.nodes.new("ShaderNodeTexCoord")
        mapping = tree.nodes.new("ShaderNodeMapping")
        sun_now = 90.0 + turn
        mapping.inputs["Rotation"].default_value = (0, 0, math.radians(sun_from - sun_now))
        tree.links.new(coords.outputs["Generated"], mapping.inputs["Vector"])
        tree.links.new(mapping.outputs["Vector"], photo.inputs["Vector"])
        tree.links.new(photo.outputs["Color"], background.inputs["Color"])
        background.inputs["Strength"].default_value = strength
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
        view.exposure = exposure
        from .look import SUN
        SUN.update(mood="sky photo", sun_from=sun_from, height=round(sun_height, 1), colour="#fff3dc", power=5.0,
                   photo=path, photo_turn=round(turn, 2), photo_exposure=exposure)
        USED.append(("sky", asset, round(entry["size"] / 1e6, 1)))
        print(f"  sky photo '{asset}': its sun is {sun_height:.0f} degrees up")
        return True

    return _try(f"sky '{asset}'", build)


# ---------- 3D models ----------

def model(name, asset, at=(0, 0, 0), scale=1.0, turn=0, res="1k", height=None):
    """A real 3D model (a tree, a shrub, a fire hydrant, a bench...). Returns its handle, or None.

    at: where its base goes. turn: degrees round the upright axis. scale: 1 = its real size.
    height: make it this tall in metres (instead of scale). A real tree made 1.5 m tall is a good bush.
    Trees and plants are heavy, but only the first one: asking for the same asset again makes a
    light copy that shares the heavy data, so a row of the same tree costs little.
    """
    def build():
        from mathutils import Vector
        if (asset, res) in _IMPORTED:
            first, tall = _IMPORTED[(asset, res)]
            twins = {}
            for ob in first:
                twin = ob.copy()
                bpy.context.scene.collection.objects.link(twin)
                twins[ob] = twin
            for ob, twin in twins.items():
                if ob.parent in twins:
                    twin.parent = twins[ob.parent]
            roots = [twin for ob, twin in twins.items() if ob.parent not in twins]
        else:
            files = _files(asset)
            main = files["gltf"][res]["gltf"]
            megabytes = main["size"] / 1e6
            path = _download(asset, main, f"gltf_{res}/{asset}.gltf")
            for relative, entry in main.get("include", {}).items():
                _download(asset, entry, f"gltf_{res}/{relative}")
                megabytes += entry["size"] / 1e6
            before = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=path)
            new = [ob for ob in bpy.data.objects if ob not in before]
            bpy.context.view_layer.update()
            corners = [ob.matrix_world @ Vector(c) for ob in new if ob.type == "MESH" for c in ob.bound_box]
            low = min(c.z for c in corners)
            tall = max(c.z for c in corners) - low
            middle_x = (min(c.x for c in corners) + max(c.x for c in corners)) / 2
            middle_y = (min(c.y for c in corners) + max(c.y for c in corners)) / 2
            roots = [ob for ob in new if ob.parent is None]
            for ob in new:
                ob.select_set(False)
            for ob in roots:                 # stand it on its base, centred
                ob.location.x -= middle_x
                ob.location.y -= middle_y
                ob.location.z -= low
            _IMPORTED[(asset, res)] = (new, tall)
            USED.append(("model", asset, round(megabytes, 1)))
            print(f"  model '{asset}': its real height is {tall:.1f} m")
        size = (height / tall) if height else scale
        handle = group(name, at=at, rot=(0, 0, turn))
        handle.scale = (size, size, size)
        for ob in roots:
            ob.parent = handle
        return handle

    return _try(f"model '{asset}'", build)


def report():
    if USED:
        seen = {}
        for kind, asset, megabytes in USED:
            seen[(kind, asset)] = megabytes
        total = sum(seen.values())
        print("=== ASSETS from Poly Haven (CC0): " + ", ".join(f"{a} ({m} MB)" for (k, a), m in seen.items()) + f" | {total:.0f} MB in all, kept in {STORE} ===")
