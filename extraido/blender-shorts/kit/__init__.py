"""blender-shorts kit: everything a Short's script needs, in one import."""
from .stage import new_short, shot, shots, frame
from .build import (rgb, mat, mat_glass, mat_water, puddle, mat_bricks, mat_cobbles, glow_socket, box, cylinder, ball, capsule,
                    ground, roof, text, picture, group, attach)
from .look import light_the_scene, add_haze, lamp, switch_lamp, camera, target_of, MOODS
from .move import key, move, key_value, appear, vanish, show_between, EASES
from .people import person, Person, PEOPLE
from .flat import flat_person, FlatPerson, shape, stroke, ellipse, rounded_box, arc, flat_mat, flat_light
from .nature import grass, clouds, tree, bush, rain
from .assets import mat_scan, sky_photo, model
from .checks import run_checks, check_frame
from .render import finish, QUALITIES

__all__ = [name for name in dir() if not name.startswith("_")]
