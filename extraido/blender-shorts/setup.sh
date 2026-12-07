#!/bin/sh
# One-time setup for macOS and Linux: sh setup.sh
# Finds a Blender (or downloads one into tools/), then runs setup.py with Blender's own Python,
# so the computer needs no Python, Homebrew or admin password of its own. See setup.py for the rest.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
TOOLS="$HERE/tools"
mkdir -p "$TOOLS"

ok() {   # a Blender at 4.2 or newer
  [ -n "$1" ] && [ -x "$1" ] || return 1
  v="$("$1" --version 2>/dev/null </dev/null | sed -n 's/^Blender \([0-9]*\)\.\([0-9]*\).*/\1 \2/p' | head -1)"
  set -- $v
  [ -n "$1" ] && { [ "$1" -gt 4 ] || { [ "$1" -eq 4 ] && [ "$2" -ge 2 ]; }; }
}

# Without Blender (sh setup.sh --no-blender): use the computer's own Python 3 if it has one.
if [ "$1" = "--no-blender" ]; then
  for p in python3 python; do
    if command -v "$p" >/dev/null 2>&1 && "$p" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>/dev/null; then
      exec "$p" "$HERE/setup.py" --no-blender
    fi
  done
  echo "=== no Python 3 on this computer: fetching Blender anyway, only for the Python inside it ==="
fi

BLENDER_FOUND=""
for b in "$TOOLS/Blender.app/Contents/MacOS/Blender" "$TOOLS"/blender-*/blender; do
  ok "$b" && { BLENDER_FOUND="$b"; break; }
done
if [ -z "$BLENDER_FOUND" ] && [ -z "$BLENDER_SHORTS_FRESH" ]; then
  for b in "$BLENDER" /Applications/Blender*.app/Contents/MacOS/Blender "$HOME"/Applications/Blender*.app/Contents/MacOS/Blender \
           "$(command -v blender 2>/dev/null || true)" /snap/bin/blender; do
    ok "$b" && { BLENDER_FOUND="$b"; break; }
  done
  if [ -z "$BLENDER_FOUND" ] && command -v mdfind >/dev/null 2>&1; then   # a Mac can say where an app is, wherever it was put
    while IFS= read -r app; do
      case "$app" in /Volumes/*) continue ;; esac                        # not an installer disk that is still open
      ok "$app/Contents/MacOS/Blender" && { BLENDER_FOUND="$app/Contents/MacOS/Blender"; break; }
    done <<EOF
$(mdfind "kMDItemCFBundleIdentifier == 'org.blenderfoundation.blender'" 2>/dev/null)
EOF
  fi
fi

if [ -z "$BLENDER_FOUND" ]; then
  echo "=== Blender is not on this computer: downloading it (free, from blender.org) into the skill's tools folder ==="
  case "$(uname -s)-$(uname -m)" in
    Darwin-arm64)  URL=https://download.blender.org/release/Blender5.3/blender-5.3.0-macos-arm64.dmg ;;
    Darwin-x86_64) URL=https://download.blender.org/release/Blender4.5/blender-4.5.17-macos-x64.dmg ;;
    Linux-x86_64)  URL=https://download.blender.org/release/Blender5.3/blender-5.3.0-linux-x64.tar.xz ;;
    *) echo "=== Blender has no download for $(uname -s) $(uname -m) ==="; exit 3 ;;
  esac
  FILE="$TOOLS/$(basename "$URL")"
  curl -fL --retry 3 --progress-bar -o "$FILE" "$URL"
  case "$FILE" in
    *.dmg)
      MOUNT="$TOOLS/.mount"
      hdiutil attach -nobrowse -readonly -quiet -mountpoint "$MOUNT" "$FILE"
      rm -rf "$TOOLS/Blender.app"
      cp -R "$MOUNT/Blender.app" "$TOOLS/" || { hdiutil detach -quiet "$MOUNT"; exit 1; }
      hdiutil detach -quiet "$MOUNT"
      BLENDER_FOUND="$TOOLS/Blender.app/Contents/MacOS/Blender" ;;
    *)
      tar -xf "$FILE" -C "$TOOLS"
      BLENDER_FOUND="$(ls -d "$TOOLS"/blender-*/blender | head -1)" ;;
  esac
  rm -f "$FILE"
fi

# Blender's own Python: next to the program on Linux, in Contents/Resources on macOS.
BASE="$(dirname "$BLENDER_FOUND")"
PY="$(ls "$BASE"/../Resources/*/python/bin/python3* "$BASE"/*/python/bin/python3* 2>/dev/null | grep -v -- '-config' | head -1)"
[ -n "$PY" ] || { echo "=== could not find the Python inside Blender ($BLENDER_FOUND) ==="; exit 3; }
exec "$PY" "$HERE/setup.py" --blender "$BLENDER_FOUND"
