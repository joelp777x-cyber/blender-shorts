"""Rendering: quality levels, test frames, the full Short, and a log of how long it all took."""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import time
import bpy
from .checks import run_checks, default_times
from .stage import dissolves
from .stage import frame, seconds_of, run_finish_hooks
from .move import fcurves

QUALITIES = {
    # draft: Blender's fast engine. For blocking, timing, checking the story.
    "draft": dict(engine="EEVEE", samples=24, blur=False),
    # good: the real light (path tracing), cleaned up by the denoiser. For look checks and most finals.
    "good": dict(engine="CYCLES", samples=48, noise=0.05, bounces=6, blur=False),
    # best: more samples and motion blur. For the final when you have the time.
    "best": dict(engine="CYCLES", samples=160, noise=0.02, bounces=8, blur=True),
}


def _use_graphics_card(scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    # Apple chips: the hardware ray tracer crashed at random on scenes with a lot of small
    # geometry (grass) in Blender 5.3. The built-in tracer is as fast here and does not crash.
    if hasattr(prefs, "metalrt"):
        try:
            prefs.metalrt = "OFF"
        except TypeError:
            pass
    for kind in ("OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.refresh_devices()
        cards = [d for d in prefs.devices if d.type != "CPU"]
        if cards:
            for device in prefs.devices:
                device.use = device.type != "CPU"
            scene.cycles.device = "GPU"
            return f"{kind}: {cards[0].name}"
    scene.cycles.device = "CPU"
    return "CPU only (no supported graphics card found: expect long renders, use 'draft' more)"


def apply_quality(scene, quality):
    q = QUALITIES[quality]
    render = scene.render
    render.image_settings.file_format = "PNG"
    render.image_settings.color_mode = "RGB"
    render.image_settings.compression = 15
    render.use_persistent_data = True
    render.use_motion_blur = q["blur"]
    if q["engine"] == "CYCLES":
        render.engine = "CYCLES"
        cycles = scene.cycles
        device = _use_graphics_card(scene)
        cycles.samples = q["samples"]
        cycles.use_adaptive_sampling = True
        cycles.adaptive_threshold = q["noise"]
        cycles.use_denoising = True
        try:
            cycles.denoiser = "OPENIMAGEDENOISE"
            cycles.denoising_use_gpu = cycles.device == "GPU"
        except (TypeError, AttributeError):
            pass
        cycles.max_bounces = q["bounces"]
        cycles.volume_bounces = 1
        cycles.sample_clamp_indirect = 8.0
        cycles.caustics_reflective = False
        cycles.caustics_refractive = False
        return f"Cycles, {q['samples']} samples, {device}"
    for name in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            render.engine = name
            break
        except TypeError:
            continue
    eevee = scene.eevee
    eevee.taa_render_samples = q["samples"]
    for prop, value in (("use_raytracing", True), ("use_shadows", True), ("use_volumetric_shadows", True),
                        ("volumetric_tile_size", "4"), ("volumetric_samples", 96), ("volumetric_end", 150.0)):
        if hasattr(eevee, prop):
            try:
                setattr(eevee, prop, value)
            except TypeError:
                pass
    return f"EEVEE, {q['samples']} samples"


def _keep_lamps_barely_on():
    """A lamp that is fully off (0 watts) drops out of the render, and when the number of
    lamps changes between two frames the graphics card can crash with haze in the scene
    (seen on Apple Metal, Blender 5.3). So "off" becomes 0.01 watts: invisible, but still there.
    """
    floor = 0.01
    for light in bpy.data.lights:
        light.energy = max(light.energy, floor)
        for curve in fcurves(light):
            if curve.data_path != "energy":
                continue
            for point in curve.keyframe_points:
                if point.co.y < floor:
                    point.co.y = floor
                    point.handle_left.y = max(point.handle_left.y, floor)
                    point.handle_right.y = max(point.handle_right.y, floor)
            curve.update()


def _arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="short.py")
    p.add_argument("--stills", help="'auto' or seconds, e.g. 0.5,2,4.2")
    p.add_argument("--final", action="store_true", help="render every frame and make the video")
    p.add_argument("--quality", default="good", choices=sorted(QUALITIES))
    p.add_argument("--scale", type=int, default=None, help="picture size in percent (stills default to 50)")
    p.add_argument("--out", default=None)
    p.add_argument("--audio", default=None, help="a sound file to put under the video")
    p.add_argument("--from", dest="start", type=float, default=None, help="render only from this second")
    p.add_argument("--to", dest="end", type=float, default=None)
    p.add_argument("--export", default=None, help="write the scene as scene.glb + scene.json into this folder, for another renderer")
    p.add_argument("--force", action="store_true", help="render the final even when a check fails")
    return p.parse_args(argv)


def _log(out, entry):
    entry["when"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(os.path.join(out, "log.jsonl"), "a") as handle:
        handle.write(json.dumps(entry) + "\n")


def _ffmpeg():
    return shutil.which("ffmpeg")


def _sheet(paths, target, columns=6, width=360):
    if not _ffmpeg() or not paths:
        return None
    rows = -(-len(paths) // columns)
    columns = min(columns, len(paths))
    listing = target + ".txt"
    with open(listing, "w") as handle:
        for path in paths:
            handle.write(f"file '{path}'\nduration 1\n")
    command = [_ffmpeg(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listing,
               "-vf", f"scale={width}:-1,tile={columns}x{rows}:padding=6:color=white", "-frames:v", "1", target]
    done = subprocess.run(command, capture_output=True, text=True)
    os.remove(listing)
    return target if done.returncode == 0 else None


def _cross_fade(scene, folder, first, last):
    """Each cross-fade: render the frames again through the other shot's camera, then mix the two pictures."""
    fades = [d for d in dissolves() if d[3] >= first and d[2] <= last]
    if not fades:
        return
    if not _ffmpeg():
        print("=== ffmpeg not found: cross-fades are left as hard cuts ===")
        return
    other_folder = os.path.join(folder, "other")
    os.makedirs(other_folder, exist_ok=True)
    keep_path, keep_markers = scene.render.filepath, [(m, m.camera) for m in scene.timeline_markers]
    for before, after, f0, f1 in fades:
        for f in range(max(f0, first), min(f1, last) + 1):
            scene.frame_set(f)
            showing = scene.camera
            other = before["cam"] if showing == after["cam"] else after["cam"]
            for marker, _ in keep_markers:       # markers would switch the camera back while rendering
                marker.camera = other
            scene.camera = other
            scene.render.filepath = os.path.join(other_folder, f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            for marker, cam in keep_markers:
                marker.camera = cam
            p = (f - f0 + 0.5) / (f1 - f0 + 1)              # how far in the shot after is
            main = os.path.join(folder, f"{f:04d}.png")
            a, b = (main, scene.render.filepath) if showing == before["cam"] else (scene.render.filepath, main)
            mixed = os.path.join(other_folder, f"mixed-{f:04d}.png")
            subprocess.run([_ffmpeg(), "-y", "-loglevel", "error", "-i", a, "-i", b, "-filter_complex",
                            f"[0][1]blend=all_expr='A*{1 - p:.4f}+B*{p:.4f}'", mixed], check=True)
            os.replace(mixed, main)
    scene.render.filepath = keep_path
    shutil.rmtree(other_folder, ignore_errors=True)
    print(f"=== cross-fades mixed: {len(fades)} ===")


def finish(script_file=None):
    """Call this last. It checks the Short, then renders what the command line asked for."""
    args = _arguments()
    scene = bpy.context.scene
    here = os.path.dirname(os.path.abspath(script_file or sys.argv[sys.argv.index("-P") + 1] if "-P" in sys.argv else "."))
    out = os.path.abspath(args.out or os.path.join(here, "out"))
    os.makedirs(out, exist_ok=True)
    run_finish_hooks()
    _keep_lamps_barely_on()
    setup = apply_quality(scene, args.quality)
    fps = scene.render.fps
    total = scene.frame_end - scene.frame_start + 1
    print(f"\n=== {scene.name}: {total} frames, {total / fps:.1f} s at {fps} fps, {scene.render.resolution_x}x{scene.render.resolution_y} | {args.quality}: {setup} ===")
    try:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "short.blend"), check_existing=False)
    except RuntimeError as problem:
        print("could not save short.blend:", problem)

    times = None
    if args.stills and args.stills != "auto":
        times = [float(t) for t in args.stills.split(",") if t.strip()]
    from .assets import report as asset_report
    asset_report()
    fails = run_checks(times)
    if args.export:                    # hand the scene to the quick draw (web/); Blender draws nothing itself
        from .export import export_scene
        export_scene(os.path.abspath(args.export))
        return

    if args.stills:
        times = times or default_times()
        scene.render.resolution_percentage = args.scale or 50
        folder = os.path.join(out, "stills")
        os.makedirs(folder, exist_ok=True)
        for old in glob.glob(os.path.join(folder, "*.png")):
            os.remove(old)
        paths, took = [], []
        for t in times:
            path = os.path.join(folder, f"t{t:06.2f}.png")
            scene.frame_set(frame(t))
            scene.render.filepath = path
            started = time.time()
            bpy.ops.render.render(write_still=True)
            took.append(time.time() - started)
            paths.append(path)
            print(f"  still {t:6.2f}s  {took[-1]:5.1f} s  {path}")
        sheet = _sheet(paths, os.path.join(out, "sheet.png"))
        typical = sorted(took)[len(took) // 2]
        full_size = typical * (100 / scene.render.resolution_percentage) ** 2
        estimate = full_size * total / 60
        print(f"=== STILLS done: {sum(took):.0f} s for {len(times)} frames at {scene.render.resolution_percentage}% size ===")
        print(f"=== ESTIMATE for the whole Short at full size, {args.quality}: about {estimate:.0f} min (rough: first frames carry set-up time) ===")
        if sheet:
            print(f"=== SHEET {sheet} (left to right, top to bottom: {', '.join(f'{t:g}s' for t in times)}) ===")
        _log(out, dict(kind="stills", quality=args.quality, setup=setup, scale=scene.render.resolution_percentage,
                       times=times, seconds=[round(s, 1) for s in took], fails=fails, estimate_minutes=round(estimate, 1)))

    if args.final:
        if fails and not args.force:
            print("=== NOT RENDERED: fix the FAIL lines above first (or pass --force) ===")
            sys.exit(2)
        scene.render.resolution_percentage = args.scale or 100
        first = frame(args.start) if args.start is not None else scene.frame_start
        last = frame(args.end) - 1 if args.end is not None else scene.frame_end
        scene.frame_start, scene.frame_end = first, last
        folder = os.path.join(out, "frames")
        if args.start is None and args.end is None:
            shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(folder, exist_ok=True)
        scene.render.filepath = os.path.join(folder, "")
        started = time.time()
        bpy.ops.render.render(animation=True)
        _cross_fade(scene, folder, first, last)
        took = time.time() - started
        count = last - first + 1
        print(f"=== FINAL frames done: {count} frames in {took / 60:.1f} min ({took / count:.1f} s a frame) ===")
        video = os.path.join(out, f"{scene.name}-{args.quality}.mp4")
        if _ffmpeg():
            every = sorted(glob.glob(os.path.join(folder, "*.png")))
            start_number = int(os.path.splitext(os.path.basename(every[0]))[0])
            command = [_ffmpeg(), "-y", "-loglevel", "error", "-framerate", str(fps), "-start_number", str(start_number),
                       "-i", os.path.join(folder, "%04d.png")]
            if args.audio:
                command += ["-i", args.audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
            command += ["-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", video]
            done = subprocess.run(command, capture_output=True, text=True)
            print(f"=== VIDEO {video} ===" if done.returncode == 0 else f"ffmpeg failed: {done.stderr[-400:]}")
        else:
            print(f"=== ffmpeg not found: the frames are in {folder}; install ffmpeg to join them into a video ===")
        _log(out, dict(kind="final", quality=args.quality, setup=setup, scale=scene.render.resolution_percentage,
                       frames=count, minutes=round(took / 60, 2), seconds_a_frame=round(took / count, 2)))
    if not args.stills and not args.final:
        print("=== checked only. Add --stills auto for test frames, or --final for the video ===")
