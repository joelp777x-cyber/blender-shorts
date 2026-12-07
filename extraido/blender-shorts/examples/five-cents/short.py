"""Look test four: "Five Cents" again, with a real-world background.

Scanned surfaces, a sky photo and real plants from Poly Haven; a house with real depth
(windows you can see into, slatted shutters, gutters, a porch with a railing); an uneven lawn.
"""
import random
from kit import *

new_short("five-cents", seconds=10)
rng = random.Random(4)

# ---------- materials ----------
siding = mat_scan("siding", "white_plaster_02", size=1.6, tint="#c2d6ea", bump=0.4, fallback="#d7e3ee")
trim = mat("trim", "#f4f2ec", rough=0.45, coat=0.2, bump=0.08, bump_size=0.004)
shingles = mat_scan("shingles", "grey_roof_tiles_02", fallback="#6d7480")
concrete = mat_scan("concrete", "concrete_floor_02", fallback="#c9c6bf")
brick = mat_scan("brick", "red_brick_03", fallback="#8a4a3a")
wood = mat_scan("wood", "wood_table_worn", size=0.9, res="1k", fallback="#b9803f")
glass = mat_glass("glass")
room = mat("room", "#0b0d11", rough=1.0)
curtain = mat("curtain", "#e7e1d4", rough=1.0, bump=0.3, bump_size=0.01, mottle=0.2)
door = mat("door", "#1f7f7f", rough=0.4, coat=0.5, bump=0.06, bump_size=0.004)
shutter = mat("shutter", "#2f4a66", rough=0.5, coat=0.25, bump=0.08, bump_size=0.004)
metal = mat("gutter", "#e9e9e6", rough=0.35, metal=0.6)
brass = mat("brass", "#d9a441", rough=0.25, metal=1.0)
soil = mat("soil", "#33261a", rough=1.0, bump=0.6, bump_size=0.04, mottle=0.5)
mat_dark = mat("doormat", "#3a2d22", rough=1.0, bump=0.8, bump_size=0.006)
sign_yellow = mat("sign yellow", "#ffd23f", rough=0.4, coat=0.5)
ink = mat("ink", "#1a1612", rough=0.6)
lemon = mat("lemon", "#ffe14a", rough=0.35, coat=0.4, soft=0.2)
juice = mat("juice", "#ffe98a", rough=0.05, coat=1.0, soft=0.4)
cup = mat("cup", "#f25c54", rough=0.3, coat=0.6)
picket = mat("picket", "#f3f1ea", rough=0.55, coat=0.15, bump=0.1, bump_size=0.004, mottle=0.15)

# ---------- ground and lawn ----------
ground("earth", 400, soil)
PATH = (1.9, -12, 3.5, 9)
grass("lawn near", area=(-4.6, -6.5, 5.2, 3.4), per_m2=4500, holes=[PATH], seed=1)
grass("lawn mid", area=(-4.6, 3.4, 8, 8.1), per_m2=1500, holes=[PATH], seed=2)
grass("lawn left", area=(-14, -7, -4.6, 8.1), per_m2=500, seed=3)
grass("lawn right", area=(5.2, -7, 16, 3.4), per_m2=700, holes=[PATH], seed=5)
grass("lawn right far", area=(8, 3.4, 16, 8.1), per_m2=400, seed=7)
grass("lawn beyond", area=(-30, 15, 40, 45), per_m2=60, height=0.25, seed=4)
for i in range(11):  # the path, slab by slab, each a little off true
    box(f"slab {i}", (1.56, 1.86, 0.06), at=(2.7 + rng.uniform(-0.012, 0.012), -11 + i * 1.9, -0.022 + rng.uniform(0, 0.008)),
        material=concrete, bevel=0.012, rot=(rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(-0.5, 0.5)))

# ---------- the house ----------
WALL = 9.0   # the front wall's y; "out" below means toward the camera


def out(distance, depth):
    """y for a part that starts `distance` in front of the wall and is `depth` thick."""
    return WALL - distance - depth / 2


box("house", (18, 6.8, 5.8), at=(-1, 12.4, 0), material=siding, bevel=0.02)
for i in range(31):   # real overlapping boards, so each one catches the sun and casts a line of shadow
    box(f"board {i}", (18.0, 0.022, 0.185), at=(-1, 8.985, 0.5 + i * 0.17), material=siding, bevel=0.004, rot=(-7, 0, 0))
