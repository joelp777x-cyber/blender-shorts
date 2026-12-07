"""Movement: keyframes in seconds, with named eases."""
import math
import bpy
from .stage import frame

# name -> (interpolation, easing)
EASES = {
    "smooth": ("BEZIER", "AUTO"),       # eases in and out; flows through middle keys
    "linear": ("LINEAR", "AUTO"),
    "in": ("CUBIC", "EASE_IN"),         # starts slow
    "out": ("CUBIC", "EASE_OUT"),       # ends slow
    "inout": ("CUBIC", "EASE_IN_OUT"),
    "overshoot": ("BACK", "EASE_OUT"),  # goes a little past, then settles
    "bounce": ("BOUNCE", "EASE_OUT"),
    "hold": ("CONSTANT", "AUTO"),       # jumps at the next key
}


def fcurves(idblock):
    """All animation curves of an object, light, material tree... (works with layered actions)."""
    data = getattr(idblock, "animation_data", None)
    if not data or not data.action:
        return []
    action = data.action
    found = []
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    found.extend(bag.fcurves)
    elif hasattr(action, "fcurves"):
        found.extend(action.fcurves)
    return found


def _set_ease(idblock, data_path, frame_number, ease):
    interpolation, easing = EASES[ease]
    for curve in fcurves(idblock):
        if curve.data_path != data_path:
            continue
        for point in curve.keyframe_points:
            if abs(point.co.x - frame_number) < 0.5:
                point.interpolation = interpolation
                point.easing = easing


def key_value(owner, data_path, t, value=None, ease="smooth", idblock=None):
    """Keyframe any property, e.g. key_value(light.data, "energy", 2.0, 500).

    `idblock` is the thing that owns the animation when `owner` is a part of it
    (for a node socket, pass the node tree).
    """
    if value is not None:
        setattr(owner, data_path, value)
    owner.keyframe_insert(data_path, frame=frame(t))
    holder = idblock or getattr(owner, "id_data", owner)
    full_path = data_path
    try:
        full_path = owner.path_from_id(data_path)
    except (ValueError, AttributeError, TypeError):
        pass
    _set_ease(holder, full_path, frame(t), ease)


def key(ob, t, at=None, rot=None, scale=None, ease="smooth"):
    """Put `ob` at a place / rotation (degrees) / scale at second `t`.

    `ease` describes the stretch that STARTS at this key.
    Anything left as None is not keyed.
    """
    if at is not None:
        ob.location = at
        ob.keyframe_insert("location", frame=frame(t))
        _set_ease(ob, "location", frame(t), ease)
    if rot is not None:
        ob.rotation_euler = [math.radians(a) for a in rot]
        ob.keyframe_insert("rotation_euler", frame=frame(t))
        _set_ease(ob, "rotation_euler", frame(t), ease)
    if scale is not None:
        ob.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
        ob.keyframe_insert("scale", frame=frame(t))
        _set_ease(ob, "scale", frame(t), ease)


def move(ob, t0, t1, at=None, rot=None, scale=None, ease="smooth"):
    """Go from where `ob` is now (held until t0) to the new values at t1."""
    current_rot = [math.degrees(a) for a in ob.rotation_euler]
    key(ob, t0,
        at=tuple(ob.location) if at is not None else None,
        rot=current_rot if rot is not None else None,
        scale=tuple(ob.scale) if scale is not None else None,
        ease=ease)
    key(ob, t1, at=at, rot=rot, scale=scale, ease=ease)


def appear(ob, t):
    """Keep `ob` out of sight until second t, then show it (a light coming on, a thing popping in)."""
    key(ob, 0, scale=0.00001, ease="hold")
    key(ob, t, scale=1, ease="hold")


def show_between(ob, t0, t1):
    """Show `ob` only from second t0 to second t1 (a screen page, a caption, a thing that comes and goes).

    Use this instead of appear() plus vanish() on the same thing: each of those keys second 0, so the
    second call undoes the first. t0 = 0 means shown from the start.
    """
    key(ob, 0, scale=1 if t0 <= 0 else 0.00001, ease="hold")
    if t0 > 0:
        key(ob, t0, scale=1, ease="hold")
    key(ob, t1, scale=0.00001, ease="hold")


def vanish(ob, t):
    """Show `ob` until second t, then take it out of sight."""
    key(ob, 0, scale=1, ease="hold")
    key(ob, t, scale=0.00001, ease="hold")
