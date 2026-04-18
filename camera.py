# camera.py
import math
import config

def update_camera(state):
    """
    Update camera position and look target based on current camera mode.
    Camera modes: "top" (top-down), "third" (third-person), "first" (first-person)
    """
    mode = state["camera_mode"]
    player = state["player"]
    maze = state["maze"]
    
    if not maze:
        return
    
    rows = len(maze)
    cols = len(maze[0])
    
    # Get player world position - use smooth world position if available
    px, pz = player["cell"]
    player_yaw = player.get("yaw", 0.0)
    
    # Use smooth world position for smooth camera movement
    ox = (cols - 1) / 2.0
    oz = (rows - 1) / 2.0
    cell_world_x = (px - ox) * config.CELL
    cell_world_z = (pz - oz) * config.CELL
    
    # Prefer smooth position, fallback to cell position
    world_x = player.get("world_x", cell_world_x)
    world_z = player.get("world_z", cell_world_z)
    if world_x is None:
        world_x = cell_world_x
    if world_z is None:
        world_z = cell_world_z
    
    player_y = player.get("y", 30)
    
    # Calculate maze dimensions for proper camera framing
    maze_width = cols * config.CELL
    maze_depth = rows * config.CELL
    
    if mode == "top":
        # Top-down view: camera above the CENTER of the maze looking straight down
        # Camera should show the entire maze centered
        height = max(maze_width, maze_depth) * 1.3  # Zoomed out more
        
        # Look at center of maze (which is origin), not player
        state["camera"]["pos"] = (0, height, 1)  # Tiny Z offset to avoid gimbal lock
        state["camera"]["look"] = (0, 0, 0)
        
    elif mode == "third":
        # Third-person view: camera behind and above player
        distance = 120
        height = 80
        
        # Camera position behind the player based on yaw
        cam_x = world_x - math.sin(math.radians(player_yaw)) * distance
        cam_z = world_z - math.cos(math.radians(player_yaw)) * distance
        cam_y = player_y + height
        
        state["camera"]["pos"] = (cam_x, cam_y, cam_z)
        state["camera"]["look"] = (world_x, player_y, world_z)
        
    elif mode == "first":
        # First-person view: camera at player's eye level
        eye_height = player_y + 20
        
        # Look direction based on yaw
        look_distance = 100
        look_x = world_x + math.sin(math.radians(player_yaw)) * look_distance
        look_z = world_z + math.cos(math.radians(player_yaw)) * look_distance
        
        state["camera"]["pos"] = (world_x, eye_height, world_z)
        state["camera"]["look"] = (look_x, eye_height, look_z)
