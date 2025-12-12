"""
Gameplay Logic, Player Stats, Physics, and Difficulty.

Defines all constants related to game rules, entity statistics, control schemes,
and balancing parameters.
"""
import pygame
from src.localization import loc
from src.settings.display import GREEN, YELLOW, CYAN  # Needed for default colors

# ==============================================================================
# CONTROLS
# ==============================================================================
KEY_MOVE_LEFT = [pygame.K_LEFT, pygame.K_a]     # Keys to move Left
KEY_MOVE_RIGHT = [pygame.K_RIGHT, pygame.K_d]   # Keys to move Right
KEY_MOVE_UP = [pygame.K_UP, pygame.K_w]         # Keys to move Up
KEY_MOVE_DOWN = [pygame.K_DOWN, pygame.K_s]     # Keys to move Down
KEY_DASH = pygame.K_q           # Key to trigger Dash ability
KEY_PULSE = pygame.K_e          # Key to trigger Pulse ability
KEY_SHOOT = pygame.K_SPACE      # Key to Fire weapon
KEY_PAUSE = [pygame.K_p, pygame.K_ESCAPE]       # Keys to Toggle Pause Menu
KEY_SELECT_1 = [pygame.K_1, pygame.K_KP1]       # Key to select Difficulty 1
KEY_SELECT_2 = [pygame.K_2, pygame.K_KP2]       # Key to select Difficulty 2
KEY_SELECT_3 = [pygame.K_3, pygame.K_KP3]       # Key to select Difficulty 3

# ==============================================================================
# UI / VISUALS
# ==============================================================================
SHOW_DIRECTIONAL_INDICATORS = True # Master toggle for arrows/edge markers

# ==============================================================================
# PLAYER (HERO)
# ==============================================================================
PLAYER_SPEED = 300              # Player movement speed (pixels/second)
PLAYER_SIZE = 32                # Player sprite dimensions (pixels, assumed square)
PLAYER_COLOR = GREEN            # Fallback debug color for player
PLAYER_IMG = "player/player.png"  # Path to Player sprite asset
PLAYER_HEALTH = 100             # Starting Maximum Health
PLAYER_INVULNERABILITY = 1000   # Invulnerability duration after hit (milliseconds)
PLAYER_GLOW_RADIUS = 40         # Visual glow effect radius (pixels)
PLAYER_KNOCKBACK = 30           # Knockback distance applied to player on hit (pixels)
PLAYER_ROT_SPEED = 250          # Keyboard rotation speed (degrees/second)

# Abilities
# Dash (Q)
PLAYER_DASH_CD = 3000           # Cooldown between Dashes (milliseconds)
PLAYER_DASH_DIST = 300          # Distance traveled per Dash (pixels)
# Pulse (E)
PLAYER_PULSE_CD = 10000         # Cooldown between Pulses (milliseconds)
PLAYER_PULSE_RADIUS = 200       # Effective radius of Pulse (pixels)
PLAYER_PULSE_DAMAGE = 20        # Damage dealt to enemies by Pulse
PLAYER_PULSE_PUSH = 100         # Knockback force applied to enemies (pixels)

# Buffs
RAPID_FIRE_RATE = 100           # Refire rate during Rapid Fire buff (milliseconds)

# ==============================================================================
# PROJECTILES & PHYSICS
# ==============================================================================
# Player Bullets
BULLET_SPEED = 500              # Bullet velocity (pixels/second)
BULLET_LIFETIME = 1000          # Bullet existence duration (milliseconds)
BULLET_SIZE = 16                # Bullet sprite size (pixels)
BULLET_COLOR = YELLOW           # Bullet fallback debug color
PLAYER_BULLET_IMG = "projectiles/player_bullet.png" # Path to Bullet asset
BULLET_RATE = 250               # Standard refire rate (milliseconds)
BULLET_DAMAGE = 10              # Base damage per bullet hit

# Enemy Projectiles Base Stats
ZOMBIE_SPIT_SPEED = 6           # Base speed scalar for Acid Spit
ZOMBIE_SPIT_DAMAGE = 5          # Dmage dealt by Acid Spit
ZOMBIE_SPIT_RATE = 2000         # Average firing interval for Ranged Zombies (ms)
ZOMBIE_SPIT_SIZE = 32           # Visual size of Acid Spit (pixels)
MAX_ACID_SPITS = 5              # Soft cap on concurrent spits (logic dependent)
ACID_SPIT_SCORE = 5             # Score awarded for destroying a spit
PROJECTILE_DEFAULT_LIFETIME = 2000  # Default projectile lifetime (milliseconds)

