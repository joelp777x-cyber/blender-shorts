"""Flat cartoon people: hand-drawn-looking cut-outs that stand inside the 3D world.

A big head a little wider than tall, a bold dark outline, a simple drawn face, a tall bean body and stick limbs.
They are flat shapes, always turned toward the camera, and they cast a real shadow.
The look: a plain white face that shades softly to lavender-grey toward its edge; one bold outline, about 2% of the
head's width on the lit side and 5% on the shadow side; eyes, brows and mouths drawn as bold as that outline;
hair that comes down to the sides of the face, with a parting and long light bands; two-tone clothes.
"Left" and "right" always mean as the VIEWER sees them. All times are in seconds.
"""
import math
import random
import zlib
import bmesh
import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from .build import rgb, group, attach
from .move import key
from .people import PEOPLE
from .stage import shots, frame, on_finish

INK = "#2a1f2b"            # near-black with a little plum, not pure black (measured: about 35, 25, 37)
SKIN = "#f4f3f4"           # plain white (measured: about 233, 231, 232 in a lit scene); the shade gives the colour
FACE_TINT = (1.0, 0.93, 0.62)   # how much each colour channel darkens in a face's shade: lavender-grey, not grey
_materials = {}
STEP = 0.004  # metres between drawing layers (toward the camera)


def flat_mat(colour, lit=0.8, shaded=False):
    """Flat paint: mostly its own colour, with enough of the scene's light to sit in the world.
    shaded: the shape carries its own soft shading (darker toward its edge and bottom) in a colour layer."""
    name = f"flat {colour} {lit}" + (" shaded" if shaded else "")
    if name in _materials:
        return _materials[name]
    from .build import _nodes
    material = bpy.data.materials.new(name)
    tree, bsdf = _nodes(material)
    c = rgb(colour)
    bsdf.inputs["Base Color"].default_value = tuple(v * 0.35 for v in c[:3]) + (1.0,)
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    bsdf.inputs["Emission Color"].default_value = c
    bsdf.inputs["Emission Strength"].default_value = lit
    material["kit_kind"] = "flat"
    material["kit_colour"] = colour
    material["kit_lit"] = lit
    material["kit_shaded"] = shaded
    if shaded:
        shade = tree.nodes.new("ShaderNodeVertexColor")
        shade.layer_name = "shade"
        for socket in ("Base Color", "Emission Color"):
            times = tree.nodes.new("ShaderNodeMix")
            times.data_type = "RGBA"
            times.blend_type = "MULTIPLY"
            times.inputs["Factor"].default_value = 1.0
            times.name = "shade " + socket
            tree.links.new(shade.outputs["Color"], times.inputs["B"])
            tree.links.new(times.outputs["Result"], bsdf.inputs[socket])
    _paint(material)
    _materials[name] = material
    return material


def flat_light(own=0.8, catch=0.35, shadow_side=None):
    """How the flat people take light, for every one made so far and after.

    own: how much they glow by themselves (0.8 suits a sunny day; about 0.4 a rainy dusk or a night street,
    or they look pasted on). catch: how much of the scene's light (lamps, windows, sun) shows on them.
    shadow_side: "left" or "right" (as the viewer sees it), the side away from the scene's main light.
    The outline is heaviest there and along the bottom. Set it before making the people.
    """
    global _OWN, _CATCH, _SHADOW
    _OWN, _CATCH = own / 0.8, catch
    if shadow_side:
        _SHADOW = 1 if shadow_side == "right" else -1
    for material in _materials.values():
        _paint(material)


_OWN, _CATCH = 1.0, 0.35
_SHADOW = 1        # the outline's heavy side: 1 = the viewer's right


def _paint(material):
    bsdf = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = rgb(material["kit_colour"])
    base = tuple(v * _CATCH for v in c[:3]) + (1.0,)
    bsdf.inputs["Base Color"].default_value = base
    if material.get("kit_shaded"):
        material.node_tree.nodes["shade Base Color"].inputs["A"].default_value = base
        material.node_tree.nodes["shade Emission Color"].inputs["A"].default_value = c
    bsdf.inputs["Emission Strength"].default_value = material["kit_lit"] * _OWN
    material["kit_own"] = material["kit_lit"] * _OWN
    material["kit_catch"] = _CATCH


# ---------- 2D drawing (x = across, z = up, in metres) ----------

def ellipse(cx, cz, rx, rz, n=56, start=0, end=360):
    """Points round an ellipse, anticlockwise. A part of one (start..end degrees) includes both ends."""
    whole = end - start >= 360
    count = n if whole else n + 1
    return [(cx + rx * math.cos(math.radians(start + (end - start) * i / n)),
             cz + rz * math.sin(math.radians(start + (end - start) * i / n))) for i in range(count)]


def rounded_box(cx, cz, w, h, r, n=8, top_scale=1.0):
    """A box with round corners; top_scale < 1 makes the top narrower (shoulders slope in)."""
    r = min(r, w / 2, h / 2)
    pts = []
    for (sx, sz, a0) in ((1, -1, 270), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        ox, oz = cx + sx * (w / 2 - r), cz + sz * (h / 2 - r)
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            x, z = ox + r * math.cos(a), oz + r * math.sin(a)
            if z > cz:
                x = cx + (x - cx) * (1 + (top_scale - 1) * (z - cz) / (h / 2))
            pts.append((x, z))
    return pts


def _shade_at(d, up, shade, across=0.0, side=0.0):
    """How bright a point is: d = 0 at the middle .. 1 at the edge, up = -1 bottom .. 1 top,
    across = -1 left .. 1 right; side > 0 darkens the right-hand side more (light from the left)."""
    edge = max(0.0, min(1.0, (d - 0.45) / 0.55)) ** 1.6
    low = max(0.0, -up) * d
    turned = side * max(0.0, across) ** 1.3
    return max(0.0, 1.0 - shade * (0.75 * edge + 0.35 * low) - turned)


def _inside(x, z, pts):
    """Is the point inside the outline? (even-odd rule)"""
    hit = False
    for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
        if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0):
            hit = not hit
    return hit


