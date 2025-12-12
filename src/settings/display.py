"""
Display, Colors, and Visual Effects Settings.
"""

# ==============================================================================
# SCREEN & RESOLUTION
# ==============================================================================
WIDTH = 1280                    # Window width in pixels
HEIGHT = 720                    # Window height in pixels
FPS = 60                        # Target frames per second
TITLE = "Z-Survival"            # Game Title
VERSION = "2.2"                # Current game version string.

# ==============================================================================
# COLORS (R, G, B)
# ==============================================================================
WHITE = (255, 255, 255)         # Pure white color (Text, borders)
BLACK = (0, 0, 0)               # Pure black color (Backgrounds, shadows)
DARKGREY = (40, 40, 40)         # Dark grey color (Panel backgrounds)
GREY = (128, 128, 128)          # Neutral grey color
LIGHTGREY = (100, 100, 100)     # Light grey color (Inactive elements)
GREEN = (0, 255, 0)             # Pure green (Player sprite, Health bars, Acid)
RED = (255, 0, 0)               # Pure red (Enemy sprites, Damage text)
YELLOW = (255, 255, 0)          # Pure yellow (Bullets, Highlights)
CYAN = (0, 255, 255)            # Cyan color (Player glow, Special effects)
BLUE = (0, 0, 255)              # Pure Blue (Shield Buff)
COLOR_BROWN = (100, 50, 0)      # Brown color (Tank Zombie, Earth effects)
COLOR_PURPLE = (150, 0, 255)    # Purple color (Fast Zombie, Shard projectiles)
BGCOLOR = DARKGREY              # Default background color

# ==============================================================================
# VISUAL FEEDBACK (SHAKE, POPUPS)
# ==============================================================================
SHAKE_INTENSITY_EXPLOSION = 15
SHAKE_INTENSITY_HIT = 5
SHAKE_DECAY = 0.9  # Multiplier per frame

# Damage Popups
POPUP_FONT_SIZE = 24
POPUP_COLOR_PLAYER = (255, 50, 50)  # Red for player damage
POPUP_COLOR_ENEMY = (255, 255, 255) # White for enemy damage
POPUP_COLOR_CRIT = (255, 215, 0)    # Gold for crits (future use)
POPUP_SPEED = 1.0  # Pixels per frame upward
POPUP_LIFETIME = 800 # Milliseconds
POPUP_FADE_START = 500 # When to start fading

# ==============================================================================
# EFFECTS (EXPLOSIONS, GLOW, PARTICLES)
# ==============================================================================
# Explosion Visuals
EXPLOSION_VISUAL_DURATION = 500     # Duration of explosion animation in milliseconds.
EXPLOSION_COLOR_R = 255             # Red component of explosion color.
EXPLOSION_COLOR_G = 100             # Green component of explosion color.
EXPLOSION_COLOR_B = 0               # Blue component of explosion color.
EXPLOSION_VISUAL_ALPHA = 150        # Transparency of explosion effect (0-255).
EXPLOSION_BORDER_ALPHA = 200        # Transparency of explosion border (0-255).
EXPLOSION_BORDER_WIDTH = 2          # Width of explosion border in pixels.
EXPLOSION_DEBUG_RANGE = 500         # Distance threshold for debug logging (px).

# Glow
GLOW_RADIUS_SMALL = 20          # Radius for small projectile glow
GLOW_RADIUS_MEDIUM = 25         # Radius for medium projectile glow
GLOW_RADIUS_LARGE = 350         # Radius for massive effects (Quake)
GLOW_DURATION_QUAKE = 1000      # Duration of Earthquake visual (ms)
GLOW_OUTER_ALPHA = 100          # Alpha for outer glow circle (0-255).
GLOW_INNER_ALPHA = 50           # Alpha for inner glow circle (0-255).
GLOW_INNER_SCALE = 0.8          # Scale factor for inner glow relative to outer.

# Blood/Particles
BLOOD_SPLATTER_COUNT_MIN = 5    # Minimum particles per blood effect.
BLOOD_SPLATTER_COUNT_MAX = 10   # Maximum particles per blood effect.
BLOOD_SPEED_MIN = 50            # Min speed of blood particles (px/sec).
BLOOD_SPEED_MAX = 200           # Max speed of blood particles (px/sec).
BLOOD_LIFETIME_MIN = 200        # Min duration of blood particles (ms).
BLOOD_LIFETIME_MAX = 500        # Max duration of blood particles (ms).
FLASH_INITIAL_ALPHA = 150       # Starting opacity for damage flash (0-255).
FLASH_FADE_SPEED = 2            # Speed at which damage flash fades out per frame.

# Ability FX
DASH_TRAIL_COLOR = (100, 255, 255) # Cyan/White
PULSE_WAVE_COLOR = (0, 255, 255) # Cyan
    
# ==============================================================================
# FEATURE TOGGLES
# ==============================================================================
ENABLE_SCREEN_SHAKE = True
ENABLE_DAMAGE_POPUPS = True