box("foundation", (18.12, 6.92, 0.5), at=(-1, 12.4, 0), material=brick, bevel=0.01)
box("water table", (18.2, 0.08, 0.07), at=(-1, out(0, 0.08), 0.5), material=trim, bevel=0.01)
roof("house roof", (6.8, 18, 2.6), at=(-1, 12.4, 5.8), material=shingles, overhang=0.45, rot=(0, 0, 90))
box("ridge cap", (18.9, 0.3, 0.07), at=(-1, 12.4, 8.37), material=shingles, bevel=0.02)
box("fascia", (18.9, 0.04, 0.24), at=(-1, 8.55, 5.62), material=trim, bevel=0.01)
box("soffit", (18.9, 0.47, 0.03), at=(-1, 8.78, 5.6), material=trim, bevel=0.005)
cylinder("gutter", 0.065, 18.9, at=(-10.45, 8.47, 5.7), material=metal, rot=(0, 90, 0), sides=16)
for x in (-9.85, 7.85):
    box(f"corner board {x}", (0.16, 0.07, 5.35), at=(x, out(0, 0.07), 0.5), material=trim, bevel=0.008)
    cylinder(f"downpipe {x}", 0.04, 5.1, at=(x + (0.2 if x < 0 else -0.2), 8.93, 0.5), material=metal, sides=12)
    cylinder(f"downpipe elbow {x}", 0.04, 0.5, at=(x + (0.2 if x < 0 else -0.2), 8.93, 5.6), material=metal, sides=12, rot=(62, 0, 0))
box("chimney", (0.95, 0.75, 2.4), at=(4.6, 13.6, 6.6), material=brick, bevel=0.01)
box("chimney cap", (1.1, 0.9, 0.1), at=(4.6, 13.6, 9.0), material=concrete, bevel=0.01)


def window(name, x, z, wide=1.3, tall=1.6, shutters=True):
    """A window with depth: a dark room and curtains behind real glass, a frame, a sill, slatted shutters."""
    box(f"{name} room", (wide, 0.015, tall), at=(x, out(0.0, 0.015), z), material=room, bevel=0)
    for side in (-1, 1):
        box(f"{name} curtain {side}", (wide * 0.3, 0.012, tall), at=(x + side * wide * 0.35, out(0.025, 0.012), z), material=curtain, bevel=0.004)
    box(f"{name} glass", (wide, 0.008, tall), at=(x, out(0.07, 0.008), z), material=glass, bevel=0)
    box(f"{name} bar v", (0.035, 0.02, tall), at=(x, out(0.08, 0.02), z), material=trim, bevel=0.004)
    box(f"{name} bar h", (wide, 0.02, 0.035), at=(x, out(0.08, 0.02), z + tall / 2), material=trim, bevel=0.004)
    for side in (-1, 1):
        box(f"{name} jamb {side}", (0.1, 0.13, tall + 0.1), at=(x + side * (wide / 2 + 0.05), out(0, 0.13), z - 0.05), material=trim, bevel=0.008)
    box(f"{name} head", (wide + 0.32, 0.15, 0.13), at=(x, out(0, 0.15), z + tall), material=trim, bevel=0.01)
    box(f"{name} sill", (wide + 0.34, 0.2, 0.06), at=(x, out(0, 0.2), z - 0.09), material=trim, bevel=0.01, rot=(4, 0, 0))
    if shutters:
        for side in (-1, 1):
            sx = x + side * (wide / 2 + 0.34)
            for edge in (-1, 1):
                box(f"{name} shutter stile {side}{edge}", (0.05, 0.035, tall + 0.08), at=(sx + edge * 0.19, out(0.03, 0.035), z - 0.04), material=shutter, bevel=0.004)
            for rz in (z - 0.04, z + tall / 2 - 0.03, z + tall - 0.02):
                box(f"{name} shutter rail {side}{rz:.2f}", (0.33, 0.035, 0.06), at=(sx, out(0.03, 0.035), rz), material=shutter, bevel=0.004)
            slats = int(tall / 0.055)
            for k in range(slats):
                box(f"{name} slat {side}{k}", (0.33, 0.006, 0.05), at=(sx, out(0.04, 0.006), z + 0.02 + k * 0.055), material=shutter, bevel=0, rot=(32, 0, 0))


for i, x in enumerate((-7.2, -3.6, 6.0)):
    window(f"window low {i}", x, 1.25)
for i, x in enumerate((-7.2, -3.6, 0.0, 2.8, 6.0)):
    window(f"window high {i}", x, 3.75, tall=1.3)

