#!/usr/bin/env python3
"""Run a Short's script inside Blender, with no Blender window.

    python3 run.py my-short/short.py --stills auto --quality draft
    python3 run.py my-short/short.py --stills 1.5,4 --quality good
    python3 run.py my-short/short.py --final --quality good

First time only, setup gets every free tool into this skill's tools/ folder (nothing else to install):

    sh setup.sh                                            (macOS, Linux)
    powershell -ExecutionPolicy Bypass -File setup.ps1     (Windows)

A cartoon without Blender (a scene file in JavaScript, drawn by three.js in a hidden browser):

    python3 run.py cartoon my-short/scene.js --stills 0.5,2,4      test frames, into my-short/out/
    python3 run.py cartoon my-short/scene.js --video               the whole Short, my-short/out/scene.mp4

The same cartoon with Blender's light (add --blender; about 13 seconds a picture, an hour for 9 seconds of video):

    python3 run.py cartoon my-short/scene.js --blender --stills 2  test frames, my-short/out/scene-blender.png
    python3 run.py cartoon my-short/scene.js --blender --video     the whole Short, my-short/out/scene-blender.mp4; run it again to go on after a stop

The quick draw (a browser 3D engine draws the same Short in about a minute; Blender only builds the scene):

    python3 run.py my-short/short.py --fast --stills 1.5,4
    python3 run.py my-short/short.py --fast --final
"""
import glob
import json
import os
import platform
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))

SETUP = ("powershell -ExecutionPolicy Bypass -File " + os.path.join(HERE, "setup.ps1")) if platform.system() == "Windows" \
    else "sh " + os.path.join(HERE, "setup.sh")


_TOOLS = None


def tools():
    """What setup.py wrote; its ffmpeg and Node go first on PATH, so Blender and the quick draw find them too."""
    global _TOOLS
    if _TOOLS is not None:
        return _TOOLS
    _TOOLS = {}
    try:
        with open(os.path.join(HERE, "tools", "paths.json")) as file:
            paths = json.load(file)
    except (OSError, ValueError):
        return _TOOLS
    _TOOLS = paths
    extra = [paths[k] for k in ("ffmpeg_dir", "node_dir") if paths.get(k)]
    os.environ["PATH"] = os.pathsep.join(extra + [os.environ.get("PATH", "")])
    if paths.get("chrome") and not os.environ.get("CHROME"):
        os.environ["CHROME"] = paths["chrome"]
    return paths


def find_blender():
    chosen = os.environ.get("BLENDER")
    if chosen and os.path.exists(chosen):
        return chosen
    from_setup = tools().get("blender")
    if from_setup and os.path.exists(from_setup):
        return from_setup
    on_path = shutil.which("blender")
    if on_path:
        return on_path
    places = {
        "Darwin": ["/Applications/Blender.app/Contents/MacOS/Blender",
                   os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender")],
        "Windows": sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe"), reverse=True),
        "Linux": ["/snap/bin/blender", "/usr/bin/blender", "/usr/local/bin/blender",
                  "/var/lib/flatpak/exports/bin/org.blender.Blender"],
    }.get(platform.system(), [])
    return next((p for p in places if os.path.exists(p)), None)


def main():
    tools()
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    if sys.argv[1] == "cartoon":
        return cartoon(sys.argv[2:])
    if sys.argv[1] == "--where":
        print(find_blender() or "Blender not found")
        return 0
    script = os.path.abspath(sys.argv[1])
    blender = find_blender()
    if not blender:
        print("=== Blender not found. Run the one-time setup (it fetches every free tool into this skill's folder): " + SETUP + " ===")
        return 3
    verbose = "--verbose" in sys.argv
    extra = [a for a in sys.argv[2:] if a != "--verbose"]
    if "--fast" in extra:
        return quick_draw(blender, script, extra, verbose)
    return run_blender(blender, script, extra, verbose)


def cartoon(args):
    """make.mjs opens the scene in a hidden browser and writes stills or the video; --blender lets Blender light it."""
    if not args or args[0].startswith("--"):
        print("=== usage: run.py cartoon my-short/scene.js --stills 0.5,2  |  --video   (add --blender for Blender's light) ===")
        return 2
    scene = os.path.abspath(args[0])
    node = shutil.which("node")
    if not node or not os.path.exists(os.path.join(HERE, "web", "node_modules", "three", "package.json")):
        print("=== Cartoons need Node.js and three.js. Run the one-time setup: " + SETUP + " --no-blender ===")
        return 3
    out = os.path.abspath(_value(args, "--out") or os.path.join(os.path.dirname(scene), "out"))
    name = os.path.splitext(os.path.basename(scene))[0]
    with_blender, video = "--blender" in args, "--video" in args
    target = os.path.join(out, name + ("-blender" if with_blender else "") + (".mp4" if video else ".png"))
    make = [node, os.path.join(HERE, "cartoon", "make.mjs"), scene, target]
    moments = [] if video else ["--at", _value(args, "--stills") or "0"]
    if not with_blender:
        return subprocess.run(make + moments).returncode
    return cartoon_in_blender(make, moments, os.path.join(out, "light" if video else "light-test"), args)


def cartoon_in_blender(make, moments, light, args):
    """Hand every picture to Blender, light them there, and draw the lines, blur, glow and captions over Blender's light."""
    blender = find_blender()
    if not blender:
        print("=== Blender not found. Run the one-time setup: " + SETUP + " ===")
        return 3
    began = time.time()
    code = subprocess.run(make + moments + ["--handoff", light]).returncode
    if code:
        return code
    left = None
    while True:                                            # Blender can stop in the middle: it goes on where it was
        unlit = [j for j in glob.glob(os.path.join(light, "*.json")) if not os.path.exists(j[:-5] + ".exr")]
        if not unlit:
            break
        if len(unlit) == left:
            print(f"=== Blender could not light the next picture ({left} left): run the command again with --verbose to see why ===")
            return 4
        left = len(unlit)
        run_blender(blender, os.path.join(HERE, "cartoon", "light.py"), [light], "--verbose" in args)
    code = subprocess.run(make + moments + ["--lit", light]).returncode
    if code == 0 and not moments:                          # both versions next to each other: Blender left, without Blender right
        with_light = make[-1]
        plain, both = with_light.replace("-blender.mp4", ".mp4"), with_light.replace("-blender.mp4", "-side-by-side.mp4")
        code = subprocess.run(make[:-1] + [plain]).returncode or subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", with_light, "-i", plain, "-filter_complex", "hstack,scale=1620:-2",
             "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", both]).returncode
        print(f"=== SIDE BY SIDE {both} (Blender left, without Blender right) ===")
    print(f"=== With Blender's light: {(time.time() - began) / 60:.1f} minutes start to finish ===")
    return code


