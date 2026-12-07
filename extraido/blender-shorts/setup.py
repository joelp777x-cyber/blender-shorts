"""One-time setup: puts every free tool the skill needs into its own `tools/` folder.

    sh setup.sh                                            (macOS, Linux)
    powershell -ExecutionPolicy Bypass -File setup.ps1     (Windows)

Those two only make sure a Python exists (Blender's own, downloading Blender if needed) and then run this file.
With --no-blender (for cartoons without Blender) they use the computer's own Python 3 when it has one and skip Blender.
Nothing is installed outside this skill's folder and no admin password is needed.
Each tool is looked for first: one the computer already has (and is new enough) is used as it is, and only the missing ones are downloaded.

Everything comes from the official source, at a fixed version:
  Blender            download.blender.org
  Node.js            nodejs.org                 (only for the quick draw)
  Chrome (headless)  Google's Chrome for Testing (only for the quick draw, only if no Chrome, Edge or Chromium is installed)
  ffmpeg             the imageio-ffmpeg package on PyPI (a plain ffmpeg program inside)
  three.js           npm                        (only for the quick draw)
At the end it writes tools/paths.json, which run.py reads, and prints READY.
"""
import glob
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "tools")
SYSTEM = platform.system()                                  # Darwin, Windows, Linux
ARM = platform.machine().lower() in ("arm64", "aarch64")
FRESH = bool(os.environ.get("BLENDER_SHORTS_FRESH"))        # ignore tools already on the computer (to test a clean start)

BLENDER = {   # (folder, file) on download.blender.org/release/
    ("Darwin", True): ("Blender5.3", "blender-5.3.0-macos-arm64.dmg"),
    ("Darwin", False): ("Blender4.5", "blender-4.5.17-macos-x64.dmg"),   # Intel Macs: 5.x has no Intel build
    ("Windows", False): ("Blender5.3", "blender-5.3.0-windows-x64.zip"),
    ("Windows", True): ("Blender5.3", "blender-5.3.0-windows-arm64.zip"),
    ("Linux", False): ("Blender5.3", "blender-5.3.0-linux-x64.tar.xz"),
}
NODE = "v26.13.1"
NODE_FILE = {
    ("Darwin", True): "darwin-arm64.tar.gz", ("Darwin", False): "darwin-x64.tar.gz",
    ("Windows", False): "win-x64.zip", ("Windows", True): "win-arm64.zip",
    ("Linux", False): "linux-x64.tar.xz", ("Linux", True): "linux-arm64.tar.xz",
}
CHROME = "158.0.8127.91"
CHROME_FILE = {
    ("Darwin", True): "mac-arm64", ("Darwin", False): "mac-x64", ("Windows", False): "win64",
    ("Windows", True): "win64", ("Linux", False): "linux64", ("Linux", True): "linux-arm64",
}
FFMPEG = "0.8.2"
FFMPEG_WHEEL = {
    ("Darwin", True): "macosx_12_0_arm64", ("Darwin", False): "macosx_10_13_x86_64",
    ("Windows", False): "win_amd64", ("Windows", True): "win_arm64",
    ("Linux", False): "manylinux_2_28_x86_64", ("Linux", True): "manylinux_2_28_aarch64",
}
BROWSERS = {
    "Darwin": ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
               "/Applications/Chromium.app/Contents/MacOS/Chromium", "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
               os.path.expanduser("~/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")],
    "Windows": [r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
                os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")],
    "Linux": ["/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser",
              "/snap/bin/chromium", "/usr/bin/microsoft-edge"],
}
EXE = ".exe" if SYSTEM == "Windows" else ""
MORE_PLACES = ["/opt/homebrew/bin", "/usr/local/bin"] if SYSTEM != "Windows" else []   # where tools live that PATH can miss


def installed(name):
    """Where the computer already has this program, or None."""
    return None if FRESH else shutil.which(name) or shutil.which(name, path=os.pathsep.join(MORE_PLACES) or None)


def say(text):
    print(text, flush=True)