# porch: floor, steps, square posts with caps, a railing, a panelled door
box("porch floor", (4.4, 1.9, 0.45), at=(2.7, 8.05, 0), material=concrete, bevel=0.015)
box("porch step 1", (2.0, 0.34, 0.15), at=(2.7, 6.59, 0), material=concrete, bevel=0.015)
box("porch step 2", (2.0, 0.34, 0.3), at=(2.7, 6.93, 0), material=concrete, bevel=0.015)
box("porch roof", (4.8, 2.3, 0.2), at=(2.7, 7.95, 3.0), material=trim, bevel=0.02)
box("porch roof top", (4.9, 2.4, 0.05), at=(2.7, 7.95, 3.2), material=shingles, bevel=0.01)
for x in (0.7, 4.7):
    box(f"porch post {x}", (0.14, 0.14, 2.55), at=(x, 7.25, 0.45), material=trim, bevel=0.012)
    box(f"porch post base {x}", (0.2, 0.2, 0.14), at=(x, 7.25, 0.45), material=trim, bevel=0.012)
    box(f"porch post cap {x}", (0.2, 0.2, 0.1), at=(x, 7.25, 2.9), material=trim, bevel=0.012)
for x0, x1 in ((0.7, 1.62), (3.78, 4.7)):
    middle, length = (x0 + x1) / 2, x1 - x0
    box(f"rail top {x0}", (length, 0.07, 0.05), at=(middle, 7.25, 1.3), material=trim, bevel=0.008)
    box(f"rail foot {x0}", (length, 0.05, 0.04), at=(middle, 7.25, 0.55), material=trim, bevel=0.008)
    for k in range(int(length / 0.11)):
        box(f"baluster {x0} {k}", (0.03, 0.03, 0.72), at=(x0 + 0.08 + k * 0.11, 7.25, 0.58), material=trim, bevel=0.004)
for x in (0.7, 4.7):   # side railings back to the wall
    box(f"side rail top {x}", (0.07, 1.7, 0.05), at=(x, 8.12, 1.3), material=trim, bevel=0.008)
    box(f"side rail foot {x}", (0.05, 1.7, 0.04), at=(x, 8.12, 0.55), material=trim, bevel=0.008)
    for k in range(14):
        box(f"side baluster {x} {k}", (0.03, 0.03, 0.72), at=(x, 7.38 + k * 0.12, 0.58), material=trim, bevel=0.004)
DOOR = 2.7
box("door room", (1.0, 0.015, 2.1), at=(DOOR, out(0, 0.015), 0.45), material=room, bevel=0)
for side in (-1, 1):
    box(f"door jamb {side}", (0.11, 0.14, 2.2), at=(DOOR + side * 0.57, out(0, 0.14), 0.45), material=trim, bevel=0.008)
box("door head", (1.4, 0.16, 0.14), at=(DOOR, out(0, 0.16), 2.6), material=trim, bevel=0.01)
box("door", (1.02, 0.045, 2.14), at=(DOOR, out(0.03, 0.045), 0.46), material=door, bevel=0.006)
for px in (-0.24, 0.24):
    for pz, ph in ((0.62, 0.62), (1.36, 0.62)):
        box(f"door panel {px}{pz}", (0.36, 0.014, ph), at=(DOOR + px, out(0.075, 0.014), pz), material=door, bevel=0.006)
    box(f"door light {px}", (0.36, 0.008, 0.36), at=(DOOR + px, out(0.076, 0.008), 2.1), material=glass, bevel=0)
ball("door knob", 0.036, at=(DOOR + 0.4, out(0.11, 0.0), 1.42), material=brass, centred=True)
box("door plate", (0.05, 0.008, 0.16), at=(DOOR + 0.4, out(0.076, 0.008), 1.34), material=brass, bevel=0.003)
text("house number", "42", size=0.16, at=(DOOR + 0.95, out(0.14, 0), 1.95), material=ink, thick=0.006)
box("doormat", (0.8, 0.5, 0.02), at=(DOOR, 8.45, 0.45), material=mat_dark, bevel=0.004)
box("flower bed", (11.2, 0.95, 0.07), at=(-4.65, 8.42, 0), material=soil, bevel=0.02)
box("flower bed right", (3.0, 0.95, 0.07), at=(6.5, 8.42, 0), material=soil, bevel=0.02)

# the neighbour's house, far off
box("neighbour", (9, 7, 4.6), at=(19, 22, 0), material=mat_scan("neighbour wall", "white_plaster_02", size=1.6, tint="#e6d7b6", fallback="#e9d9b8"), bevel=0.03)
roof("neighbour roof", (7, 9, 2.4), at=(19, 22, 4.6), material=shingles, overhang=0.4, rot=(0, 0, 90))

