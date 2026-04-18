# input_handlers.py
from OpenGL.GLUT import *
import math
import config

# Global reference to game state (set by main.py)
STATE = None

def can_move_to(cx, cz, state):
    """Check if a cell is walkable (not a wall, within bounds)"""
    maze = state["maze"]
    if not maze:
        return False
    
    rows = len(maze)
    cols = len(maze[0])
    
    # Check bounds
    if cx < 0 or cx >= cols or cz < 0 or cz >= rows:
        return False
    
    # Check if it's a wall
    if maze[cz][cx] == 1:
        return False
    
    # Check if there's a closed door
    for door in state["doors"]:
        if door["cell"] == (cx, cz) and not door["open"]:
            return False
    
    return True

def try_move_player(dx, dz):
    """Attempt to move player by delta cells - sets target for smooth movement"""
    global STATE
    if STATE is None:
        return
    
    player = STATE["player"]
    
    # Only allow new movement if player has reached current target
    current_cell = player.get("cell", (0, 0))
    target_cell = player.get("target_cell", current_cell)
    
    if current_cell != target_cell:
        return  # Still moving to previous target
    
    cx, cz = current_cell
    new_cx = cx + dx
    new_cz = cz + dz
    
    if can_move_to(new_cx, new_cz, STATE):
        player["target_cell"] = (new_cx, new_cz)

def try_move_forward(direction=1):
    """Move player forward (1) or backward (-1) based on yaw angle"""
    global STATE
    if STATE is None:
        return
    
    player = STATE["player"]
    yaw = player.get("yaw", 0)
    
    # Calculate movement direction based on yaw
    dx = round(math.sin(math.radians(yaw)) * direction)
    dz = round(math.cos(math.radians(yaw)) * direction)
    
    try_move_player(dx, dz)

def rotate_player(angle):
    """Rotate player by angle degrees"""
    global STATE
    if STATE is None:
        return
    
    player = STATE["player"]
    player["yaw"] = (player.get("yaw", 0) + angle) % 360

def try_use_key(color):
    """Try to use a key to unlock an adjacent door"""
    global STATE
    if STATE is None:
        return
    
    player = STATE["player"]
    px, pz = player["cell"]
    
    # Check if player has this key
    if STATE["inventory"].get(color, 0) <= 0:
        return
    
    # Check adjacent cells for a matching locked door
    adjacent = [(px+1, pz), (px-1, pz), (px, pz+1), (px, pz-1)]
    
    for door in STATE["doors"]:
        if door["cell"] in adjacent and door["color"] == color and not door["open"]:
            # Unlock the door
            door["open"] = True
            STATE["inventory"][color] -= 1
            return

def keyboardListener(key, x, y):
    """Handle regular keyboard input"""
    global STATE
    if STATE is None:
        return
    
    # Convert bytes to string for comparison
    if isinstance(key, bytes):
        key = key.decode('utf-8')
    
    key_lower = key.lower()
    
    # Camera mode switching
    if key == '1':
        STATE["camera_mode"] = "top"
    elif key == '2':
        STATE["camera_mode"] = "third"
    elif key == '3':
        STATE["camera_mode"] = "first"
    
    # Movement controls
    elif key_lower == 'w':
        try_move_forward(1)
    elif key_lower == 's':
        try_move_forward(-1)
    elif key_lower == 'a':
        if STATE["camera_mode"] == "first":
            rotate_player(-45)  # Rotate left in first person
        else:
            try_move_player(-1, 0)  # Strafe left in other views
    elif key_lower == 'd':
        if STATE["camera_mode"] == "first":
            rotate_player(45)   # Rotate right in first person
        else:
            try_move_player(1, 0)  # Strafe right in other views
    
    # Flashlight controls
    # Flashlight controls - EXCLUSIVE LOCKING
    elif key_lower == 'f':
        # Only allow toggling Wide if Focused is NOT active
        if STATE["flashlight_mode"] == "wide":
            STATE["flashlight_mode"] = "none"
        elif STATE["flashlight_mode"] == "none":
            STATE["flashlight_mode"] = "wide"
        # If focused is active, do nothing (user must turn off G first)
            
    elif key_lower == 'g':
        # Only allow toggling Focused if Wide is NOT active
        if STATE["flashlight_mode"] == "focused":
            STATE["flashlight_mode"] = "none"
        elif STATE["flashlight_mode"] == "none":
            STATE["flashlight_mode"] = "focused"
        # If wide is active, do nothing (user must turn off F first)
    
    # Key usage for doors
    elif key_lower == 'p':
        try_use_key("pink")
    elif key_lower == 'b':
        try_use_key("blue")
    elif key_lower == 'y':
        try_use_key("yellow")
    
    # Level switching (for testing)
    elif key_lower == 'n':
        # Go to next level
        from level import load_level
        next_level = (STATE["level"] % 3) + 1
        load_level(next_level, STATE)
    
    # Restart current level
    elif key_lower == 'r':
        from level import load_level
        load_level(STATE["level"], STATE)
    
    # Quit game
    elif key == '\x1b':  # Escape key
        import sys
        sys.exit(0)

def specialKeyListener(key, x, y):
    """Handle special keys (arrows, function keys)"""
    global STATE
    if STATE is None:
        return
    
    # Arrow keys as backup movement controls
    if key == GLUT_KEY_UP:
        try_move_forward(1)
    elif key == GLUT_KEY_DOWN:
        try_move_forward(-1)
    elif key == GLUT_KEY_LEFT:
        rotate_player(-45)
    elif key == GLUT_KEY_RIGHT:
        rotate_player(45)

def mouseListener(button, state, x, y):
    """Handle mouse input"""
    pass
