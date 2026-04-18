# render.py
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import math
import config

def cell_to_world(cx, cz, cols, rows):
    """Convert maze cell to world coords centered at origin."""
    ox = (cols - 1) / 2.0
    oz = (rows - 1) / 2.0
    wx = (cx - ox) * config.CELL
    wz = (cz - oz) * config.CELL
    return wx, wz

def ensure_quadric(state):
    if state["quadric"] is None:
        state["quadric"] = gluNewQuadric()

def set_camera(state):
    cam = state["camera"]
    (ex, ey, ez) = cam["pos"]
    (lx, ly, lz) = cam["look"]
    gluLookAt(ex, ey, ez, lx, ly, lz, 0, 1, 0)

# =============================================================================
# NIGHT VISIBILITY SYSTEM - Distance-based with flashlight radius
# Objects outside visibility radius are nearly BLACK, not just dim
# =============================================================================
def get_player_world_pos(state):
    """Get player's current world position for distance calculations"""
    player = state["player"]
    wx = player.get("world_x", 0)
    wz = player.get("world_z", 0)
    return wx, wz

def get_flashlight_radius(state):
    """Get visibility radius based on flashlight mode"""
    flashlight = state["flashlight_mode"]
    if flashlight == "wide":
        return 250.0  # Large radius (about 4 cells)
    elif flashlight == "focused":
        return 120.0  # Smaller radius (about 2 cells)
    else:
        return 60.0   # No flashlight - very limited (about 1 cell)

def get_flashlight_brightness(state):
    """Get brightness multiplier based on flashlight mode"""
    flashlight = state["flashlight_mode"]
    if flashlight == "wide":
        return 0.8    # Moderate brightness
    elif flashlight == "focused":
        return 1.0    # Full brightness within range
    else:
        return 0.4    # Dim without flashlight

def calculate_night_visibility(obj_wx, obj_wz, state):
    """
    Calculate visibility factor for an object based on distance from player.
    Returns a factor from 0.02 (nearly invisible/black) to 1.0 (fully visible)
    
    CRITICAL: Objects outside radius should be nearly BLACK, not just dim!
    """
    darkness = state.get("darkness_factor", 0.0)
    
    # During day, everything is fully visible
    if darkness <= 0.1:
        return 1.0
    
    # Get player position and distance to object
    player_wx, player_wz = get_player_world_pos(state)
    dx = obj_wx - player_wx
    dz = obj_wz - player_wz
    distance = math.sqrt(dx*dx + dz*dz)
    
    # Get flashlight settings
    radius = get_flashlight_radius(state)
    brightness = get_flashlight_brightness(state)
    
    # Calculate visibility with SHARP cutoff at radius edge
    if distance <= radius * 0.6:
        # Inner zone - full brightness
        visibility = brightness
    elif distance <= radius:
        # Transition zone - rapid falloff
        falloff = 1.0 - ((distance - radius * 0.6) / (radius * 0.4))
        visibility = brightness * falloff * 0.5 + 0.02  # Sharp drop
    else:
        # Outside range - nearly BLACK
        visibility = 0.02
    
    # Blend with day visibility based on darkness level
    day_visibility = 1.0
    final_visibility = day_visibility * (1.0 - darkness) + visibility * darkness
    
    return max(0.02, min(1.0, final_visibility))

def get_visibility_color(base_color, obj_wx, obj_wz, state):
    """Apply distance-based night visibility to a color"""
    visibility = calculate_night_visibility(obj_wx, obj_wz, state)
    return (base_color[0] * visibility, base_color[1] * visibility, base_color[2] * visibility)

def apply_night_dim(color, state, obj_wx=None, obj_wz=None):
    """Apply night dimming based on distance from player"""
    darkness = state.get("darkness_factor", 0.0)
    if darkness <= 0:
        return color
    
    # If position given, use distance-based visibility
    if obj_wx is not None and obj_wz is not None:
        return get_visibility_color(color, obj_wx, obj_wz, state)
    
    # Global fallback (should not be used for visible objects)
    return (color[0] * 0.1, color[1] * 0.1, color[2] * 0.1)

