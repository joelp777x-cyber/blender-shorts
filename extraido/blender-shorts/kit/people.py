"""Toy-figure people that can walk, talk, look, lean, jump and use their arms.

A person faces -y when their turn is 0 (toward a camera standing at -y).
All times are in seconds.
"""
import math
import random
import zlib
from .build import mat, ball, capsule, box, cylinder, group, attach
from .move import key

PEOPLE = []


def _wrap(angle):
    return (angle + 180) % 360 - 180


class Person:
    def __init__(self, name, at=(0, 0), height=1.0, skin="#f2c9a0", shirt="#d9534f", pants="#3b4a6b",
                 shoes="#2b2b2b", hair="#4a2f1b", hat=None, hat_colour="#2f4f6f", turn=0, plastic=0.5):
        h = self.h = height
        self.name = name
        self.turn_now = turn
        m_skin = mat(f"{name} skin", skin, rough=0.45, coat=plastic * 0.6, soft=0.15)
        m_shirt = mat(f"{name} shirt", shirt, rough=0.55, coat=plastic * 0.4, bump=0.15, bump_size=0.004)
        m_pants = mat(f"{name} pants", pants, rough=0.6, coat=plastic * 0.3, bump=0.15, bump_size=0.004)
        m_shoes = mat(f"{name} shoes", shoes, rough=0.35, coat=plastic)
        m_white = mat(f"{name} eye white", "#ffffff", rough=0.25, coat=1.0)
        m_dark = mat(f"{name} eye dark", "#16110f", rough=0.15, coat=1.0)
        m_mouth = mat(f"{name} mouth", "#5a1f1f", rough=0.5)

        self.root = group(name, at=(at[0], at[1], 0), rot=(0, 0, turn))
        self.hips = attach(group(f"{name} hips", at=(0, 0, 0.30 * h)), self.root)
        self.torso = attach(capsule(f"{name} torso", 0.165 * h, 0.40 * h, at=(0, 0, -0.04 * h), material=m_shirt), self.hips)
        self.neck = attach(group(f"{name} neck", at=(0, 0, 0.31 * h)), self.hips)
        self.head = attach(ball(f"{name} head", 0.19 * h, at=(0, 0, 0.16 * h), material=m_skin, centred=True), self.neck)

        self.eyes = []
        for side in (-1, 1):
            eye = attach(group(f"{name} eye {side}", at=(side * 0.072 * h, -0.168 * h, 0.022 * h)), self.head)
            attach(ball(f"{name} white {side}", 0.046 * h, material=m_white, squash=(1, 0.38, 1.15), centred=True), eye)
            attach(ball(f"{name} pupil {side}", 0.024 * h, at=(0, -0.013 * h, 0), material=m_dark, squash=(1, 0.5, 1.1), centred=True), eye)
            self.eyes.append(eye)
        self.mouth_ob = attach(ball(f"{name} mouth", 0.03 * h, at=(0, -0.171 * h, -0.078 * h), material=m_mouth,
                                    squash=(1, 0.4, 1), centred=True), self.head)
        self.mouth_ob.scale = (1.5, 1, 0.35)

        if hair:
            m_hair = mat(f"{name} hair", hair, rough=0.6, bump=0.3, bump_size=0.006)
            attach(ball(f"{name} hair", 0.197 * h, at=(0, 0.04 * h, 0.035 * h), material=m_hair, centred=True), self.head)
        if hat:
            m_hat = mat(f"{name} hat", hat_colour, rough=0.6, bump=0.2, bump_size=0.004)
            tall = 0.2 * h if hat == "tall" else 0.09 * h
            attach(cylinder(f"{name} hat brim", 0.25 * h, 0.018 * h, at=(0, 0.01 * h, 0.13 * h), material=m_hat), self.head)
            attach(cylinder(f"{name} hat top", 0.165 * h, tall, at=(0, 0.01 * h, 0.14 * h), material=m_hat,
                            top_radius=0.15 * h, bevel=0.01 * h), self.head)

        self.arms, self.hands, self.legs = {}, {}, {}
        for label, side in (("right", -1), ("left", 1)):
            arm = attach(group(f"{name} arm {label}", at=(side * 0.19 * h, 0, 0.27 * h), rot=(0, side * 9, 0)), self.hips)
            attach(capsule(f"{name} upper arm {label}", 0.05 * h, 0.29 * h, material=m_shirt, hang=True), arm)
            hand = attach(ball(f"{name} hand {label}", 0.058 * h, at=(0, 0, -0.29 * h), material=m_skin, centred=True), arm)
            self.arms[label], self.hands[label] = arm, hand
            leg = attach(group(f"{name} leg {label}", at=(side * 0.085 * h, 0, 0.02 * h)), self.hips)
            attach(capsule(f"{name} leg shape {label}", 0.066 * h, 0.29 * h, material=m_pants, hang=True), leg)
            attach(box(f"{name} shoe {label}", (0.12 * h, 0.2 * h, 0.07 * h), at=(0, -0.035 * h, -0.32 * h),
                       material=m_shoes, bevel=0.025 * h), leg)
            self.legs[label] = leg
        self._arm_rest = {"right": (0, -9, 0), "left": (0, 9, 0)}
        PEOPLE.append(self)

    # ----- where things are -----

    @property
    def at(self):
        return (self.root.location.x, self.root.location.y)

    def head_point(self):
        return (self.root.location.x, self.root.location.y, 0.77 * self.h)

    # ----- whole body -----

    def turn(self, t0, t1, to=None, toward=None, ease="inout"):
        """Turn to an angle (degrees, 0 faces -y, 90 faces +x) or toward a point (x, y)."""
        if toward is not None:
            dx, dy = toward[0] - self.root.location.x, toward[1] - self.root.location.y
            to = math.degrees(math.atan2(dx, -dy))
        to = self.turn_now + _wrap(to - self.turn_now)
        key(self.root, t0, rot=(0, 0, self.turn_now), ease=ease)
        key(self.root, t1, rot=(0, 0, to), ease=ease)
        self.turn_now = to

    def walk(self, t0, t1, to, steps_per_second=2.3, swing=30, turn_time=0.25):
        """Walk in a straight line to (x, y), turning to face the way first."""
        x0, y0 = self.at
        self.turn(max(t0 - turn_time, 0), t0, toward=to) if (abs(to[0] - x0) + abs(to[1] - y0)) > 1e-4 else None
        key(self.root, t0, at=(x0, y0, 0), ease="linear")
        key(self.root, t1, at=(to[0], to[1], 0), ease="linear")
        steps = max(2, round((t1 - t0) * steps_per_second))
        step = (t1 - t0) / steps
        for i in range(steps + 1):
            t = t0 + i * step
            ends = i in (0, steps)
            s = 0 if ends else (swing if i % 2 else -swing)
            key(self.legs["right"], t, rot=(s, 0, 0))
            key(self.legs["left"], t, rot=(-s, 0, 0))
            key(self.arms["right"], t, rot=(-s * 0.8, -9, 0))
            key(self.arms["left"], t, rot=(s * 0.8, 9, 0))
            key(self.hips, t, at=(0, 0, 0.30 * self.h))
            if i < steps:  # the body rises as the legs pass under it
                key(self.hips, t + step / 2, at=(0, 0, 0.30 * self.h + 0.022 * self.h))

    def jump(self, t0, t1, height=0.3):
        """Crouch, jump, land with a little squash."""
        rest = (0, 0, 0.30 * self.h)
        span = t1 - t0
        key(self.hips, t0, at=rest, scale=1, ease="inout")
        key(self.hips, t0 + span * 0.22, at=(0, 0, 0.25 * self.h), scale=(1.08, 1.08, 0.88), ease="out")
        key(self.hips, t0 + span * 0.55, at=(0, 0, 0.30 * self.h + height), scale=(0.95, 0.95, 1.08), ease="in")
        key(self.hips, t0 + span * 0.85, at=(0, 0, 0.26 * self.h), scale=(1.08, 1.08, 0.9), ease="out")
        key(self.hips, t1, at=rest, scale=1)

    def lean(self, t0, t1, forward=10, side=0, ease="inout"):
        """Lean the body (degrees). Lean in before speaking, lean back in surprise."""
        key(self.hips, t0, rot=tuple(math.degrees(a) for a in self.hips.rotation_euler), ease=ease)
        key(self.hips, t1, rot=(forward, side, 0), ease=ease)

    # ----- head and face -----

    def look(self, t0, t1, at=None, yaw=None, pitch=0, ease="inout"):
        """Turn the head toward a point (x, y, z), or by yaw / pitch degrees (pitch up is positive)."""
        if at is not None:
            hx, hy, hz = self.head_point()
            dx, dy, dz = at[0] - hx, at[1] - hy, at[2] - hz
            yaw = _wrap(math.degrees(math.atan2(dx, -dy)) - self.turn_now)
            pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        yaw = max(-75, min(75, yaw or 0))
        pitch = max(-40, min(45, pitch))
        key(self.neck, t0, rot=tuple(math.degrees(a) for a in self.neck.rotation_euler), ease=ease)
        key(self.neck, t1, rot=(-pitch, 0, yaw), ease=ease)

    def nod(self, t0, times=2, depth=14):
        base = [math.degrees(a) for a in self.neck.rotation_euler]
        for i in range(times):
            key(self.neck, t0 + i * 0.36, rot=base)
            key(self.neck, t0 + i * 0.36 + 0.16, rot=(base[0] + depth, base[1], base[2]))
        key(self.neck, t0 + times * 0.36, rot=base)

    def blink(self, t):
        for eye in self.eyes:
            key(eye, t, scale=1, ease="linear")
            key(eye, t + 0.07, scale=(1, 1, 0.08), ease="linear")
            key(eye, t + 0.16, scale=1)

    def wide_eyes(self, t0, t1, amount=1.3):
        for eye in self.eyes:
            key(eye, t0, scale=1, ease="overshoot")
            key(eye, t1, scale=amount)

    def mouth(self, t, shape="smile", ease="smooth"):
        """smile, flat, open, o, small."""
        shapes = {"smile": (1.9, 1, 0.3), "flat": (1.5, 1, 0.35), "open": (1.3, 1, 1.5), "o": (0.8, 1, 1.0), "small": (0.8, 1, 0.3)}
        key(self.mouth_ob, t, scale=shapes[shape], ease=ease)

    def talk(self, t0, t1, energy=1.0, seed=None):
        """Move the mouth for a line of speech, with small head movements so it is not a statue."""
        rng = random.Random(seed if seed is not None else zlib.crc32(f"{self.name} {round(t0 * 100)}".encode()))
        self.mouth(t0, "flat")
        t = t0 + 0.05
        while t < t1 - 0.12:
            self.mouth(t, "open" if rng.random() < 0.55 else "o")
            self.mouth_ob.scale.z *= 0.6 + 0.6 * rng.random() * energy
            key(self.mouth_ob, t, scale=tuple(self.mouth_ob.scale))
            t += 0.09 + 0.05 * rng.random()
            self.mouth(t, "small")
            t += 0.07 + 0.08 * rng.random()
        self.mouth(t1, "flat")
        base = [math.degrees(a) for a in self.neck.rotation_euler]
        t = t0
        while t < t1:
            key(self.neck, t, rot=(base[0] + rng.uniform(-5, 5) * energy, rng.uniform(-3, 3) * energy, base[2] + rng.uniform(-6, 6) * energy))
            t += 0.45 + 0.3 * rng.random()
        key(self.neck, t1, rot=base)

    # ----- arms -----

    def arm(self, side, t0, t1, forward=0, out=0, ease="inout"):
        """Raise an arm ("left" / "right"): forward degrees (90 = straight ahead, 170 = up), out = away from the body."""
        sign = -1 if side == "right" else 1
        arm = self.arms[side]
        key(arm, t0, rot=tuple(math.degrees(a) for a in arm.rotation_euler), ease=ease)
        key(arm, t1, rot=(-forward, sign * (9 + out), 0), ease=ease)

    def wave(self, side, t0, t1):
        sign = -1 if side == "right" else 1
        self.arm(side, t0, t0 + 0.3, forward=20, out=120, ease="out")
        t, flip = t0 + 0.3, 1
        while t < t1 - 0.3:
            key(self.arms[side], t, rot=(-20, sign * (129 + 18 * flip), 0))
            t, flip = t + 0.18, -flip
        self.arm(side, t1 - 0.3, t1)

    def hold(self, thing, side="right", grip=0.0, rot=(0, 0, 0)):
        """Put a prop in a hand.

        grip: how far along the prop (from its base, in metres) the hand holds it.
        rot: how the prop is turned in the hand (degrees). With the arm hanging, (0, 0, 0)
             points the prop straight up; raise the arm forward by N and use rot=(N, 0, 0)
             to keep it upright.
        """
        from mathutils import Euler, Vector
        turn = Euler([math.radians(a) for a in rot])
        thing.parent = self.hands[side]
        thing.rotation_euler = turn
        thing.location = -(turn.to_matrix() @ Vector((0, 0, grip)))
        return thing


def person(name, **options):
    """Make a person. See Person for the options (height, colours, hair, hat, turn)."""
    return Person(name, **options)
