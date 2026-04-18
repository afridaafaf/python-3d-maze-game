# logic.py
import math
from camera import update_camera
import config

def cell_to_world(cx, cz, cols, rows):
    """Convert cell coords to world coords"""
    ox = (cols - 1) / 2.0
    oz = (rows - 1) / 2.0
    wx = (cx - ox) * config.CELL
    wz = (cz - oz) * config.CELL
    return wx, wz

def update_player_movement(state, dt):
    """Smoothly interpolate player position toward target cell"""
    player = state["player"]
    maze = state["maze"]
    if not maze:
        return
    
    rows = len(maze)
    cols = len(maze[0])
    
    # Get target world position
    tx, tz = player["target_cell"]
    target_wx, target_wz = cell_to_world(tx, tz, cols, rows)
    
    # Current world position (initialize if needed)
    if "world_x" not in player:
        player["world_x"] = target_wx
    if "world_z" not in player:
        player["world_z"] = target_wz
    
    wx = player["world_x"]
    wz = player["world_z"]
    
    # Calculate distance to target
    dx = target_wx - wx
    dz = target_wz - wz
    dist = math.sqrt(dx*dx + dz*dz)
    
    if dist > 2.0:  # Not yet at target (increased threshold for reliability)
        # Move toward target
        speed = player.get("move_speed", 120.0)
        move_dist = speed * dt
        
        if move_dist >= dist:
            # Arrived at target
            player["world_x"] = target_wx
            player["world_z"] = target_wz
            player["cell"] = player["target_cell"]
        else:
            # Interpolate
            ratio = move_dist / dist
            player["world_x"] = wx + dx * ratio
            player["world_z"] = wz + dz * ratio
    else:
        # At target - snap to exact position and sync cell
        player["world_x"] = target_wx
        player["world_z"] = target_wz
        player["cell"] = player["target_cell"]

def init_player_position(state):
    """Initialize player world position from cell (call after loading level)"""
    player = state["player"]
    maze = state["maze"]
    if not maze:
        return
    
    rows = len(maze)
    cols = len(maze[0])
    
    cx, cz = player["cell"]
    wx, wz = cell_to_world(cx, cz, cols, rows)
    player["world_x"] = wx
    player["world_z"] = wz
    player["target_cell"] = player["cell"]

def update(state, dt):
    """Main game update loop called every frame"""
    
    # Initialize player position if not set (use flag, NOT value check!)
    if not state["player"].get("_position_initialized", False):
        init_player_position(state)
        state["player"]["_position_initialized"] = True
    
    # Smooth player movement
    update_player_movement(state, dt)
    
    # Update camera based on current mode
    update_camera(state)
    
    # Update moving walls animation
    update_moving_walls(state, dt)
    
    # Check collectibles (coins and keys)
    check_collectibles(state)
    
    # Track safe zone visits for respawn
    player_cell = state["player"]["cell"]
    if player_cell in state["safe_zones"]:
        state["last_safe_zone"] = player_cell
    
    # Update time of day (day/night cycle)
    update_time_of_day(state, dt)
    
    # Update game timer
    if not state["game_over"] and not state["level_complete"]:
        state["time_remaining"] -= dt
        if state["time_remaining"] <= 0:
            state["time_remaining"] = 0
            state["lives"] -= 1
            if state["lives"] <= 0:
                state["game_over"] = True
    
    # Check if player reached exit
    check_exit(state)
    
    # Update enemy AI
    update_enemies(state, dt)


def update_moving_walls(state, dt):
    """Animate moving walls using sine wave"""
    for mw in state["moving_walls"]:
        mw["phase"] = (mw["phase"] + dt * mw["speed"]) % (2 * math.pi)

def check_collectibles(state):
    """Check if player collects coins or keys"""
    player_cell = state["player"]["cell"]
    
    # Collect coins
    for coin in state["coins"]:
        if coin["active"] and coin["cell"] == player_cell:
            coin["active"] = False
            state["score"] += 1
    
    # Collect keys
    for key in state["keys"]:
        if key["active"] and key["cell"] == player_cell:
            key["active"] = False
            state["inventory"][key["color"]] += 1
    
    # Open treasure boxes
    for treasure in state["treasures"]:
        if not treasure["opened"] and treasure["cell"] == player_cell:
            treasure["opened"] = True
            if treasure["kind"] == "coins":
                state["score"] += 20
            elif treasure["kind"] == "life":
                state["lives"] += 1

def check_exit(state):
    """Check if player reached the exit - auto-advance to next level"""
    if state["exit"] is None:
        return
    
    if state["player"]["cell"] == state["exit"]["cell"]:
        current_level = state["level"]
        
        if current_level < 3:
            # Advance to next level
            from level import load_level
            load_level(current_level + 1, state)
        else:
            # Game complete - won all 3 levels!
            state["level_complete"] = True