def run_blender(blender, script, extra, verbose=False):
    add_kit = f"import sys; sys.path.insert(0, {HERE!r})"
    command = [blender, "-b", "--factory-startup", "--python-exit-code", "1",
               "--python-expr", add_kit, "-P", script, "--"] + extra
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    noise = ("Fra:", "Saved:", "Time:", "Append frame", "Blender quit", "Read prefs", "Info:", "| INFO:", "INFO Draco", "INFO MeshOptimizer", "More than one shader node tex image", "| Saved:", "| Fra:", "| Time:")
    crashes = ("Address Fault", "Command buffer not completed", "Illegal address in", "out of memory", "Out of memory")
    for line in process.stdout:
        if any(word in line for word in crashes):
            # A graphics card error leaves Blender waiting for ever: stop it and say so.
            process.kill()
            print("\n=== GRAPHICS CARD ERROR, render stopped ===\n" + line.strip()[:300])
            print("Try again once. If it repeats: use --quality draft, or lower haze, or see 'When a render fails' in real-materials.md.")
            return 4
        if verbose or line.strip() and not any(word in line for word in noise):
            print(line, end="", flush=True)
    return process.wait()


def _value(extra, flag):
    """The word after a flag, or None. (--stills may stand alone, meaning auto.)"""
    if flag not in extra:
        return None
    after = extra[extra.index(flag) + 1:]
    return after[0] if after and not after[0].startswith("--") else None


def quick_draw(blender, script, extra, verbose=False):
    """Blender builds and checks the scene and hands it over; a headless browser draws it with three.js."""
    web = os.path.join(HERE, "web")
    node, npm = shutil.which("node"), shutil.which("npm")
    if not node or not npm:
        print("=== The quick draw needs Node.js. Run the one-time setup: " + SETUP + " ===")
        return 3
    if not os.path.exists(os.path.join(web, "node_modules", "three", "package.json")):
        print("=== first quick draw: fetching three.js (free, about 20 MB) into the skill's web folder ===", flush=True)
        done = subprocess.run([npm, "install", "--no-audit", "--no-fund", "--loglevel", "error"], cwd=web)
        if done.returncode != 0:
            print("=== could not fetch three.js: check the internet connection and run the command again ===")
            return 3
    out = os.path.abspath(_value(extra, "--out") or os.path.join(os.path.dirname(script), "out"))
    scene = os.path.join(out, "fast-scene")
    stills = "--stills" in extra
    if not stills and "--final" not in extra:
        print("=== --fast needs --stills <seconds> for test frames or --final for the video ===")
        return 2
    to_blender = ["--export", scene, "--out", out]
    if stills and _value(extra, "--stills"):          # so the checks look at the same moments
        to_blender = ["--stills", _value(extra, "--stills")] + to_blender
    code = run_blender(blender, script, to_blender, verbose)
    if code != 0:
        return code
    command = [node, os.path.join(web, "render.mjs"), scene, out]
    if stills:
        command += ["--stills", _value(extra, "--stills") or "auto"]
    return subprocess.run(command).returncode


if __name__ == "__main__":
    sys.exit(main())
