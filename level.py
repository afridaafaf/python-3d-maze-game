# level.py
from entities import (
    make_enemy, make_exit, make_coin, make_key, make_door,
    make_treasure, make_moving_wall
)

# =============================================================================
# LEVEL 1: EASY (9x9 maze, 1 enemy, 1 locked door)
# =============================================================================
LEVEL_1_MAZE = [
    [1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,1,1,0,1],
    [1,0,1,0,0,0,0,0,1],
    [1,0,1,0,1,1,1,0,1],
    [1,0,0,0,1,0,0,0,1],
    [1,1,1,0,1,0,1,1,1],
    [1,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1],
]

def load_level_1(state):
    """Easy level: Simple maze, 1 enemy, 1 door"""
    state["maze"] = LEVEL_1_MAZE
    state["level"] = 1
    state["time_remaining"] = 120.0
    
    # Safe zones
    state["safe_zones"] = {(1, 1), (7, 7), (3, 5)}
    
    # Player spawn
    state["player"]["cell"] = (1, 1)
    state["player"]["yaw"] = 0.0
    
    # Exit at far corner
    state["exit"] = make_exit(7, 7)
    
    # 1 Enemy
    state["enemies"] = [
        make_enemy(5, 3),
    ]
    
    # Coins along paths
    state["coins"] = [
        make_coin(2, 1), make_coin(3, 1), make_coin(5, 1), make_coin(6, 1),
        make_coin(1, 3), make_coin(7, 3), make_coin(5, 5), make_coin(6, 5),
        make_coin(3, 7), make_coin(5, 7),
    ]
    
    # 1 Key (pink)
    state["keys"] = [
        make_key(1, 7, "pink"),
    ]
    
    # 1 Door (pink) - blocks path to exit area
    state["doors"] = [
        make_door(5, 6, "pink"),
    ]
    
    # 1 Treasure behind door
    state["treasures"] = [
        make_treasure(5, 7, "coins"),
    ]
    
    # 1 Moving wall
    state["moving_walls"] = [
        make_moving_wall(3, 3, axis="x", amplitude=0.3, speed=0.5),
    ]

# =============================================================================
# LEVEL 2: MEDIUM (13x13 maze, 3 enemies, 2 locked doors)
# =============================================================================
LEVEL_2_MAZE = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,1,0,0,0,1,0,0,0,1],
    [1,0,1,0,1,0,1,0,1,0,1,0,1],
    [1,0,1,0,0,0,1,0,0,0,1,0,1],
    [1,0,1,1,1,0,1,1,1,0,1,0,1],
    [1,0,0,0,1,0,0,0,1,0,0,0,1],
    [1,1,1,0,1,1,1,0,1,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,0,1,1,1,0,1,1,1],
    [1,0,0,0,1,0,0,0,1,0,0,0,1],
    [1,1,1,0,1,0,1,0,1,0,1,0,1],
    [1,0,0,0,0,0,1,0,0,0,1,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1],
]

def load_level_2(state):
    """Medium level: Larger maze, 3 enemies, 2 doors"""
    state["maze"] = LEVEL_2_MAZE
    state["level"] = 2
    state["time_remaining"] = 150.0
    
    # Safe zones
    state["safe_zones"] = {(1, 1), (11, 11), (5, 7), (7, 3)}
    
    # Player spawn
    state["player"]["cell"] = (1, 1)
    state["player"]["yaw"] = 0.0
    
    # Exit
    state["exit"] = make_exit(11, 11)
    
    # 3 Enemies
    state["enemies"] = [
        make_enemy(5, 5),
        make_enemy(9, 3),
        make_enemy(7, 9),
    ]
    
    # More coins
    state["coins"] = [
        make_coin(2, 1), make_coin(3, 1), make_coin(5, 1), make_coin(7, 1),
        make_coin(9, 1), make_coin(11, 1), make_coin(1, 3), make_coin(3, 5),
        make_coin(5, 7), make_coin(7, 7), make_coin(9, 7), make_coin(11, 7),
        make_coin(1, 9), make_coin(3, 9), make_coin(5, 9), make_coin(11, 9),
    ]
    
    # 2 Keys (pink, blue)
    state["keys"] = [
        make_key(1, 7, "pink"),
        make_key(11, 5, "blue"),
    ]
    
    # 2 Doors
    state["doors"] = [
        make_door(7, 6, "pink"),
        make_door(9, 10, "blue"),
    ]
    
    # 2 Treasures
    state["treasures"] = [
        make_treasure(7, 5, "coins"),
        make_treasure(11, 10, "life"),
    ]
    
    # 2 Moving walls
    state["moving_walls"] = [
        make_moving_wall(3, 7, axis="x", amplitude=0.3, speed=0.6),
        make_moving_wall(9, 5, axis="z", amplitude=0.3, speed=0.4),
    ]