# Advanced Physics
ORB_WEAVE_SPEED = 0.01          # Phase shift speed for waving projectiles
ORB_WEAVE_AMPLITUDE = 200.0     # Amplitude of wave motion (pixels)
FULL_CIRCLE_RADS = 6.28         # Two Pi (360 degrees in radians)

# ==============================================================================
# DIFFICULTY & PROGRESSION
# ==============================================================================
LEVEL_UP_TIME = 30000           # Duration per level in Progressive Mode (ms)
MAX_LEVELS = 10                 # Level cap for Progressive Mode
SAVE_FILE = "save_data.json"    # Checkpoint persistence file name

# Difficulty Configuration Dictionary
DIFFICULTY_SETTINGS = {
    1: {
        "name": loc("DIFF_EASY"),
        "spawn_rate": 3000,           # Milliseconds between enemy spawns
        "zombie_speed_mult": 0.5,     # Enemy speed multiplier
        "progressive": False,         # Static difficulty
        "max_spits": 10,              # Max concurrent projectiles
        "spit_speed_mult": 0.5,       # Projectile speed multiplier
        "hp_mult": 0.8,               # Enemy Health multiplier
        "dmg_mult": 0.5,              # Enemy Damage multiplier
        "powerup_lifetime": 15000,    # Powerup ground duration (ms)
        "bullet_life_mult": 1.2,      # Player range multiplier
        "powerup_effect_mult": 2.0    # Powerup potency multiplier
    },
    2: {
        "name": loc("DIFF_MEDIUM"),
        "spawn_rate": 1500,
        "zombie_speed_mult": 1.0,
        "progressive": False,
        "max_spits": 20,
        "spit_speed_mult": 1.0,
        "hp_mult": 1.0,
        "dmg_mult": 1.0,
        "powerup_lifetime": 10000,
        "bullet_life_mult": 1.0,
        "powerup_effect_mult": 1.0
    },
    3: {
        "name": loc("DIFF_HARD"),
        "spawn_rate": 500,
        "zombie_speed_mult": 1.3,
        "progressive": False,
        "max_spits": 50,
        "spit_speed_mult": 1.5,
        "hp_mult": 1.5,
        "dmg_mult": 1.5,
        "powerup_lifetime": 5000,
        "bullet_life_mult": 0.7,
        "powerup_effect_mult": 0.5
    },
    4: {
        "name": loc("DIFF_PROG"),
        "spawn_rate": 2500,
        "zombie_speed_mult": 0.6,
        "progressive": True,
        "max_spits": 30,
        "spit_speed_mult": 1.0,
        "hp_mult": 1.0,
        "dmg_mult": 1.0,
        "powerup_lifetime": 10000,
        "bullet_life_mult": 1.0,
        "powerup_effect_mult": 1.0
    }
}
DEFAULT_DIFFICULTY = 2          # Default difficulty index if save missing

# ==============================================================================
# POWER-UPS
# ==============================================================================
POWERUP_SPAWN_HZ = 5000         # Interval between powerup spawns (milliseconds)
POWERUP_LIFETIME = 10000        # Base duration on ground before despawn (ms)
POWERUP_SIZE = 24               # Powerup sprite size (pixels)

# Types
POWERUP_MEDKIT = "medkit"       # ID for Health Recovery
POWERUP_AMMO = "ammo"           # ID for Rapid Fire / Ammo
POWERUP_SHIELD = "shield"       # ID for Invulnerability Shield

# Effects
POWERUP_HEALTH_AMOUNT = 30      # HP restored by Medkit
POWERUP_SPEED_BOOST = 100       # Speed added (Legacy/Unused)
POWERUP_FIRERATE_MULT = 0.5     # Refire time multiplier (0.5 = 2x speed)
POWERUP_SHIELD_DURATION = 5000  # Shield effect duration (milliseconds)
POWERUP_RAPID_FIRE_DURATION = 5000 # Rapid Fire buff duration (milliseconds)

# Spawning
POWERUP_PROBS = {               # Probability weights for spawn types
    POWERUP_MEDKIT: 60,
    POWERUP_AMMO: 30,
    POWERUP_SHIELD: 10
}
POWERUP_SPAWN_WEIGHTS = [60, 30, 10] # List version corresponding to types
SPAWN_PADDING_X = 50            # Safety buffer from screen X edges (pixels)
SPAWN_PADDING_Y = 50            # Safety buffer from screen Y edges (pixels)