def get_entity_color(base_color, state, obj_wx=None, obj_wz=None, is_collectible=False):
    """Get entity color with night visibility applied"""
    darkness = state.get("darkness_factor", 0.0)
    
    if darkness <= 0.1:
        return base_color
    
    if obj_wx is not None and obj_wz is not None:
        visibility = calculate_night_visibility(obj_wx, obj_wz, state)
        # Collectibles are slightly brighter to help find them
        if is_collectible:
            visibility = min(1.0, visibility * 1.2)
        return (base_color[0] * visibility, base_color[1] * visibility, base_color[2] * visibility)
    
    # Fallback - very dark
    return (base_color[0] * 0.1, base_color[1] * 0.1, base_color[2] * 0.1)

# =============================================================================
# VIEW-BASED CULLING (Feature 4) - Camera-dependent rendering
# =============================================================================
def get_distance_to_camera(wx, wz, state):
    """Calculate horizontal distance from object to camera"""
    cam_pos = state["camera"]["pos"]
    dx = wx - cam_pos[0]
    dz = wz - cam_pos[2]
    return math.sqrt(dx*dx + dz*dz)

def is_in_view_direction(wx, wz, state):
    """Check if object is roughly in camera's viewing direction"""
    cam_pos = state["camera"]["pos"]
    cam_look = state["camera"]["look"]
    
    # Camera forward vector (horizontal only)
    fwd_x = cam_look[0] - cam_pos[0]
    fwd_z = cam_look[2] - cam_pos[2]
    fwd_len = math.sqrt(fwd_x*fwd_x + fwd_z*fwd_z)
    if fwd_len < 0.001:
        return True  # Camera looking straight down
    fwd_x /= fwd_len
    fwd_z /= fwd_len
    
    # Vector to object
    to_x = wx - cam_pos[0]
    to_z = wz - cam_pos[2]
    to_len = math.sqrt(to_x*to_x + to_z*to_z)
    if to_len < 0.001:
        return True  # Very close
    to_x /= to_len
    to_z /= to_len
    
    # Dot product: 1 = in front, -1 = behind
    dot = fwd_x * to_x + fwd_z * to_z
    return dot > -0.3  # Allow wide cone (approx 160 degrees)

def should_render_entity(wx, wz, state, max_distance=800):
    """
    Feature 4: Decide whether to render an entity based on camera.
    In top-down view, render everything.
    In first/third person, cull distant objects.
    """
    mode = state["camera_mode"]
    
    if mode == "top":
        return True  # Top-down shows everything
    
    dist = get_distance_to_camera(wx, wz, state)
    
    # Always render close objects
    if dist < 200:
        return True
    
    # Cull very far objects
    if dist > max_distance:
        return False
    
    # For medium distance, check if in view direction
    return is_in_view_direction(wx, wz, state)

# =============================================================================
# FLOOR - Dims gradually based on darkness_factor
# =============================================================================
# =============================================================================
# FLOOR - Dims based on distance from player (Night Mode)
# Refactored to draw individual tiles so we can cull distant ones
# =============================================================================
def draw_floor_platform(state, cols, rows):
    maze = state["maze"]
    
    # We draw the floor as individual tiles to support distance-based visibility
    base_color = config.COL_FLOOR
    
    # Pre-calculate player pos for distance checks
    player_wx, player_wz = get_player_world_pos(state)
    radius = get_flashlight_radius(state)
    darkness = state.get("darkness_factor", 0.0)
    
    # Optimization: if day mode, just draw big platform (much faster)
    if darkness <= 0.1:
        width = cols * config.CELL
        depth = rows * config.CELL
        glPushMatrix()
        glTranslatef(0, -config.FLOOR_THICK / 2, 0)
        glScalef(width, config.FLOOR_THICK, depth)
        glColor3f(*base_color)
        glutSolidCube(1)
        glPopMatrix()
        return

    # Night mode: draw per tile
    for z in range(rows):
        for x in range(cols):
            # Only draw floor where there is no wall (optional, but good for z-fighting)
            # Actually, standard is to draw floor everywhere under maze
            
            wx, wz = cell_to_world(x, z, cols, rows)
            
            # Distance culling
            dx = wx - player_wx
            dz = wz - player_wz
            dist = math.sqrt(dx*dx + dz*dz)
            
            # If too far, don't even draw (only when truly dark)
            if dist > radius * 1.5 and darkness > 0.6:
                continue
                
            color = get_entity_color(base_color, state, obj_wx=wx, obj_wz=wz)
            
            glPushMatrix()
            glTranslatef(wx, -config.FLOOR_THICK / 2, wz)
            glScalef(config.CELL, config.FLOOR_THICK, config.CELL)
            glColor3f(*color)
            glutSolidCube(1)
            glPopMatrix()

