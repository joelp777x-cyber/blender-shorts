"""The stage: a new empty Short, time in seconds, and shots (which camera films when)."""
import bpy

_state = {"fps": 30, "shots": []}
_before_render = []


def new_short(name, seconds, fps=30, size=(1080, 1920)):
    """Start from an empty file. Call this first."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = name
    scene.render.fps = fps
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.frame_start = 1
    scene.frame_end = max(1, round(seconds * fps))
    _state["fps"] = fps
    _state["shots"] = []
    return scene


def frame(seconds):
    """Seconds on the timeline -> frame number (second 0 is frame 1)."""
    return 1 + round(seconds * _state["fps"])


def seconds_of(frame_number):
    return (frame_number - 1) / _state["fps"]


def shot(cam, start, end, name=None, dissolve=0.0):
    """From `start` to `end` (seconds) the Short is filmed by `cam`.
    dissolve: seconds of cross-fade from the shot before, centred on `start` (0.2 is a quick blend
    between places; 0 is a hard cut). Both ways of drawing do it."""
    scene = bpy.context.scene
    marker = scene.timeline_markers.new(name or cam.name, frame=frame(start))
    marker.camera = cam
    if scene.camera is None or frame(start) <= 1:
        scene.camera = cam
    _state["shots"].append({"name": name or cam.name, "cam": cam, "start": start, "end": end, "dissolve": dissolve})
    return marker


def dissolves():
    """Every cross-fade: (shot before, shot after, first frame, last frame). Frame f shows
    the shot after at (f - first + 0.5) / (last - first + 1) of full strength."""
    found = []
    ordered = sorted(_state["shots"], key=lambda s: s["start"])
    for before, after in zip(ordered, ordered[1:]):
        d = after.get("dissolve") or 0.0
        if d > 0:
            first = frame(after["start"] - d / 2)
            last = frame(after["start"] + d / 2) - 1
            if last >= first:
                found.append((before, after, first, last))
    return found


def shots():
    return list(_state["shots"])


def on_finish(function):
    """Register something to run once, just before checking and rendering."""
    if function not in _before_render:
        _before_render.append(function)


def run_finish_hooks():
    for function in _before_render:
        function()