# ---------- plants: real ones ----------
model("oak", "island_tree_02", at=(-6.2, 5.6, 0), height=8.0, turn=40) or tree("oak", at=(-6.2, 5.6), height=7.5, crown=3.0, seed=2)
model("far tree a", "island_tree_02", at=(-17, 24, 0), height=11.5, turn=160) or tree("far tree a", at=(-17, 24), height=10, crown=4.2, seed=5)
model("far tree b", "island_tree_02", at=(13.5, 20, 0), height=9.5, turn=250) or tree("far tree b", at=(13.5, 19), height=8, crown=3.4, seed=7)
for i, x in enumerate((-9.3, -7.9, -5.6, -4.3, -2.2, -0.6, 5.3, 6.6, 7.6)):
    kind = ("periwinkle_plant", "shrub_01", "fern_02")[i % 3]
    model(f"bed plant {i}", kind, at=(x, 8.42 + rng.uniform(-0.15, 0.15), 0.06), height=rng.uniform(0.65, 1.0), turn=i * 77) or bush(f"bush {i}", at=(x, 8.4), size=0.7, seed=i)
for i in range(16):   # tufts of longer grass where a mower does not reach: along the fence, the bed and the path
    spot = ((-4.45, -6 + i * 0.9), (1.8, -5.5 + i * 0.85))[i % 2]
    model(f"tuft {i}", "grass_medium_01", at=(spot[0] + rng.uniform(-0.08, 0.08), spot[1], 0), height=rng.uniform(0.18, 0.32), turn=i * 53)
for i in range(9):
    model(f"dandelion {i}", "dandelion_01", at=(rng.uniform(-3.8, 1.5), rng.uniform(-3.5, 2.8), 0), height=rng.uniform(0.1, 0.16), turn=i * 41)
model("hydrant", "fire_hydrant", at=(4.4, 2.6, 0), height=0.75, turn=200)

# the fence along the left
for i in range(60):
    y = -6.5 + i * 0.25
    box(f"picket {i}", (0.03, 0.1, 0.95 + rng.uniform(-0.01, 0.01)), at=(-4.6, y, 0.05), material=picket, bevel=0.008, rot=(rng.uniform(-0.6, 0.6), rng.uniform(-0.8, 0.8), 0))
for z in (0.3, 0.75):
    box(f"fence rail {z}", (0.04, 15, 0.08), at=(-4.57, 0.9, z), material=picket, bevel=0.008)

# ---------- the stand ----------
STAND = (0.25, 1.35)
box("table top", (1.3, 0.7, 0.06), at=(STAND[0], STAND[1], 0.86), material=wood, bevel=0.012)
for sx in (-1, 1):
    for sy in (-1, 1):
        box(f"table leg {sx}{sy}", (0.07, 0.07, 0.86), at=(STAND[0] + sx * 0.56, STAND[1] + sy * 0.28, 0), material=wood, bevel=0.01)
box("sign", (1.3, 0.04, 0.5), at=(STAND[0], STAND[1] - 0.37, 0.3), material=sign_yellow, bevel=0.012)
text("sign words", "LEMONADE", size=0.21, at=(STAND[0], STAND[1] - 0.395, 0.56), material=ink, thick=0.004)
text("sign price", "5c", size=0.15, thick=0.004, at=(STAND[0], STAND[1] - 0.395, 0.36), material=mat("price red", "#d7263d", rough=0.5))
cylinder("pitcher", 0.11, 0.3, at=(STAND[0] - 0.3, STAND[1], 0.92), material=juice, top_radius=0.125)
cylinder("pitcher rim", 0.13, 0.02, at=(STAND[0] - 0.3, STAND[1], 1.21), material=trim)
for i in range(3):
    cylinder(f"cup {i}", 0.04, 0.11, at=(STAND[0] + 0.15 + i * 0.16, STAND[1] - 0.12 + 0.05 * (i % 2), 0.92), material=cup, top_radius=0.052)
for i, (dx, dy) in enumerate(((0.55, 0.15), (0.63, 0.1), (0.58, 0.24))):
    ball(f"lemon {i}", 0.05, at=(STAND[0] + dx, STAND[1] + dy, 0.92), material=lemon, squash=(1.2, 1, 0.95))

# ---------- light ----------
sky_photo("kloofendal_48d_partly_cloudy_puresky", sun_from=238, exposure=0.5) or (light_the_scene("sunny", sun_from=238, film="vivid"), clouds(count=10, seed=6, size=9, height=(60, 110)))