# =============================================================================
# SAFE ZONES - Small floor markings
# =============================================================================
def draw_safe_zone(state, wx, wz):
    color = get_entity_color(config.COL_SAFE, state, obj_wx=wx, obj_wz=wz)
    size = config.CELL * 0.5  # Smaller
    
    glPushMatrix()
    glTranslatef(wx, 0.5, wz)
    glScalef(size, 1, size)
    glColor3f(*color)
    glutSolidCube(1)
    glPopMatrix()

# =============================================================================
# WALLS - Very thin strips
# =============================================================================
def draw_wall_strips(state, cols, rows):
    maze = state["maze"]
    h = config.WALL_H
    t = config.WALL_THICK  # 4 units - very thin
    
    # Pre-calculate visibility info
    player_wx, player_wz = get_player_world_pos(state)
    radius = get_flashlight_radius(state)
    darkness = state.get("darkness_factor", 0.0)
    
    # Optimization buffer radius (walls slightly outside visibility should still be drawn to avoid pop-in)
    cull_dist = radius * 1.5
    
    for z in range(rows):
        for x in range(cols):
            if maze[z][x] == 1:
                wx, wz = cell_to_world(x, z, cols, rows)
                
                # Check distance for this wall block
                if darkness > 0.1:
                    dx = wx - player_wx
                    dz = wz - player_wz
                    dist = math.sqrt(dx*dx + dz*dz)
                    
                    # If too far, skip drawing entirely (only when truly dark to avoid pop-in)
                    if dist > cull_dist and darkness > 0.6:
                        continue
                        
                    color = get_entity_color(config.COL_WALL, state, obj_wx=wx, obj_wz=wz)
                else:
                    color = config.COL_WALL
                
                half = config.CELL / 2
                
                # North edge
                if z > 0 and maze[z-1][x] == 0:
                    glPushMatrix()
                    glTranslatef(wx, h/2, wz - half)
                    glScalef(config.CELL + t, h, t)
                    glColor3f(*color)
                    glutSolidCube(1)
                    glPopMatrix()
                
                # South edge
                if z < rows-1 and maze[z+1][x] == 0:
                    glPushMatrix()
                    glTranslatef(wx, h/2, wz + half)
                    glScalef(config.CELL + t, h, t)
                    glColor3f(*color)
                    glutSolidCube(1)
                    glPopMatrix()
                
                # West edge
                if x > 0 and maze[z][x-1] == 0:
                    glPushMatrix()
                    glTranslatef(wx - half, h/2, wz)
                    glScalef(t, h, config.CELL + t)
                    glColor3f(*color)
                    glutSolidCube(1)
                    glPopMatrix()
                
                # East edge
                if x < cols-1 and maze[z][x+1] == 0:
                    glPushMatrix()
                    glTranslatef(wx + half, h/2, wz)
                    glScalef(t, h, config.CELL + t)
                    glColor3f(*color)
                    glutSolidCube(1)
                    glPopMatrix()
                
                # Boundary edges
                if z == 0:
                    glPushMatrix()
                    glTranslatef(wx, h/2, wz - half)
                    glScalef(config.CELL + t, h, t)
                    glColor3f(*color)
                    glutSolidCube(1)
                    glPopMatrix()
                if z == rows - 1:
                    glPushMatrix()
                    glTranslatef(wx, h/2, wz + half)
                    glScalef(config.CELL + t, h, t)
                    glColor3f(*color)
                    glutSolidCube(1)
                    glPopMatrix()
                if x == 0:
                    glPushMatrix()
                    glTranslatef(wx - half, h/2, wz)
                    glScalef(t, h, config.CELL + t)
                    glColor3f(*color)
                    glutSolidCube(1)
                    glPopMatrix()
                if x == cols - 1:
                    glPushMatrix()
                    glTranslatef(wx + half, h/2, wz)
                    glScalef(t, h, config.CELL + t)
                    glColor3f(*color)
                    glutSolidCube(1)
                    glPopMatrix()

