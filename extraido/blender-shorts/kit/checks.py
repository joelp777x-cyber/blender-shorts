"""Checks with numbers, run on test frames before any long render.

They catch what wastes a render: a camera inside a wall, a hidden face,
two people walking through each other, a person out of frame, the wrong thing in focus.
"""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from .people import PEOPLE
from .stage import frame, seconds_of, shots


def _ray(scene, depsgraph, start, end):
    """First real thing between two points (the haze box and other see-through helpers are skipped)."""
    start, end = Vector(start), Vector(end)
    for _ in range(8):
        direction = end - start
        distance = direction.length
        if distance < 1e-4:
            return None
        hit, where, _n, _i, ob, _m = scene.ray_cast(depsgraph, start, direction.normalized(), distance=distance)
        if not hit:
            return None
        if ob.get("kit_ignore") or ob.get("kit_see_through"):
            start = where + direction.normalized() * 1e-3
            continue
        return ob, where
    return None


def _belongs_to(ob, person):
    """Is this part of the person, or of the chair they sit in?"""
    own = {person.root, getattr(person, "chair", None)} - {None}
    while ob is not None:
        if ob in own:
            return True
        ob = ob.parent
    return False


def check_frame(t):
    """Returns a list of (level, message) for second `t`. level is 'FAIL' or 'warn'."""
    scene = bpy.context.scene
    scene.frame_set(frame(t))
    depsgraph = bpy.context.evaluated_depsgraph_get()
    cam = scene.camera
    found = []
    if cam is None:
        return [("FAIL", "no camera films this moment: add shot(cam, start, end)")]
    cam_at = cam.matrix_world.translation

    # 1. Camera inside or right against something.
    for direction in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((0, 0, -1))):
        reach = min(0.25, 1.5 * cam.get("kit_near", 1.0))     # a camera made for close-ups (near=) may come closer
        near = _ray(scene, depsgraph, cam_at, cam_at + direction * reach)
        if near:
            found.append(("FAIL", f"camera '{cam.name}' is within {reach * 100:.0f} cm of '{near[0].name}': it is inside or against it"))
            break
    if cam_at.z < 0.05:
        found.append(("FAIL", f"camera '{cam.name}' is at or under the ground (z = {cam_at.z:.2f})"))

    # 2. Each person: in frame? face hidden?
    in_frame = []
    for p in PEOPLE:
        head = p.head.matrix_world.translation
        x, y, depth = world_to_camera_view(scene, cam, head)
        if depth <= 0 or not (-0.05 <= x <= 1.05 and -0.05 <= y <= 1.05):
            continue
        in_frame.append(p)
        if not (0.08 <= x <= 0.92 and 0.06 <= y <= 0.90):
            found.append(("warn", f"{p.name}'s head is at the edge of the picture (x {x:.2f}, y {y:.2f}; captions and buttons cover the edges)"))
        blocker = _ray(scene, depsgraph, cam_at, head)
        if blocker and not _belongs_to(blocker[0], p):
            found.append(("FAIL", f"{p.name}'s face is hidden behind '{blocker[0].name}'"))
        facing = (p.head.matrix_world.to_quaternion() @ Vector((0, -1, 0))).dot((cam_at - head).normalized())
        if facing < -0.2:
            found.append(("warn", f"{p.name} has their back to the camera"))
    if PEOPLE and not in_frame:
        found.append(("warn", "nobody is in the picture at this moment (fine for a place shot, wrong for a story beat)"))

    # 3. People walking through each other.
    for i, a in enumerate(PEOPLE):
        for b in PEOPLE[i + 1:]:
            gap = (a.root.matrix_world.translation.xy - b.root.matrix_world.translation.xy).length
            if gap < getattr(a, "radius", 0.33 * a.h) + getattr(b, "radius", 0.33 * b.h):
                found.append(("FAIL", f"{a.name} and {b.name} overlap (their feet are {gap:.2f} m apart)"))

    # 4. People standing inside props (a ray from the head straight ahead at chest height is cheap and telling).
    for p in in_frame:
        chest = p.root.matrix_world.translation + Vector((0, 0, 0.45 * p.h))
        for direction in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0))):
            hit = _ray(scene, depsgraph, chest + direction * 0.3 * p.h, chest + direction * 0.02)
            if hit and not _belongs_to(hit[0], p) and (hit[1] - chest).length < 0.2 * p.h:
                found.append(("FAIL", f"{p.name} is standing inside '{hit[0].name}'"))
                break

    # 5. Focus: is the sharp distance on a person in frame?
    dof = cam.data.dof
    if dof.use_dof and in_frame:
        focus_at = dof.focus_object.matrix_world.translation if dof.focus_object else None
        focus_distance = (focus_at - cam_at).length if focus_at is not None else dof.focus_distance
        nearest = min(abs((p.head.matrix_world.translation - cam_at).length - focus_distance) for p in in_frame)
        # Rough depth that still looks sharp: grows with distance squared and f-number, shrinks with lens squared.
        lens_m = cam.data.lens / 1000
        sharp = 2 * focus_distance ** 2 * dof.aperture_fstop * 0.00003 / (lens_m ** 2)
        if nearest > max(sharp, 0.15):
            found.append(("warn", f"nobody is in focus: the sharp distance is {focus_distance:.1f} m and the nearest face is {nearest:.1f} m off it"))
    return found


def default_times():
    """Three moments per shot: just after it starts, the middle, just before it ends."""
    times = []
    for s in shots():
        span = s["end"] - s["start"]
        times += [s["start"] + min(0.1, span / 4), s["start"] + span / 2, s["end"] - min(0.1, span / 4)]
    if not times:
        scene = bpy.context.scene
        end = seconds_of(scene.frame_end)
        times = [0.0, end / 2, end]
    return [round(t, 2) for t in times]


def run_checks(times=None):
    """Print a report and return the number of FAILs."""
    times = times or default_times()
    fails = 0
    print("\n=== CHECKS ===")
    for t in times:
        results = check_frame(t)
        cam = bpy.context.scene.camera
        if not results:
            print(f"  {t:6.2f}s  ok      ({cam.name if cam else '-'})")
        for level, message in results:
            fails += level == "FAIL"
            print(f"  {t:6.2f}s  {level:5}   {message}")
    print(f"=== {fails} FAIL ===\n")
    return fails
