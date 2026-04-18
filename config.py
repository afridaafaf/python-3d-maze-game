# config.py

CELL = 60          # size of each maze cell in world units
WALL_H = 35        # wall height
WALL_THICK = 4     # THINNER wall strips
FLOOR_THICK = 3    # floor thickness

# =============================================================================
# MAZE COLORS
# =============================================================================
COL_FLOOR = (0.88, 0.82, 0.68)       # Beige/sand floor (lighter)
COL_SAFE = (0.18, 0.58, 0.25)        # Green safe zone
COL_WALL = (0.52, 0.35, 0.20)        # Brown/wood walls
COL_MOVING_WALL = (0.45, 0.30, 0.18) # Slightly darker brown (still wall-like)
COL_BOUNDARY = (0.48, 0.30, 0.16)    # Boundary walls

# =============================================================================
# PLAYER COLORS
# =============================================================================
COL_PLAYER_HEAD = (0.00, 0.00, 0.00)   # Black
COL_PLAYER_BODY = (0.10, 0.45, 0.90)   # Strong Blue
COL_PLAYER_LEGS = (0.05, 0.12, 0.30)   # Dark Navy

# =============================================================================
# ENEMY COLORS
# =============================================================================
COL_ENEMY_BODY = (0.85, 0.20, 0.20)    # Red
COL_ENEMY_HEAD = (0.00, 0.15, 0.65)    # Navy Blue (brighter)

# =============================================================================
# COLLECTIBLES & OBJECTS
# =============================================================================
COL_COIN = (1.00, 0.00, 1.00)          # Magenta

# Keys
COL_KEY_P = (1.00, 0.20, 0.80)         # Pink key
COL_KEY_B = (0.20, 0.40, 1.00)         # Blue key
COL_KEY_Y = (1.00, 1.00, 0.20)         # Yellow key

# Doors
COL_DOOR_P = (1.00, 0.20, 0.80)        # Pink door
COL_DOOR_B = (0.20, 0.40, 1.00)        # Blue door
COL_DOOR_Y = (1.00, 1.00, 0.20)        # Yellow door

# Treasure box
COL_TREASURE = (0.60, 0.32, 0.10)      # Brown base
COL_TREASURE_COIN_MARKER = (1.00, 0.00, 1.00)  # Magenta marker
COL_TREASURE_LIFE_MARKER = (0.15, 0.85, 0.25)  # Green marker

# Exit beacon
COL_EXIT = (0.20, 0.85, 0.75)          # Teal-Cyan
