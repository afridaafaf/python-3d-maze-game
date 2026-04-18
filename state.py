# state.py
from entities import make_player
import math

def make_initial_state():
    return {
        "level": 1,

        # Camera system
        "camera_mode": "top",  # "top", "third", "first"
        "camera": {
            "pos": (0, 500, 500),
            "look": (0, 0, 0),
        },

        # World data filled by level.load_level()
        "maze": [],             # 2D list of ints (1=wall, 0=free)
        "safe_zones": set(),    # set of (cx, cz)

        # Player with position, rotation
        "player": make_player(1, 1),

        # Entities
        "enemies": [],
        "exit": None,
        "coins": [],
        "keys": [],
        "doors": [],
        "treasures": [],
        "moving_walls": [],

        # Inventory
        "inventory": {"pink": 0, "blue": 0, "yellow": 0},

        # Game stats
        "lives": 3,
        "score": 0,
        "time_remaining": 120.0,
        "game_over": False,
        "level_complete": False,
        "last_safe_zone": None,  # Last visited safe zone for respawn

        # Day/Night system
        "time_of_day": 0.0,     # 0 = day start, 0.5 = night, 1.0 = day again
        "is_night": False,
        "flashlight_mode": "none",  # "none", "wide", "focused"

        # Shared quadric for spheres/cylinders
        "quadric": None,
    }