# =============================================================================
# MOVING WALL - Strip style to match walls
# =============================================================================
def draw_moving_wall(mw, cols, rows, state):
    cx, cz = mw["cell"]
    wx, wz = cell_to_world(cx, cz, cols, rows)
    
    offset = math.sin(mw["phase"]) * mw["amplitude"] * config.CELL
    if mw["axis"] == "x":
        wx += offset
    else:
        wz += offset
    
    # Use dynamic world position for visibility
    color = get_entity_color(config.COL_MOVING_WALL, state, obj_wx=wx, obj_wz=wz)
    
    # Draw as a wall-like strip segment
    glPushMatrix()
    glTranslatef(wx, config.WALL_H / 2, wz)
    glScalef(config.CELL * 0.6, config.WALL_H, config.WALL_THICK * 2)
    glColor3f(*color)
    glutSolidCube(1)
    glPopMatrix()

# =============================================================================
# PLAYER - SMALLER to fit in corridors with FACE INDICATOR
# =============================================================================
def draw_player(state, wx, wz):
    ensure_quadric(state)
    yaw = state["player"].get("yaw", 0)
    
    glPushMatrix()
    glTranslatef(wx, 0, wz)
    glRotatef(yaw, 0, 1, 0)
    
    # LEGS - small cubes
    glColor3f(*get_entity_color(config.COL_PLAYER_LEGS, state, obj_wx=wx, obj_wz=wz))
    glPushMatrix()
    glTranslatef(-2.5, 4, 0)
    glScalef(3, 8, 3)
    glutSolidCube(1)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(2.5, 4, 0)
    glScalef(3, 8, 3)
    glutSolidCube(1)
    glPopMatrix()
    
    # BODY - blue cube
    glColor3f(*get_entity_color(config.COL_PLAYER_BODY, state, obj_wx=wx, obj_wz=wz))
    glPushMatrix()
    glTranslatef(0, 13, 0)
    glScalef(8, 10, 5)
    glutSolidCube(1)
    glPopMatrix()
    
    # HEAD - black sphere
    glColor3f(*get_entity_color(config.COL_PLAYER_HEAD, state, obj_wx=wx, obj_wz=wz))
    glPushMatrix()
    glTranslatef(0, 22, 0)
    gluSphere(state["quadric"], 4, 10, 10)
    glPopMatrix()
    
    # FACE INDICATOR - White nose/face on front of head to show direction
    glColor3f(1.0, 1.0, 1.0)  # White
    glPushMatrix()
    glTranslatef(0, 22, 4)  # In front of head (positive Z is forward after yaw rotation)
    gluSphere(state["quadric"], 1.5, 8, 8)  # Small white sphere as "nose"
    glPopMatrix()
    
    # EYES - Two small white dots
    glPushMatrix()
    glTranslatef(-1.5, 23, 3.5)  # Left eye
    gluSphere(state["quadric"], 0.8, 6, 6)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(1.5, 23, 3.5)  # Right eye
    gluSphere(state["quadric"], 0.8, 6, 6)
    glPopMatrix()
    
    glPopMatrix()

# =============================================================================
# ENEMY - SMALLER with visible head
# =============================================================================
def draw_enemy(state, wx, wz):
    ensure_quadric(state)
    
    glPushMatrix()
    glTranslatef(wx, 0, wz)
    
    # BODY - red sphere (pass position for night visibility)
    glColor3f(*get_entity_color(config.COL_ENEMY_BODY, state, obj_wx=wx, obj_wz=wz))
    glPushMatrix()
    glTranslatef(0, 8, 0)
    gluSphere(state["quadric"], 7, 12, 12)
    glPopMatrix()
    
    # HEAD - navy cube on top
    glColor3f(*get_entity_color(config.COL_ENEMY_HEAD, state, obj_wx=wx, obj_wz=wz))
    glPushMatrix()
    glTranslatef(0, 18, 0)
    glScalef(6, 6, 6)
    glutSolidCube(1)
    glPopMatrix()
    
    glPopMatrix()