def _edge_distance(x, z, pts):
    """How far the point is from the nearest part of the outline."""
    best = float("inf")
    for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
        dx, dz = x1 - x0, z1 - z0
        t = max(0.0, min(1.0, ((x - x0) * dx + (z - z0) * dz) / ((dx * dx + dz * dz) or 1e-12)))
        best = min(best, math.hypot(x - x0 - t * dx, z - z0 - t * dz))
    return best


def _fill(bm, pts):
    """Add one outline to the mesh as triangles that stay inside it, even where it curves inward
    (a plain polygon fill paints across a hollow, such as the hairline)."""
    out = delaunay_2d_cdt([Vector(p) for p in pts], [], [list(range(len(pts)))], 1, 1e-7)
    verts = [bm.verts.new((v.x, 0.0, v.y)) for v in out[0]]
    for tri in out[2]:
        if len(set(tri)) == 3:
            try:
                bm.faces.new([verts[i] for i in tri])
            except ValueError:
                pass


def _mesh(name, faces_pts, colour, layer, parent, lit=0.8, shade=0.0, side=0.0, tint=(1.0, 1.0, 1.0)):
    bm = bmesh.new()
    if shade:
        # one shape of any outline, filled with an even net of points (a constrained Delaunay fill), so the
        # shading can fall off smoothly toward its edge however the outline bends (a hair cap is not convex)
        pts = faces_pts[0]
        n = len(pts)
        cx = sum(x for x, _ in pts) / n
        cz = sum(z for _, z in pts) / n
        xs, zs = [x for x, _ in pts], [z for _, z in pts]
        half = max(abs(z - cz) for z in zs) or 1.0
        half_w = max(abs(x - cx) for x in xs) or 1.0
        step = max(max(xs) - min(xs), max(zs) - min(zs)) / 16
        inner = []
        gz = min(zs) + step / 2
        while gz < max(zs):
            gx = min(xs) + step / 2
            while gx < max(xs):
                if _inside(gx, gz, pts) and _edge_distance(gx, gz, pts) > step * 0.35:
                    inner.append((gx, gz))
                gx += step
            gz += step
        coords = [Vector((x, z)) for x, z in pts + inner]
        out = delaunay_2d_cdt(coords, [], [list(range(n))], 1, 1e-6)
        verts = [bm.verts.new((v.x, 0.0, v.y)) for v in out[0]]
        reach = max(_edge_distance(x, z, pts) for x, z in inner) if inner else step
        layer_colour = bm.loops.layers.float_color.new("shade")      # linear values: 0.8 means 80% as bright
        for tri in out[2]:
            if len(set(tri)) < 3:
                continue
            try:
                face = bm.faces.new([verts[i] for i in tri])
            except ValueError:
                continue
            for loop in face.loops:
                v = loop.vert.co
                d = 1.0 - min(1.0, _edge_distance(v.x, v.z, pts) / reach)
                b = _shade_at(d, (v.z - cz) / half, shade, (v.x - cx) / half_w, side)
                loop[layer_colour] = tuple(1.0 - (1.0 - b) * t for t in tint) + (1.0,)
    else:
        for pts in faces_pts:
            if len(pts) >= 3:
                _fill(bm, pts)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if shade:
        mesh.color_attributes.active_color = mesh.color_attributes["shade"]
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    mesh.materials.append(flat_mat(colour, lit, shaded=bool(shade)))
    ob.location = (0, -layer * STEP, 0)
    if parent is not None:
        ob.parent = parent
    return ob


def _grow(pts, by, wobble=0.0, seed=0, lean=(0.0, 0.0)):
    """The same outline, pushed outward by `by` metres (for the ink line around a shape).
    wobble: how much the line's thickness drifts along it (0.25 = 25%), like a hand-drawn line.
    lean: (x, z) metres the whole line slides, so it is thicker on that side and thinner on the other."""
    n = len(pts)
    phase = (seed % 97) * 0.37
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sign = 1 if area > 0 else -1
    out = []
    for i in range(n):
        (x0, z0), (x1, z1), (x2, z2) = pts[i - 1], pts[i], pts[(i + 1) % n]
        dx, dz = x2 - x0, z2 - z0
        length = math.hypot(dx, dz) or 1.0
        w = by * (1 + wobble * (0.6 * math.sin(2 * math.pi * 3 * i / n + phase) + 0.4 * math.sin(2 * math.pi * 7 * i / n + 2 * phase)))
        out.append((x1 + sign * dz / length * w + lean[0], z1 - sign * dx / length * w + lean[1]))
    return out