def update_time_of_day(state, dt):
    """Update day/night cycle with SMOOTH transition"""
    cycle_duration = 60.0  # Full cycle in seconds
    state["time_of_day"] = (state["time_of_day"] + dt / cycle_duration) % 1.0
    
    t = state["time_of_day"]
    
    # Smooth transition
    # 0.0-0.25: day transitioning to night (0.0 -> 1.0)
    # 0.25-0.5: full night (1.0)
    # 0.5-0.75: night transitioning to day (1.0 -> 0.0)
    # 0.75-1.0: full day (0.0)
    
    import math
    if t < 0.25:
        # Day to night transition - darker faster
        # Sin from 0 to pi/2 is 0 to 1.
        state["darkness_factor"] = math.sin(t * 2 * math.pi) 
    elif t < 0.5:
        # Full night - Pitch Black
        state["darkness_factor"] = 1.0
    elif t < 0.75:
        # Night to day transition  
        # Linear fade from 1.0 to 0.0
        state["darkness_factor"] = 1.0 - (t - 0.5) * 4
    else:
        # Full day
        state["darkness_factor"] = 0.0
    
    # Clamp
    state["darkness_factor"] = max(0.0, min(1.0, state["darkness_factor"]))
    
    # Is night if darkness > 0.3
    state["is_night"] = state["darkness_factor"] > 0.3

def update_enemies(state, dt):
    """Update enemy AI - patrol and chase behavior"""
    player_cell = state["player"]["cell"]
    player_in_safe = player_cell in state["safe_zones"]
    
    for enemy in state["enemies"]:
        enemy_cell = enemy["cell"]
        
        # Calculate distance to player
        dx = player_cell[0] - enemy_cell[0]
        dz = player_cell[1] - enemy_cell[1]
        distance = math.sqrt(dx*dx + dz*dz)
        
        detection_range = 4  # cells
        
        if distance < detection_range:
            # Chase mode
            enemy["state"] = "chase"
            
            # Simple chase: move one step toward player occasionally
            if not hasattr(enemy, '_chase_timer'):
                enemy['_chase_timer'] = 0
            enemy['_chase_timer'] += dt
            
            if enemy['_chase_timer'] > 0.5:  # Move every 0.5 seconds
                enemy['_chase_timer'] = 0
                
                # Decide best direction
                best_move = None
                best_dist = distance
                
                for move in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    new_x = enemy_cell[0] + move[0]
                    new_z = enemy_cell[1] + move[1]
                    
                    if can_enemy_move_to(new_x, new_z, state):
                        new_dist = math.sqrt((player_cell[0] - new_x)**2 + 
                                           (player_cell[1] - new_z)**2)
                        if new_dist < best_dist:
                            best_dist = new_dist
                            best_move = (new_x, new_z)
                
                if best_move:
                    enemy["cell"] = best_move
        else:
            # Patrol mode
            enemy["state"] = "patrol"
            
            if not hasattr(enemy, '_patrol_timer'):
                enemy['_patrol_timer'] = 0
            enemy['_patrol_timer'] += dt
            
            if enemy['_patrol_timer'] > 1.0:  # Move every 1 second
                enemy['_patrol_timer'] = 0
                
                # Random movement
                import random
                moves = [(1, 0), (-1, 0), (0, 1), (0, -1)]
                random.shuffle(moves)
                
                for move in moves:
                    new_x = enemy_cell[0] + move[0]
                    new_z = enemy_cell[1] + move[1]
                    if can_enemy_move_to(new_x, new_z, state):
                        enemy["cell"] = (new_x, new_z)
                        break
        
        # Check collision with player
        if enemy["cell"] == player_cell and not player_in_safe:
            # Player hit by enemy
            state["lives"] -= 1
            
            # Respawn player at last visited safe zone, or level start
            respawn_cell = state.get("last_safe_zone") or (1, 1)
            state["player"]["cell"] = respawn_cell
            state["player"]["target_cell"] = respawn_cell
            
            # Reset player world position for smooth movement
            maze = state["maze"]
            if maze:
                rows = len(maze)
                cols = len(maze[0])
                wx, wz = cell_to_world(respawn_cell[0], respawn_cell[1], cols, rows)
                state["player"]["world_x"] = wx
                state["player"]["world_z"] = wz
            
            if state["lives"] <= 0:
                state["game_over"] = True

def can_enemy_move_to(cx, cz, state):
    """Check if enemy can move to a cell"""
    maze = state["maze"]
    if not maze:
        return False
    
    rows = len(maze)
    cols = len(maze[0])
    
    if cx < 0 or cx >= cols or cz < 0 or cz >= rows:
        return False
    
    if maze[cz][cx] == 1:
        return False
    
    # Enemies can't go through closed doors
    for door in state["doors"]:
        if door["cell"] == (cx, cz) and not door["open"]:
            return False
    
    return True