# =============================================================================
# LEVEL 3: HARD (15x15 maze, 5 enemies, 3 locked doors)
# =============================================================================
LEVEL_3_MAZE = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,1,0,0,0,1,0,0,0,1,0,1],
    [1,0,1,0,1,0,1,0,1,0,1,0,1,0,1],
    [1,0,1,0,0,0,1,0,0,0,1,0,0,0,1],
    [1,0,1,1,1,0,1,1,1,0,1,1,1,0,1],
    [1,0,0,0,1,0,0,0,1,0,0,0,1,0,1],
    [1,1,1,0,1,1,1,0,1,1,1,0,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,0,1,1,1,0,1,1,1,0,1],
    [1,0,0,0,1,0,0,0,1,0,0,0,1,0,1],
    [1,1,1,0,1,0,1,0,1,0,1,0,1,0,1],
    [1,0,0,0,0,0,1,0,0,0,1,0,0,0,1],
    [1,0,1,1,1,0,1,1,1,0,1,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

def load_level_3(state):
    """Hard level: Large maze, 5 enemies, 3 doors, less time"""
    state["maze"] = LEVEL_3_MAZE
    state["level"] = 3
    state["time_remaining"] = 180.0
    
    # Safe zones
    state["safe_zones"] = {(1, 1), (13, 13), (7, 7), (3, 11), (11, 3)}
    
    # Player spawn
    state["player"]["cell"] = (1, 1)
    state["player"]["yaw"] = 0.0
    
    # Exit at far corner
    state["exit"] = make_exit(13, 13)
    
    # 5 Enemies
    state["enemies"] = [
        make_enemy(5, 3),
        make_enemy(9, 5),
        make_enemy(3, 9),
        make_enemy(11, 9),
        make_enemy(7, 11),
    ]
    
    # Many coins
    state["coins"] = [
        make_coin(2, 1), make_coin(3, 1), make_coin(5, 1), make_coin(7, 1),
        make_coin(9, 1), make_coin(11, 1), make_coin(13, 1),
        make_coin(1, 3), make_coin(5, 3), make_coin(9, 3), make_coin(13, 3),
        make_coin(1, 5), make_coin(5, 5), make_coin(7, 5), make_coin(13, 5),
        make_coin(3, 7), make_coin(5, 7), make_coin(9, 7), make_coin(11, 7),
        make_coin(1, 9), make_coin(5, 9), make_coin(9, 9), make_coin(13, 9),
        make_coin(1, 11), make_coin(5, 11), make_coin(9, 11), make_coin(13, 11),
        make_coin(3, 13), make_coin(7, 13), make_coin(11, 13),
    ]
    
    # 3 Keys (pink, blue, yellow)
    state["keys"] = [
        make_key(1, 5, "pink"),
        make_key(1, 11, "blue"),
        make_key(13, 7, "yellow"),
    ]
    
    # 3 Doors
    state["doors"] = [
        make_door(5, 6, "pink"),
        make_door(9, 8, "blue"),
        make_door(11, 12, "yellow"),
    ]
    
    # 3 Treasures
    state["treasures"] = [
        make_treasure(5, 5, "coins"),
        make_treasure(9, 7, "coins"),
        make_treasure(11, 11, "life"),
    ]
    
    # 3 Moving walls
    state["moving_walls"] = [
        make_moving_wall(3, 7, axis="x", amplitude=0.35, speed=0.7),
        make_moving_wall(7, 9, axis="z", amplitude=0.35, speed=0.5),
        make_moving_wall(11, 7, axis="x", amplitude=0.35, speed=0.6),
    ]

# =============================================================================
# MAIN LOADER
# =============================================================================
def load_level(level_num, state):
    """Load the specified level (1, 2, or 3)"""
    # Reset game state
    state["game_over"] = False
    state["level_complete"] = False
    state["inventory"] = {"pink": 0, "blue": 0, "yellow": 0}
    
    if level_num == 1:
        load_level_1(state)
    elif level_num == 2:
        load_level_2(state)
    elif level_num == 3:
        load_level_3(state)
    else:
        # Default to level 1
        load_level_1(state)