# =============================================================================
# COIN - Magenta sphere
# =============================================================================
def draw_coin(state, wx, wz):
    ensure_quadric(state)
    color = get_entity_color(config.COL_COIN, state, obj_wx=wx, obj_wz=wz, is_collectible=True)
    
    glPushMatrix()
    glTranslatef(wx, 8, wz)
    glColor3f(*color)
    gluSphere(state["quadric"], 5, 10, 10)
    glPopMatrix()

# =============================================================================
# KEY - Upright post with T-head (distinct from coins)
# =============================================================================
def draw_key(state, wx, wz, color_name):
    ensure_quadric(state)
    
    color_map = {"pink": config.COL_KEY_P, "blue": config.COL_KEY_B, "yellow": config.COL_KEY_Y}
    color = get_entity_color(color_map[color_name], state, obj_wx=wx, obj_wz=wz, is_collectible=True)
    
    glColor3f(*color)
    
    # Vertical post (upright cylinder)
    glPushMatrix()
    glTranslatef(wx, 0, wz)
    glRotatef(-90, 1, 0, 0)  # Stand upright
    gluCylinder(state["quadric"], 2, 2, 18, 8, 4)
    glPopMatrix()
    
    # T-shaped head (horizontal bar on top)
    glPushMatrix()
    glTranslatef(wx, 20, wz)
    glScalef(10, 3, 3)
    glutSolidCube(1)
    glPopMatrix()

# =============================================================================
# DOOR - Vertical gate barrier that touches walls (full corridor span)
# =============================================================================
def draw_door(state, wx, wz, color_name):
    color_map = {"pink": config.COL_DOOR_P, "blue": config.COL_DOOR_B, "yellow": config.COL_DOOR_Y}
    color = get_entity_color(color_map[color_name], state, obj_wx=wx, obj_wz=wz)
    
    # Full corridor width to touch walls on both sides
    glPushMatrix()
    glTranslatef(wx, config.WALL_H / 2, wz)
    glScalef(config.CELL, config.WALL_H, config.WALL_THICK * 1.5)
    glColor3f(*color)
    glutSolidCube(1)
    glPopMatrix()

# =============================================================================
# TREASURE - Chest with marker
# =============================================================================
def draw_treasure(state, wx, wz, kind):
    ensure_quadric(state)
    box_color = get_entity_color(config.COL_TREASURE, state, obj_wx=wx, obj_wz=wz)
    
    # Base box
    glPushMatrix()
    glTranslatef(wx, 6, wz)
    glScalef(12, 10, 10)
    glColor3f(*box_color)
    glutSolidCube(1)
    glPopMatrix()
    
    # Lid
    glPushMatrix()
    glTranslatef(wx, 13, wz)
    glScalef(13, 4, 11)
    glColor3f(box_color[0] * 0.75, box_color[1] * 0.75, box_color[2] * 0.75)
    glutSolidCube(1)
    glPopMatrix()
    
    # Marker
    marker = config.COL_TREASURE_COIN_MARKER if kind == "coins" else config.COL_TREASURE_LIFE_MARKER
    glPushMatrix()
    glTranslatef(wx, 18, wz)
    glColor3f(*get_entity_color(marker, state, obj_wx=wx, obj_wz=wz, is_collectible=True))
    gluSphere(state["quadric"], 3, 8, 8)
    glPopMatrix()

# =============================================================================
# EXIT - VERTICAL BEACON (pillar pointing UP + orb on TOP)
# =============================================================================
def draw_exit(state, wx, wz):
    """
    Draw exit as VERTICAL beacon:
    - Cylinder pillar standing upright (not horizontal!)
    - Sphere orb on top
    """
    ensure_quadric(state)
    color = get_entity_color(config.COL_EXIT, state, obj_wx=wx, obj_wz=wz, is_collectible=True)
    
    glColor3f(*color)
    
    # PILLAR - Must stand VERTICALLY (Y axis)
    # gluCylinder draws along Z by default, so rotate to point along Y
    pillar_height = 40
    pillar_radius = 6
    
    glPushMatrix()
    glTranslatef(wx, 0, wz)
    # Rotate -90 degrees around X axis to make cylinder point UP along Y
    glRotatef(-90, 1, 0, 0)
    gluCylinder(state["quadric"], pillar_radius, pillar_radius * 0.7, pillar_height, 12, 4)
    glPopMatrix()
    
    # ORB on top of pillar
    orb_y = pillar_height + 6
    glPushMatrix()
    glTranslatef(wx, orb_y, wz)
    gluSphere(state["quadric"], 8, 12, 12)
    glPopMatrix()