def shape(name, pts, colour, layer, parent, ink=0.0, lit=0.8, shade=0.0, side=0.0, tint=(1.0, 1.0, 1.0), even=False):
    """A filled shape with an optional ink outline `ink` metres thick. Returns the handle that holds both.
    The outline is drawn as the big channels draw it: about 0.55 x ink on the lit side and 1.45 x ink on the
    shadow side and the bottom (even=True keeps it the same all round, for small things like eyes).
    shade: soft shading toward the shape's edge and bottom (0.2 is gentle, as on a face).
    side: extra shade down the right-hand side, as if lit from the left (0.25 for clothes).
    tint: how much each colour channel darkens in the shade (FACE_TINT gives a face its lavender edge)."""
    handle = group(name)
    handle.parent = parent
    if ink:
        lean = (0.0, 0.0) if even else (_SHADOW * 0.2 * ink, -0.4 * ink)
        _mesh(name + " ink", [_grow(pts, ink, wobble=0.08, seed=zlib.crc32(name.encode()), lean=lean)], INK, layer - 0.5, handle, lit=0.6)
    _mesh(name + " fill", [pts], colour, layer, handle, lit, shade=shade, side=side, tint=tint)
    return handle


def stroke(name, pts, width, colour, layer, parent, lit=0.6):
    """A drawn line with round ends, through the points."""
    faces = []
    half = width / 2
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        dx, dz = x1 - x0, z1 - z0
        length = math.hypot(dx, dz) or 1.0
        nx, nz = -dz / length * half, dx / length * half
        faces.append([(x0 + nx, z0 + nz), (x0 - nx, z0 - nz), (x1 - nx, z1 - nz), (x1 + nx, z1 + nz)])
    for x, z in pts:
        faces.append(ellipse(x, z, half, half, n=12))
    ob = _mesh(name, faces, colour, layer, parent, lit)
    return ob


HEAD_TALL = 0.93     # a head's height over its width


def head_outline(r, start=0, end=360, n=64):
    """A flat person's head, `r` = half its width: a little wider than tall, narrowing slightly toward the chin.
    start..end in degrees picks a part of it (0 = right, 90 = top), as ellipse() does."""
    pts = []
    for x, z in ellipse(0, 0, r, HEAD_TALL * r, n=n, start=start, end=end):
        below = max(0.0, -z / (HEAD_TALL * r))
        pts.append((x * (1 - 0.1 * below ** 1.5), z))
    return pts


def tapered(name, pts, width, colour, layer, parent, lit=0.6, ends=0.3):
    """A brush stroke: thick in the middle, thinner toward both ends (brows, hair bands).
    ends: how thick the ends are, as a share of the middle."""
    n = len(pts)
    left, right = [], []
    for i, (x, z) in enumerate(pts):
        (x0, z0), (x1, z1) = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        dx, dz = x1 - x0, z1 - z0
        length = math.hypot(dx, dz) or 1.0
        w = width / 2 * max(ends, math.sin(math.pi * i / (n - 1)) ** 0.7)
        left.append((x - dz / length * w, z + dx / length * w))
        right.append((x + dz / length * w, z - dx / length * w))
    return _mesh(name, [left + right[::-1]], colour, layer, parent, lit)


def arc(cx, cz, rx, rz, start, end, n=14):
    return [(cx + rx * math.cos(math.radians(start + (end - start) * i / n)),
             cz + rz * math.sin(math.radians(start + (end - start) * i / n))) for i in range(n + 1)]


def _show(options, chosen, t):
    """Show one drawing of a set and hide the others, switching instantly at second t."""
    for label, ob in options.items():
        key(ob, t, scale=1.0 if label == chosen else 0.0001, ease="hold")


