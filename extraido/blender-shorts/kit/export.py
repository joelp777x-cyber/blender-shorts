"""Hand the finished scene to another renderer: one .glb file (shapes, people, movement, cameras)
plus scene.json (shots, lenses, the sun, the lawns)."""
import json
import os
import bpy
from .look import SUN, LAMPS
from .nature import LAWNS
from .stage import shots, frame, dissolves


def export_scene(folder):
    os.makedirs(folder, exist_ok=True)
    scene = bpy.context.scene
    for ob in scene.objects:           # grass and haze are rebuilt on the other side from scene.json
        if ob.get("kit_ignore"):
            ob.hide_render = True
    wanted = dict(
        filepath=os.path.join(folder, "scene.glb"), export_format="GLB", export_yup=True, export_apply=True,
        export_cameras=True, export_lights=False, export_extras=True, export_animations=True,
        export_bake_animation=True, export_force_sampling=True, export_frame_range=True,
        export_animation_mode="SCENE", use_renderable=True, export_optimize_animation_size=False,
        export_optimize_animation_keep_anim_object=True,
    )
    known = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k: v for k, v in wanted.items() if k in known})
    sun = dict(SUN)
    if sun.get("photo"):               # the sky photo travels with the scene
        import shutil
        shutil.copyfile(sun["photo"], os.path.join(folder, "sky.hdr"))
        sun["photo"] = "sky.hdr"
    info = dict(
        name=scene.name, fps=scene.render.fps, frames=scene.frame_end, width=scene.render.resolution_x,
        height=scene.render.resolution_y, sun=sun, lawns=LAWNS, lamps=LAMPS,
        shots=[dict(name=s["name"], camera=s["cam"].name, start_frame=frame(s["start"]), end_frame=frame(s["end"]) - 1,
                    lens=s["cam"].data.lens, fstop=s["cam"].data.dof.aperture_fstop,
                    focus=s["cam"].data.dof.focus_object.name if s["cam"].data.dof.focus_object else None,
                    near=s["cam"].get("kit_near"))
               for s in shots()],
        dissolves=[dict(before=shots().index(a), after=shots().index(b), first=f0, last=f1) for a, b, f0, f1 in dissolves()],
    )
    with open(os.path.join(folder, "scene.json"), "w") as handle:
        json.dump(info, handle, indent=1)
    print(f"=== EXPORTED {folder}/scene.glb and scene.json ===")