# =============================================================================
# HUD - In corners, not overlapping maze
# =============================================================================
def draw_hud(state):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 900, 0, 700)
    
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    glColor3f(1.0, 1.0, 1.0)
    
    draw_text(5, 685, f"Score: {state['score']}")
    draw_text(5, 665, f"Lives: {state['lives']}")
    draw_text(5, 645, f"Time: {int(state['time_remaining'])}s")
    draw_text(5, 625, f"Lvl: {state['level']}")
    
    inv = state["inventory"]
    draw_text(5, 605, f"P:{inv['pink']} B:{inv['blue']} Y:{inv['yellow']}")
    
    draw_text(860, 685, "NIGHT" if state["is_night"] else "DAY")
    
    if state["flashlight_mode"] != "none":
        draw_text(830, 665, f"[{state['flashlight_mode'][0].upper()}]")
    
    cam = {"top": "TOP", "third": "3RD", "first": "1ST"}
    draw_text(860, 645, cam.get(state["camera_mode"], ""))
    
    if state["game_over"]:
        draw_text(400, 350, "GAME OVER")
    elif state["level_complete"]:
        draw_text(370, 350, "LEVEL COMPLETE!")
    
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glPopMatrix()

def draw_text(x, y, text):
    glRasterPos2f(x, y)
    for char in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_12, ord(char))

# =============================================================================
# MAIN SCENE
# =============================================================================
def draw_scene(state):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    set_camera(state)
    
    maze = state["maze"]
    if not maze:
        return
    
    rows = len(maze)
    cols = len(maze[0])
    
    px, pz = state["player"]["cell"]
    # Use smooth world position for rendering (not cell-based)
    player_wx = state["player"].get("world_x", None)
    player_wz = state["player"].get("world_z", None)
    if player_wx is None or player_wz is None:
        player_wx, player_wz = cell_to_world(px, pz, cols, rows)
    
    draw_floor_platform(state, cols, rows)
    
    for (sx, sz) in state["safe_zones"]:
        swx, swz = cell_to_world(sx, sz, cols, rows)
        draw_safe_zone(state, swx, swz)
    
    draw_wall_strips(state, cols, rows)
    
    for mw in state["moving_walls"]:
        draw_moving_wall(mw, cols, rows, state)
    
    if state["exit"] is not None:
        ex, ez = state["exit"]["cell"]
        ewx, ewz = cell_to_world(ex, ez, cols, rows)
        draw_exit(state, ewx, ewz)
    
    if state["camera_mode"] != "first":
        draw_player(state, player_wx, player_wz)
    
    for e in state["enemies"]:
        ecx, ecz = e["cell"]
        ewx, ewz = cell_to_world(ecx, ecz, cols, rows)
        if should_render_entity(ewx, ewz, state):
            draw_enemy(state, ewx, ewz)
    
    for c in state["coins"]:
        if c["active"]:
            ccx, ccz = c["cell"]
            cwx, cwz = cell_to_world(ccx, ccz, cols, rows)
            if should_render_entity(cwx, cwz, state):
                draw_coin(state, cwx, cwz)
    
    for k in state["keys"]:
        if k["active"]:
            kcx, kcz = k["cell"]
            kwx, kwz = cell_to_world(kcx, kcz, cols, rows)
            if should_render_entity(kwx, kwz, state):
                draw_key(state, kwx, kwz, k["color"])
    
    for d in state["doors"]:
        if not d["open"]:
            dcx, dcz = d["cell"]
            dwx, dwz = cell_to_world(dcx, dcz, cols, rows)
            if should_render_entity(dwx, dwz, state):
                draw_door(state, dwx, dwz, d["color"])
    
    for t in state["treasures"]:
        if not t["opened"]:
            tcx, tcz = t["cell"]
            twx, twz = cell_to_world(tcx, tcz, cols, rows)
            if should_render_entity(twx, twz, state):
                draw_treasure(state, twx, twz, t["kind"])
    
    draw_hud(state)