class FlatPerson:
    """See flat_person() for the options."""

    def __init__(self, name, at=(0, 0), height=1.6, shirt="#f2b632", skin=SKIN, pants=None,
                 hair=None, hair_colour="#3a2618", hat=None, hat_colour="#8a5a2b", looks="right",
                 detail=None, detail_colour="#ffffff", moustache=False, seat=None, chair=None):
        h = self.h = height
        self.name = name
        self.radius = 0.16 * h
        self.flat = True
        # Proportions (head width = 1):
        # the head is about a quarter of the height and sits on the body; the body is a tall bean,
        # about 1.35 heads tall and 0.7 wide; the legs are long thin lines, about as long as the body.
        head_r = 0.14 * h
        body_h, body_w = 0.38 * h, 0.17 * h
        leg_len = 0.36 * h
        ink = 0.0105 * h             # 3.75% of the head's width: about 2% on the lit side, 5% on the shadow side
        limb = 0.0125 * h            # arms and legs are thin lines, a little thinner than the outline
        self.head_r = head_r
        side = 1 if looks == "right" else -1

        self.root = group(name, at=(at[0], at[1], 0))
        # seat: the height of what they sit on (a chair's cushion), or None to stand; chair: the thing itself
        self.chair = chair
        self.rest_z = leg_len if seat is None else seat
        self.body = attach(group(f"{name} body", at=(0, 0, self.rest_z)), self.root)       # leans and hops

        # legs: long thin lines from inside the bottom of the body, with small feet pointing the way the person looks;
        # sitting, the thighs point at the camera, so they show as a short step out to the knees, then the shins go down
        self.legs = {}
        drop = self.rest_z + 0.04 * h
        for label, sx in (("left", -1), ("right", 1)):
            hip = attach(group(f"{name} hip {label}", at=(sx * 0.04 * h, 0, 0.04 * h)), self.body)
            if seat is None:
                path = [(0, 0), (0, -drop), (side * 0.035 * h, -drop)]
            else:
                knee = (sx * 0.022 * h, -0.07 * h)
                path = [(0, 0), knee, (knee[0], -drop), (knee[0] + side * 0.035 * h, -drop)]
            stroke(f"{name} leg {label}", path, limb, INK, 1, hip)
            self.legs[label] = hip

        # arms: thin lines from under the head, down the sides of the body, with round hands at the hips
        self.arms, self.elbows, self.hand = {}, {}, {}
        for label, sx in (("left", -1), ("right", 1)):
            shoulder = attach(group(f"{name} shoulder {label}", at=(sx * body_w * 0.44, 0, body_h * 0.9)), self.body)
            stroke(f"{name} upper arm {label}", [(0, 0), (0, -0.125 * h)], limb, INK, 5.5, shoulder)
            elbow = attach(group(f"{name} elbow {label}", at=(0, 0, -0.125 * h)), shoulder)
            stroke(f"{name} lower arm {label}", [(0, 0), (0, -0.115 * h)], limb, INK, 5.5, elbow)
            self.hand[label] = attach(group(f"{name} hand {label}", at=(0, 0, -0.115 * h)), elbow)
            shape(f"{name} hand ball {label}", ellipse(0, 0, 0.017 * h, 0.017 * h, n=14), INK, 5.7, self.hand[label], lit=0.6)
            shoulder.rotation_euler = (0, math.radians(-sx * 6), 0)          # hanging close beside the body
            self.arms[label], self.elbows[label] = shoulder, elbow

        # body: a tall bean, the clothes painted on, rounder at the bottom
        bean = rounded_box(0, body_h / 2, body_w, body_h, body_w * 0.48, n=10, top_scale=0.9)
        shape(f"{name} torso", bean, shirt, 4, self.body, ink=ink, shade=0.35, side=0.22)
        if pants:                    # the lower part of the bean in another colour, with a belt line
            cut = body_h * 0.2
            shape(f"{name} pants", _below(bean, cut), pants, 4.3, self.body, shade=0.3, side=0.2)
            stroke(f"{name} belt", [(-body_w * 0.5, cut), (body_w * 0.5, cut)], 0.006 * h, INK, 4.5, self.body)
        # a collar: two short lines meeting in a V under the chin
        stroke(f"{name} collar", [(-0.028 * h, body_h * 0.97), (0, body_h * 0.86), (0.028 * h, body_h * 0.97)], 0.006 * h, INK, 4.6, self.body)
        if detail == "stripe":
            shape(f"{name} stripe", _band(bean, body_h * 0.5, body_h * 0.58), detail_colour, 5, self.body)
        elif detail == "tie":
            shape(f"{name} tie", [(-0.012 * h, body_h * 0.88), (0.012 * h, body_h * 0.88), (0.02 * h, body_h * 0.45), (0, body_h * 0.36), (-0.02 * h, body_h * 0.45)], detail_colour, 5, self.body, ink=0.004 * h)
        elif detail == "buttons":
            for i in range(3):
                shape(f"{name} button {i}", ellipse(0, body_h * (0.72 - 0.17 * i), 0.009 * h, 0.009 * h, n=10), detail_colour, 5, self.body)
        elif detail == "apron":
            shape(f"{name} apron", rounded_box(0, body_h * 0.38, body_w * 0.72, body_h * 0.62, 0.03 * h), detail_colour, 5, self.body, ink=ink * 0.5)
        elif detail == "zip":           # a jacket or hoodie: a seam down the middle and a small pull
            stroke(f"{name} zip", [(0.004 * h, body_h * 0.9), (0, body_h * 0.45), (0.006 * h, body_h * 0.03)], 0.005 * h, INK, 5, self.body)
            shape(f"{name} zip pull", rounded_box(0.012 * h, body_h * 0.8, 0.01 * h, 0.022 * h, 0.003 * h), "#d8d8d8", 5.2, self.body, ink=0.003 * h)
        elif detail == "lanyard":
            stroke(f"{name} lanyard", [(-0.03 * h, body_h * 0.95), (0, body_h * 0.6), (0.03 * h, body_h * 0.95)], 0.005 * h, detail_colour, 5, self.body)
            shape(f"{name} badge", rounded_box(0, body_h * 0.54, 0.035 * h, 0.045 * h, 0.004 * h), "#ffffff", 5.2, self.body, ink=0.004 * h)

        # head: a little wider than tall and a little narrower at the chin (measured: height 0.84 to 1.0 of the
        # width); it sits on the body, overlapping it, and tilts around the neck
        self.neck = attach(group(f"{name} neck", at=(0, 0, body_h * 0.94)), self.body)
        self.head = attach(group(f"{name} head", at=(0, 0, head_r * 0.55)), self.neck)       # sunk into the body a little
        self.head_z = self.rest_z + body_h * 0.94 + head_r * 0.55
        r = head_r
        shape(f"{name} head shape", head_outline(r), skin, 7, self.head, ink=ink, lit=0.95, shade=0.5, tint=FACE_TINT)
        self.face = attach(group(f"{name} face", at=(side * head_r * 0.1, 0, -head_r * 0.08)), self.head)
        # Every face line is drawn about as bold as the head's outline (
        # eye rings and smiles 3.5 to 4.5% of the head's width, brows a little more).
        bold = 0.075 * r
        eye_x, eye_z = 0.29 * r, 0.02 * r

        # eyes: several drawings, one shown at a time; solid dark shapes with no shine
        self.eye_sets = {}
        for label in ("dot", "open", "wide", "happy", "closed", "half"):
            holder = attach(group(f"{name} eyes {label}"), self.face)
            for sx in (-1, 1):
                cx = sx * eye_x
                if label == "dot":            # a plain tall oval
                    shape(f"{name} eye dot {sx}", ellipse(cx, eye_z, 0.085 * r, 0.115 * r, n=24), INK, 9, holder, lit=0.6)
                elif label in ("open", "wide"):   # shock: a white disc in a ring as bold as the outline, a big pupil
                    white, pupil = (0.15, 0.068) if label == "open" else (0.19, 0.06)
                    shape(f"{name} eye white {label}{sx}", ellipse(cx, eye_z, white * r, white * r, n=32), "#ffffff", 9, holder,
                          ink=bold, lit=0.95, even=True)
                    shape(f"{name} pupil {label}{sx}", ellipse(cx + side * 0.015 * r, eye_z, pupil * r, pupil * r, n=18), INK, 10, holder, lit=0.6)
                elif label == "happy":        # an upside-down U
                    stroke(f"{name} eye happy {sx}", arc(cx, eye_z - 0.07 * r, 0.14 * r, 0.13 * r, 18, 162), bold, INK, 9, holder)
                elif label == "closed":
                    stroke(f"{name} eye closed {sx}", arc(cx, eye_z + 0.07 * r, 0.13 * r, 0.08 * r, 205, 335, n=8), bold, INK, 9, holder)
                elif label == "half":         # bored or doubtful: a flat lid over dark half-ovals
                    shape(f"{name} eye half dot {sx}", [(x, min(z, eye_z - 0.01 * r)) for x, z in ellipse(cx + side * 0.02 * r, eye_z - 0.04 * r, 0.08 * r, 0.075 * r, n=18)], INK, 9, holder, lit=0.6)
                    stroke(f"{name} eye half lid {sx}", [(cx - 0.15 * r, eye_z - 0.01 * r), (cx + 0.15 * r, eye_z - 0.01 * r)], bold, INK, 10, holder)
            self.eye_sets[label] = holder

        # brows: bold strokes, thinner at the ends; they do most of the acting
        self.brow_sets = {}
        for label, tilt in (("none", None), ("flat", 0), ("angry", -1), ("worried", 1), ("up", 0)):
            holder = attach(group(f"{name} brows {label}"), self.face)
            if tilt is not None:
                lift = 0.33 * r if label == "up" else 0.26 * r       # below the hairline: the brows must always show
                for sx in (-1, 1):
                    inner, outer = sx * 0.12 * r, sx * 0.41 * r
                    zi, zo = eye_z + lift + tilt * 0.09 * r, eye_z + lift - tilt * 0.09 * r
                    middle = ((inner + outer) / 2, (zi + zo) / 2 + 0.04 * r)      # a slight arch
                    tapered(f"{name} brow {label}{sx}", [(inner, zi), middle, (outer, zo)], bold * 1.15, INK, 11, holder, ends=0.55)
            self.brow_sets[label] = holder

        # mouths: bold strokes and dark shapes; teeth are white with dark gaps; no red
        mz = -0.35 * r
        self.mouth_sets = {}
        for label in ("smile", "flat", "frown", "open", "small", "grin", "teeth", "o", "wavy"):
            holder = attach(group(f"{name} mouth {label}"), self.face)
            if label == "smile":
                stroke(f"{name} m smile", arc(0, mz + 0.12 * r, 0.25 * r, 0.16 * r, 212, 328, n=12), bold, INK, 9, holder)
            elif label == "flat":
                stroke(f"{name} m flat", [(-0.14 * r, mz), (0.14 * r, mz)], bold, INK, 9, holder)
            elif label == "frown":
                stroke(f"{name} m frown", arc(0, mz - 0.14 * r, 0.2 * r, 0.13 * r, 38, 142, n=10), bold, INK, 9, holder)
            elif label == "open":             # an open laugh
                shape(f"{name} m open", arc(0, mz + 0.08 * r, 0.24 * r, 0.27 * r, 180, 360), INK, 9, holder, lit=0.6)
                shape(f"{name} m tongue", [(x, min(z, mz - 0.08 * r)) for x, z in ellipse(0, mz - 0.13 * r, 0.12 * r, 0.07 * r, n=16)], "#d9727a", 9.6, holder, lit=0.8)
            elif label == "small":
                shape(f"{name} m small", ellipse(0, mz, 0.07 * r, 0.05 * r, n=14), INK, 9, holder, lit=0.6)
            elif label == "o":                # surprise: a small dark oval
                shape(f"{name} m o", ellipse(0, mz - 0.03 * r, 0.08 * r, 0.11 * r, n=20), INK, 9, holder, lit=0.6)
            elif label == "grin":             # a wide crescent, dark inside, with a row of white teeth along its top
                half_w = 0.4 * r

                def top_z(x):
                    return mz + 0.1 * r - 0.06 * r * (1 - (x / half_w) ** 2)
                top = [(half_w * (1 - 2 * i / 16), top_z(half_w * (1 - 2 * i / 16))) for i in range(17)]
                low = [(-half_w * (1 - 2 * i / 16), mz + 0.1 * r - 0.25 * r * (1 - (1 - 2 * i / 16) ** 2) ** 0.85) for i in range(1, 16)]
                shape(f"{name} m grin", top + low, INK, 9, holder, lit=0.6)
                teeth = [(x, z - 0.03 * r) for x, z in top if abs(x) < 0.31 * r]
                teeth += [(x, z - 0.075 * r) for x, z in reversed(teeth)]
                shape(f"{name} m grin teeth", teeth, "#ffffff", 9.4, holder, lit=0.95)
                for i, tx in enumerate((-0.155, -0.05, 0.05, 0.155)):
                    stroke(f"{name} m grin gap {i}", [(tx * r, top_z(tx * r)), (tx * r, top_z(tx * r) - 0.11 * r)], 0.028 * r, INK, 9.6, holder)
                stroke(f"{name} m grin corners", top, bold, INK, 9.7, holder)
            elif label == "teeth":            # clenched: a rounded box of teeth in a grid
                shape(f"{name} m teeth", rounded_box(0, mz, 0.42 * r, 0.24 * r, 0.09 * r), "#ffffff", 9, holder, ink=bold * 0.8, lit=0.95, even=True)
                stroke(f"{name} m teeth line", [(-0.21 * r, mz), (0.21 * r, mz)], 0.035 * r, INK, 9.6, holder)
                for i, tx in enumerate((-0.1, 0, 0.1)):
                    stroke(f"{name} m teeth gap {i}", [(tx * r, mz + 0.12 * r), (tx * r, mz - 0.12 * r)], 0.035 * r, INK, 9.6, holder)
            elif label == "wavy":             # worry
                stroke(f"{name} m wavy", [(-0.18 * r + 0.36 * r * i / 16, mz + 0.035 * r * math.sin(i * math.pi / 4)) for i in range(17)], bold * 0.9, INK, 9, holder)
            self.mouth_sets[label] = holder

        # small marks that carry a feeling: a sweat drop and blush, hidden until mark() shows them
        self.marks = {}
        drop = attach(group(f"{name} sweat"), self.head)
        # a teardrop: pointed on top, round below
        drop_pts = [(0.7 * r + 0.08 * r * math.sin(t) * math.sin(t / 2), 0.22 * r + 0.12 * r * math.cos(t))
                    for t in [i * 2 * math.pi / 28 for i in range(28)]]
        shape(f"{name} sweat drop", drop_pts, "#8fd0ff", 16, drop, ink=bold * 0.7, lit=0.95, even=True)
        self.marks["sweat"] = drop
        blush = attach(group(f"{name} blush"), self.face)
        for sx in (-1, 1):
            shape(f"{name} blush {sx}", ellipse(sx * 0.46 * r, -0.17 * r, 0.14 * r, 0.07 * r, n=16), "#f2a0a0", 8.5, blush, lit=0.9)
        self.marks["blush"] = blush
        for mark in self.marks.values():
            key(mark, 0, scale=0.0001, ease="hold")

        if moustache:
            shape(f"{name} moustache", ellipse(0, mz + 0.2 * r, 0.26 * r, 0.075 * r, n=20), hair_colour, 10, self.face, ink=0.03 * r)

        # hair and hats sit on the head, in front of it

        def cap(top, ends, parting, sweep=0.0):
            """Hair that follows the head: its line comes down to the sides of the face (about eye level),
            rises to `top` in the middle, with a parting line; long light bands follow the dome.
            sweep: how much lower the hairline sits on the right than the left (negative: lower on the left)."""
            t0 = math.degrees(math.asin(max(-0.99, ends / (HEAD_TALL * r))))
            edge = [p for p in head_outline(r, start=t0, end=180 - t0, n=48)]
            xe = abs(edge[0][0])

            def line_z(x):
                return ends + (top - ends) * max(0.0, 1 - (x / xe) ** 2) ** 0.8 - sweep * 0.5 * (x / xe + 1) * (1 - (x / xe) ** 2) ** 0.5
            line = [(-xe + 2 * xe * i / 24, line_z(-xe + 2 * xe * i / 24)) for i in range(1, 24)]
            # the hair fills the head's own outline above the hairline, so only the hairline needs a line of its own
            shape(f"{name} hair", edge + line, hair_colour, 12, self.head, shade=0.3, side=0.12)
            stroke(f"{name} hairline", [edge[-1]] + line + [edge[0]], ink * 1.1, INK, 12.4, self.head)
            stroke(f"{name} hair parting", [(parting, line_z(parting) - 0.01 * r), (parting * 0.92, line_z(parting) + 0.17 * r)],
                   0.035 * r, INK, 12.6, self.head)
            # one broad soft band and two fine ones
            for i, (k, width, light) in enumerate(((0.84, 0.1, 0.16), (0.7, 0.04, 0.3), (0.95, 0.035, 0.3))):
                band = [p for p in head_outline(r * k, start=48 + 6 * i, end=150 - 4 * i, n=18) if p[1] > line_z(p[0]) + 0.07 * r + width * r / 2]
                if len(band) >= 3:
                    tapered(f"{name} hair band {i}", band, width * r, _lighter(hair_colour, light), 12.5, self.head, lit=0.85, ends=0.2)

        if hair == "top":
            cap(top=0.42 * r, ends=-0.12 * r, parting=-side * 0.2 * r)
        elif hair == "side":
            cap(top=0.5 * r, ends=-0.1 * r, parting=side * 0.38 * r, sweep=-side * 0.22 * r)
        elif hair == "curly":
            for i in range(9):
                a = math.radians(15 + i * 150 / 8)
                shape(f"{name} curl {i}", ellipse(r * 0.92 * math.cos(a), HEAD_TALL * r * 0.92 * math.sin(a), 0.3 * r, 0.3 * r, n=18), hair_colour, 12, self.head, ink=ink * 0.6, even=True)
        elif hair == "bun":
            shape(f"{name} bun", ellipse(0, r * 1.02, 0.3 * r, 0.26 * r, n=20), hair_colour, 6, self.head, ink=ink, even=True)
            cap(top=0.45 * r, ends=0.0, parting=0.0)
        if hat == "cap":
            shape(f"{name} cap", ellipse(0, 0.25 * r, r * 1.02, r * 0.85, n=30, start=0, end=180), hat_colour, 13, self.head, ink=ink)
            shape(f"{name} cap peak", rounded_box(side * 0.75 * r, 0.27 * r, 0.9 * r, 0.13 * r, 0.06 * r), hat_colour, 14, self.head, ink=ink)
        elif hat == "brim":
            shape(f"{name} hat crown", rounded_box(0, 0.85 * r, 1.15 * r, 0.75 * r, 0.25 * r, top_scale=0.85), hat_colour, 13, self.head, ink=ink)
            shape(f"{name} hat brim", ellipse(0, 0.5 * r, 1.55 * r, 0.16 * r, n=30), hat_colour, 14, self.head, ink=ink)
        elif hat == "beanie":
            shape(f"{name} beanie", ellipse(0, 0.3 * r, r * 1.04, r * 0.9, n=30, start=0, end=180), hat_colour, 13, self.head, ink=ink)
            shape(f"{name} beanie band", rounded_box(0, 0.33 * r, 2.12 * r, 0.24 * r, 0.1 * r), detail_colour, 14, self.head, ink=ink)
        elif hat == "chef":
            for i, (dx, dz, rr) in enumerate(((-0.45, 1.25, 0.5), (0.45, 1.25, 0.5), (0, 1.45, 0.55))):
                shape(f"{name} chef puff {i}", ellipse(dx * r, dz * r, rr * r, rr * r, n=22), "#ffffff", 12 + i, self.head, ink=ink, lit=0.6)
            shape(f"{name} chef band", rounded_box(0, 0.82 * r, 1.5 * r, 0.42 * r, 0.08 * r), "#ffffff", 15.2, self.head, ink=ink, lit=0.6)

        self.expression(0, eyes="dot", mouth="smile", brows="none")
        PEOPLE.append(self)

    # ----- where things are -----

    @property
    def at(self):
        return (self.root.location.x, self.root.location.y)

    def head_point(self):
        return (self.root.location.x, self.root.location.y, self.head_z)

    # ----- face -----

    def expression(self, t, eyes=None, mouth=None, brows=None, blink=True):
        """Change the drawn face at second t (put t on the key word of the line).

        eyes: dot, open, wide, happy, closed, half.   brows: none, flat, angry, worried, up.
        mouth: smile, flat, frown, open, small, grin, o, wavy.
        blink: a new pair of eyes comes in through two closed frames, as a real change of mind does.
        """
        if eyes:
            if blink and t > 0.1 and eyes != getattr(self, "_eyes", None) and eyes != "closed":
                _show(self.eye_sets, "closed", t - 2 / 30)
            _show(self.eye_sets, eyes, t)
            self._eyes = eyes
        if mouth:
            _show(self.mouth_sets, mouth, t)
            self._mouth = mouth
        if brows:
            _show(self.brow_sets, brows, t)

    def mark(self, kind, t0, t1):
        """Show a feeling mark from t0 to t1: "sweat" (a drop that slides down the head) or "blush"."""
        ob = self.marks[kind]
        key(ob, 0, scale=0.0001, ease="hold")
        key(ob, t0, scale=0.0001, at=(0, 0, 0), ease="out")
        key(ob, t0 + 0.12, scale=1.0, ease="hold" if kind == "blush" else "linear")
        if kind == "sweat":
            key(ob, t1 - 0.1, scale=1.0, at=(0, 0, -0.18 * self.head_r), ease="linear")
        key(ob, t1, scale=0.0001, ease="hold")

    def blink(self, t):
        back = getattr(self, "_eyes", "dot")
        _show(self.eye_sets, "closed", t)
        _show(self.eye_sets, back, t + 0.12)

    def talk(self, t0, t1, seed=None, rest="smile"):
        """Mouth flaps and a bobbing head for a spoken line; ends on the `rest` mouth."""
        rng = random.Random(seed if seed is not None else zlib.crc32(f"{self.name} {round(t0 * 100)}".encode()))
        t = t0
        while t < t1 - 0.1:
            _show(self.mouth_sets, rng.choice(("open", "open", "o")), t)
            t += 0.10 + 0.06 * rng.random()
            _show(self.mouth_sets, rng.choice(("small", "flat")), t)
            t += 0.07 + 0.07 * rng.random()
        _show(self.mouth_sets, rest, t1)
        self._mouth = rest
        t = t0
        while t < t1:
            key(self.neck, t, rot=(0, rng.uniform(-5, 5), 0))
            key(self.body, t, at=(0, 0, self.rest_z + rng.uniform(0, 0.012) * self.h))
            t += 0.22 + 0.16 * rng.random()
        key(self.neck, t1, rot=(0, 0, 0))
        key(self.body, t1, at=(0, 0, self.rest_z))

    def tilt_head(self, t0, t1, degrees=10, ease="inout"):
        """Tilt the head to the viewer's right (positive) or left."""
        key(self.neck, t0, rot=tuple(math.degrees(a) for a in self.neck.rotation_euler), ease=ease)
        key(self.neck, t1, rot=(0, degrees, 0), ease=ease)

    # ----- body -----

    def lean(self, t0, t1, degrees=8, ease="inout"):
        """Lean the whole body to the viewer's right (positive) or left."""
        key(self.body, t0, rot=tuple(math.degrees(a) for a in self.body.rotation_euler), ease=ease)
        key(self.body, t1, rot=(0, degrees, 0), ease=ease)

    def hop(self, t0, t1, height=0.18):
        """A squash, a jump and a landing: joy, surprise, a big line."""
        span = t1 - t0
        key(self.body, t0, at=(0, 0, self.rest_z), scale=1, ease="inout")
        key(self.body, t0 + span * 0.2, at=(0, 0, self.rest_z - 0.03 * self.h), scale=(1.07, 1, 0.9), ease="out")
        key(self.body, t0 + span * 0.55, at=(0, 0, self.rest_z + height), scale=(0.95, 1, 1.07), ease="in")
        key(self.body, t0 + span * 0.85, at=(0, 0, self.rest_z - 0.02 * self.h), scale=(1.06, 1, 0.92), ease="out")
        key(self.body, t1, at=(0, 0, self.rest_z), scale=1)
        for leg in self.legs.values():  # legs stay on the ground while the body squashes
            key(leg, t0, scale=1)
            key(leg, t0 + span * 0.2, scale=(1, 1, 0.9))
            key(leg, t0 + span * 0.55, scale=1)
            key(leg, t1, scale=1)

    def arm(self, side, t0, t1, up=0, bend=0, ease="inout"):
        """Move an arm ("left" / "right" as the viewer sees it).

        up: 0 hangs down, 90 points straight out to the side, 170 points up.
        bend: the elbow, 0 straight, 90 a right angle (bends upward/inward).
        """
        sx = -1 if side == "left" else 1
        shoulder, elbow = self.arms[side], self.elbows[side]
        key(shoulder, t0, rot=tuple(math.degrees(a) for a in shoulder.rotation_euler), ease=ease)
        key(elbow, t0, rot=tuple(math.degrees(a) for a in elbow.rotation_euler), ease=ease)
        key(shoulder, t1, rot=(0, -sx * (14 + up), 0), ease=ease)
        key(elbow, t1, rot=(0, -sx * bend, 0), ease=ease)

    def wave(self, side, t0, t1):
        sx = -1 if side == "left" else 1
        self.arm(side, t0, t0 + 0.25, up=120, bend=30, ease="out")
        t, flip = t0 + 0.25, 1
        while t < t1 - 0.25:
            key(self.elbows[side], t, rot=(0, -sx * (30 + 30 * flip), 0))
            t, flip = t + 0.16, -flip
        self.arm(side, t1 - 0.25, t1)

    def walk(self, t0, t1, to, steps_per_second=3.0, swing=22):
        """Walk in a straight line to (x, y): the body bobs and the legs scissor."""
        x0, y0 = self.at
        key(self.root, t0, at=(x0, y0, 0), ease="linear")
        key(self.root, t1, at=(to[0], to[1], 0), ease="linear")
        steps = max(2, round((t1 - t0) * steps_per_second))
        step = (t1 - t0) / steps
        for i in range(steps + 1):
            t = t0 + i * step
            s = 0 if i in (0, steps) else (swing if i % 2 else -swing)
            key(self.legs["left"], t, rot=(0, s, 0))
            key(self.legs["right"], t, rot=(0, -s, 0))
            key(self.body, t, at=(0, 0, self.rest_z))
            if i < steps:
                key(self.body, t + step / 2, at=(0, 0, self.rest_z + 0.025 * self.h))

    def hold(self, thing, side="right", at=(0, 0, 0)):
        """Put a prop in a hand (it is drawn in front of the body)."""
        thing.parent = self.hand[side]
        thing.location = (at[0], at[1] - 16 * STEP, at[2])
        return thing