def fetch(url, to):
    """Download with curl (on every Mac, Linux and Windows 10+), which also has the right certificates; Python as a fallback."""
    say(f"  downloading {url.rsplit('/', 1)[-1]} ...")
    curl = shutil.which("curl")
    if curl:
        subprocess.run([curl, "-fL", "--retry", "3", "--progress-bar", "-o", to, url], check=True)
    else:
        with urllib.request.urlopen(url) as answer, open(to, "wb") as file:
            shutil.copyfileobj(answer, file)


def unpack(archive, into):
    """The system's own tar and unzip keep symlinks and program flags, which Python's zipfile drops on macOS and Linux."""
    os.makedirs(into, exist_ok=True)
    if archive.endswith(".zip") and SYSTEM == "Windows":
        with zipfile.ZipFile(archive) as z:
            z.extractall(into)
    elif archive.endswith((".zip", ".whl")):
        subprocess.run(["unzip", "-q", "-o", archive, "-d", into], check=True)
    else:
        subprocess.run(["tar", "-xf", archive, "-C", into], check=True)


def version_of(program, flag="--version"):
    try:
        text = subprocess.run([program, flag], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    found = re.search(r"(\d+)\.(\d+)", text)
    return (int(found.group(1)), int(found.group(2))) if found else None


def blender(given):
    """Blender 4.2 or newer: the one setup.sh/setup.ps1 found or downloaded, else download it here."""
    if given and os.path.exists(given) and (version_of(given) or (0, 0)) >= (4, 2):
        return given
    key = (SYSTEM, ARM)
    if key not in BLENDER:
        sys.exit(f"=== Blender has no download for this computer ({SYSTEM} {platform.machine()}) ===")
    folder, name = BLENDER[key]
    with tempfile.TemporaryDirectory() as temp:
        archive = os.path.join(temp, name)
        fetch(f"https://download.blender.org/release/{folder}/{name}", archive)
        if name.endswith(".dmg"):
            mount = os.path.join(temp, "mount")
            subprocess.run(["hdiutil", "attach", "-nobrowse", "-readonly", "-quiet", "-mountpoint", mount, archive], check=True)
            try:
                shutil.rmtree(os.path.join(TOOLS, "Blender.app"), ignore_errors=True)
                subprocess.run(["cp", "-R", os.path.join(mount, "Blender.app"), TOOLS], check=True)
            finally:
                subprocess.run(["hdiutil", "detach", "-quiet", mount])
            return os.path.join(TOOLS, "Blender.app", "Contents", "MacOS", "Blender")
        unpack(archive, TOOLS)
    return next(iter(glob.glob(os.path.join(TOOLS, "blender-*", "blender" + EXE))))


def node():
    """Node.js 22 or newer with npm; returns the folder that holds both."""
    have = installed("node")
    if have and installed("npm") and (version_of(have) or (0, 0)) >= (22, 0):
        return os.path.dirname(os.path.realpath(have))   # the real folder: version managers hand out per-terminal links
    ending = NODE_FILE[(SYSTEM, ARM)]
    name = f"node-{NODE}-{ending}"
    home = os.path.join(TOOLS, "node")
    if not glob.glob(os.path.join(home, f"node-{NODE}-*")):
        with tempfile.TemporaryDirectory() as temp:
            archive = os.path.join(temp, name)
            fetch(f"https://nodejs.org/dist/{NODE}/{name}", archive)
            unpack(archive, home)
    top = glob.glob(os.path.join(home, f"node-{NODE}-*"))[0]
    return top if SYSTEM == "Windows" else os.path.join(top, "bin")


def three(node_bin):
    """three.js for the quick draw, fetched once into web/node_modules."""
    web = os.path.join(HERE, "web")
    if os.path.exists(os.path.join(web, "node_modules", "three", "package.json")):
        return
    say("  fetching three.js (about 20 MB) ...")
    npm = os.path.join(node_bin, "npm.cmd" if SYSTEM == "Windows" else "npm")
    env = dict(os.environ, PATH=node_bin + os.pathsep + os.environ.get("PATH", ""))
    subprocess.run([npm, "install", "--no-audit", "--no-fund", "--no-update-notifier", "--loglevel", "error"], cwd=web, env=env, check=True)


def chrome():
    """An installed Chrome, Edge or Chromium; else Google's small headless Chrome. Returns its program."""
    have = next((p for p in BROWSERS.get(SYSTEM, []) if os.path.exists(p)), None)
    if have and not FRESH:
        return have
    flavour = CHROME_FILE[(SYSTEM, ARM)]
    program = os.path.join(TOOLS, "chrome", f"chrome-headless-shell-{flavour}", "chrome-headless-shell" + EXE)
    if not os.path.exists(program):
        with tempfile.TemporaryDirectory() as temp:
            archive = os.path.join(temp, "chrome.zip")
            fetch(f"https://storage.googleapis.com/chrome-for-testing-public/{CHROME}/{flavour}/chrome-headless-shell-{flavour}.zip", archive)
            unpack(archive, os.path.join(TOOLS, "chrome"))
    return program


def ffmpeg():
    """A plain ffmpeg program; returns the folder that holds it."""
    have = installed("ffmpeg")
    if have and "libx264" in subprocess.run([have, "-hide_banner", "-encoders"], capture_output=True, text=True).stdout:   # some builds cannot write MP4s
        return os.path.dirname(have)
    home = os.path.join(TOOLS, "ffmpeg")
    program = os.path.join(home, "ffmpeg" + EXE)
    if not os.path.exists(program):
        wheel = f"imageio_ffmpeg-{FFMPEG}-py3-none-{FFMPEG_WHEEL[(SYSTEM, ARM)]}.whl"
        with tempfile.TemporaryDirectory() as temp:
            listing = os.path.join(temp, "listing.json")
            fetch(f"https://pypi.org/pypi/imageio-ffmpeg/{FFMPEG}/json", listing)
            url = next(u["url"] for u in json.load(open(listing))["urls"] if u["filename"] == wheel)
            archive = os.path.join(temp, wheel)
            fetch(url, archive)
            unpack(archive, temp)
            found = glob.glob(os.path.join(temp, "imageio_ffmpeg", "binaries", "ffmpeg-*"))
            os.makedirs(home, exist_ok=True)
            shutil.copy(found[0], program)
        os.chmod(program, os.stat(program).st_mode | stat.S_IEXEC)
    return home


def main():
    given = sys.argv[sys.argv.index("--blender") + 1] if "--blender" in sys.argv else None
    no_blender = "--no-blender" in sys.argv        # for cartoons without Blender: Node, three.js, a browser and ffmpeg
    os.makedirs(TOOLS, exist_ok=True)
    say("=== Setting up blender-shorts: looking for the tools on this computer ===")
    paths = {}
    if no_blender:
        say("Blender: skipped (drawing without Blender does not need it; run setup again without --no-blender to add it)")
        paths["blender"] = None
    else:
        say("Blender ...")
        paths["blender"] = blender(given)
    say("ffmpeg ...")
    paths["ffmpeg_dir"] = ffmpeg()
    say("Node.js ...")
    paths["node_dir"] = node()
    three(paths["node_dir"])
    say("Browser for the quick draw ...")
    paths["chrome"] = chrome()
    paths["python"] = sys.executable
    with open(os.path.join(TOOLS, "paths.json"), "w") as file:
        json.dump(paths, file, indent=2)
    for label, key in (("Blender", "blender"), ("ffmpeg", "ffmpeg_dir"), ("Node.js", "node_dir"), ("browser", "chrome")):
        where = paths[key]
        how = "not set up" if not where else "in the skill's tools folder" if where.startswith(TOOLS) else "already on this computer"
        say(f"  {label:8} {how:28} {where or ''}")
    say(f"=== READY (if python3 does not work here, use this Python instead: {sys.executable}) ===")


if __name__ == "__main__":
    main()