# ---------- people ----------
kid = flat_person("Juno", at=(-0.95, 1.0), height=1.45, shirt="#ffb703", pants="#3a6ea5", hair="top", hair_colour="#2b1d14", looks="right", detail="stripe", detail_colour="#fb5607")
man = flat_person("Mr Bell", at=(4.6, 0.85), height=1.85, shirt="#2b3a55", pants="#1d2536", hat="brim", hat_colour="#7a5c3e", looks="left", detail="tie", detail_colour="#c1121f", moustache=True, hair_colour="#3b2a1e")

# a cup that appears in his hand when he buys one
his_cup = cylinder("his cup", 0.045, 0.12, material=cup, top_radius=0.058)
man.hold(his_cup, "left", at=(0, 0, -0.03))
key(his_cup, 0, scale=0.0001, ease="hold")
key(his_cup, 5.4, scale=1.0, ease="hold")

# 0.0 - 3.2  WIDE. She shouts for customers; he walks up the path and stops.
kid.expression(0, eyes="happy", mouth="grin")
kid.arm("left", 0, 0.01, up=115, bend=35)
kid.arm("right", 0, 0.01, up=95, bend=25)
kid.hop(0.2, 0.75)
kid.talk(0.3, 1.5, rest="grin")
kid.wave("left", 1.0, 2.6)
man.expression(0, eyes="half", mouth="flat", brows="flat")
man.walk(0.2, 2.6, to=(1.4, 0.85))
man.tilt_head(2.6, 3.0, degrees=-7)
kid.expression(2.4, eyes="open")
kid.blink(2.9)

# 3.2 - 5.4  CLOSE on him. He is not sure about this.
man.arm("left", 3.2, 3.6, up=25, bend=125)          # hand to chin
man.expression(3.9, brows="angry")
man.blink(4.2)
man.tilt_head(4.3, 4.7, degrees=6)
man.expression(4.8, mouth="small")
man.arm("left", 5.0, 5.4, up=60, bend=60)           # fine, give me one

# 5.4 - 7.4  CLOSE on her. Best lemonade in town, she says.
man.walk(5.6, 6.3, to=(1.2, 0.85))                  # he steps up to the stand while she talks
kid.arm("right", 5.4, 5.41, up=100, bend=15)
kid.expression(5.4, eyes="happy", mouth="grin")
kid.talk(5.6, 6.9, rest="grin")
kid.hop(6.9, 7.4, height=0.12)

# 7.4 - 10  TWO-SHOT. He drinks. It is sour.
man.expression(7.4, eyes="half", mouth="flat", brows="flat")
man.arm("left", 7.5, 7.95, up=40, bend=150, ease="out")   # cup to the mouth
man.tilt_head(7.9, 8.2, degrees=8)
man.expression(8.0, eyes="closed")
man.arm("left", 8.5, 8.8, up=50, bend=40)
man.tilt_head(8.5, 8.7, degrees=0)
man.expression(8.75, eyes="wide", mouth="o", brows="up")   # the sour hits
man.hop(8.75, 9.25, height=0.3)
man.lean(9.25, 9.5, degrees=7)
man.expression(9.3, eyes="closed", mouth="frown", brows="worried")
kid.expression(7.4, eyes="open", mouth="smile")
kid.blink(8.3)
kid.expression(8.9, eyes="happy", mouth="grin")
kid.hop(9.0, 9.5, height=0.2)
kid.arm("left", 9.0, 9.3, up=150, bend=10, ease="overshoot")
kid.arm("right", 9.0, 9.3, up=150, bend=10, ease="overshoot")

# ---------- cameras ----------
wide = camera("wide", at=(0.35, -5.4, 1.15), look_at=(0.35, 1.0, 1.5), lens=35, fstop=6.3, focus=kid.head)
move(wide, 0, 3.2, at=(0.35, -4.7, 1.2), ease="inout")
shot(wide, 0, 3.2)

on_him = camera("on him", at=(0.9, -2.3, 1.55), look_at=(1.4, 0.85, 1.5), lens=60, fstop=3.2, focus=man.head)
move(on_him, 3.2, 5.4, at=(1.0, -2.0, 1.55), ease="out")
shot(on_him, 3.2, 5.4)

on_her = camera("on her", at=(-0.5, -2.2, 1.15), look_at=(-0.9, 1.0, 1.12), lens=60, fstop=3.2, focus=kid.head)
move(on_her, 5.4, 7.4, at=(-0.55, -1.95, 1.15), ease="out")
shot(on_her, 5.4, 7.4)

two = camera("two shot", at=(0.2, -5.1, 1.15), look_at=(0.2, 1.0, 1.2), lens=37, fstop=4.5, focus=man.head)
move(two, 7.4, 10, at=(0.2, -4.8, 1.15), ease="inout")
shot(two, 7.4, 10)

finish(__file__)