def _below(pts, cut):
    """The part of a shape below the height `cut` (for trousers on a bean body)."""
    out = []
    n = len(pts)
    for i in range(n):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]
        if z0 <= cut:
            out.append((x0, z0))
        if (z0 - cut) * (z1 - cut) < 0:
            f = (cut - z0) / (z1 - z0)
            out.append((x0 + (x1 - x0) * f, cut))
    return out


def _band(pts, low, high):
    """The part of a shape between two heights (a stripe across a body)."""
    return [(x, min(max(z, low), high)) for x, z in _below(pts, high) if True]


def _lighter(colour, by):
    h = colour.lstrip("#")
    c = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(v + (255 - v) * by):02x}" for v in c)


def flat_person(name, **options):
    """A flat cartoon person.

    at=(x, y), height (metres), shirt / skin / pants colours, looks="left" or "right",
    hair: None, "top", "side", "curly", "bun" (+ hair_colour),
    hat: None, "cap", "brim", "beanie", "chef" (+ hat_colour),
    detail: None, "stripe", "tie", "buttons", "apron", "lanyard" (+ detail_colour), moustache=True.
    pants colours the lower part of the body, with a belt line.
    seat: sit on something this high (metres, the top of a chair's cushion); put the chair's middle at `at`,
    and pass the chair's handle as chair= so the checks know the person may touch it.
    """
    return FlatPerson(name, **options)


def _turn_to_cameras():
    """Before rendering: every flat person turns (around the upright axis only) to face
    whichever camera is filming at that moment."""
    flat_people = [p for p in PEOPLE if getattr(p, "flat", False)]
    filming = shots()
    for person in flat_people:
        for s in filming:
            turn = person.root.constraints.new("LOCKED_TRACK")
            turn.name = f"face {s['name']}"
            turn.target = s["cam"]
            turn.track_axis = "TRACK_NEGATIVE_Y"
            turn.lock_axis = "LOCK_Z"
            if len(filming) > 1:
                for other in filming:
                    turn.influence = 1.0 if other is s else 0.0
                    # turn at the start of a cross-fade, so the new camera never sees anyone from behind
                    turn.keyframe_insert("influence", frame=frame(other["start"] - (other.get("dissolve") or 0) / 2))
                from .move import fcurves
                for curve in fcurves(person.root):
                    if "influence" in curve.data_path:
                        for point in curve.keyframe_points:
                            point.interpolation = "CONSTANT"


on_finish(_turn_to_cameras)
