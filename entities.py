# entities.py

def make_player(cell_x, cell_z):
    return {
        "cell": (cell_x, cell_z),      # Current logical cell
        "target_cell": (cell_x, cell_z),  # Target cell for movement
        "world_x": 0.0,                # Actual world X position (set by level loader)
        "world_z": 0.0,                # Actual world Z position
        "y": 30, 
        "yaw": 0.0,                    # Rotation angle (degrees)
        "move_speed": 120.0            # World units per second
    }

def make_enemy(cell_x, cell_z):
    return {
        "cell": (cell_x, cell_z), 
        "world_x": 0.0,
        "world_z": 0.0,
        "y": 30,
        "state": "patrol",
        "speed": 60.0  # World units per second
    }

def make_exit(cell_x, cell_z):
    return {"cell": (cell_x, cell_z), "y": 30}

def make_coin(cell_x, cell_z):
    return {"cell": (cell_x, cell_z), "y": 20, "active": True}

def make_key(cell_x, cell_z, color):
    return {"cell": (cell_x, cell_z), "y": 20, "color": color, "active": True}

def make_door(cell_x, cell_z, color):
    return {"cell": (cell_x, cell_z), "y": 30, "color": color, "open": False}

def make_treasure(cell_x, cell_z, kind):
    return {"cell": (cell_x, cell_z), "y": 20, "kind": kind, "opened": False}

def make_moving_wall(cell_x, cell_z, axis="x", amplitude=0.35, speed=0.6):
    return {
        "cell": (cell_x, cell_z),
        "y": 30,
        "axis": axis,
        "amplitude": amplitude,
        "speed": speed,
        "phase": 0.0
    }
