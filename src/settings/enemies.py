"""
Enemies and Boss Configuration.
"""
from src.settings.display import RED, GREEN, CYAN, COLOR_BROWN, COLOR_PURPLE

# ==============================================================================
# ZOMBIES (COMMON)
# ==============================================================================
ZOMBIE_SPAWN_DIST = 50          # Minimum distance from screen edge to spawn enemies
ZOMBIE_SIZE = 30                # Base enemy sprite size (width/height)
ZOMBIE_FUSION_SCORE = 20        # Points awarded for joining
ZOMBIE_GLOW_RADIUS = 35         # Radius of the visual glow effect around enemies
ZOMBIE_JITTER = 0.2             # Intensity of random movement jitter

SPAWN_RATE = 1000               # Base time between enemy spawns (in milliseconds)
RATE_MULT_STANDARD = 2.0        # Multiplier for Standard Zombie attack rate
SPAWN_WEIGHTS = [60, 20, 10, 10] # Spawn chances: [Std, Fast, Tank, Ranged]
SPAWN_MIN_RATE = 200            # Minimum spawn rate cap
SPAWN_RATE_DECAY = 100          # Spawn rate reduction per level
SPAWN_SPEED_INCREMENT = 0.1     # Speed multiplier increase per level

# Fusion / Mutation Constants
ZOMBIE_GROWTH_SCALE = 0.2       # Scale increment when a zombie consumes another
ZOMBIE_GROWTH_DAMAGE_MULT = 1.5 # Damage multiplier applied after Fusion
FUSION_COOLDOWN = 1000          # Cooldown between zombie fusions
ZOMBIE_EXPLODE_TIME_MIN = 3000  # Min time before explosion (ms)
ZOMBIE_EXPLODE_TIME_MAX = 7000  # Max time before explosion (ms)
ZOMBIE_EXPLODE_RADIUS = 250     # Blast radius
ZOMBIE_EXPLODE_DMG = 20         # Blast damage

# Combat AI
ATTACK_RANGE_MELEE = 400        # Distance at which melee zombies attempt to attack (px)
ATTACK_RANGE_RANGED = 600       # Distance at which ranged zombies start shooting (px)

# ==============================================================================
# ENEMY TYPES
# ==============================================================================

# Standard Zombie
ZOMBIE_STD_SPEED = 200
ZOMBIE_STD_HEALTH = 30
ZOMBIE_STD_DAMAGE = 10
ZOMBIE_STD_SCORE = 10
ZOMBIE_STD_COLOR = RED
ZOMBIE_STD_IMG = "enemies/zombie_standard.png"
ZOMBIE_STD_PROJ_IMG = "projectiles/zombie_standard_shot.png"
ZOMBIE_STD_PROJ_SPEED = 250
ZOMBIE_STD_PROJ_DMG = 5
ZOMBIE_STD_PROJ_SIZE = 20

# Fast Zombie (Runner)
ZOMBIE_FAST_SPEED = 320
ZOMBIE_FAST_HEALTH = 15
ZOMBIE_FAST_DAMAGE = 5
ZOMBIE_FAST_SCORE = 15
ZOMBIE_FAST_COLOR = COLOR_PURPLE
ZOMBIE_FAST_IMG = "enemies/zombie_fast.png"
ZOMBIE_FAST_PROJ_IMG = "projectiles/zombie_fast_shard.png"
ZOMBIE_FAST_PROJ_SPEED = 400
ZOMBIE_FAST_PROJ_DMG = 5
ZOMBIE_FAST_PROJ_SIZE = 15

# Tank Zombie (Strong)
ZOMBIE_TANK_SPEED = 120
ZOMBIE_TANK_HEALTH = 100
ZOMBIE_TANK_DAMAGE = 20
ZOMBIE_TANK_SCORE = 30
ZOMBIE_TANK_COLOR = COLOR_BROWN
ZOMBIE_TANK_IMG = "enemies/zombie_tank.png"
ZOMBIE_TANK_SCALE = 1.5
ZOMBIE_TANK_PROJ_IMG = "projectiles/zombie_tank_rock.png"
ZOMBIE_TANK_PROJ_SPEED = 200
ZOMBIE_TANK_PROJ_DMG = 20
ZOMBIE_TANK_PROJ_SIZE = 40

# Ranged Zombie (Spitter)
ZOMBIE_RANGED_SPEED = 180
ZOMBIE_RANGED_HEALTH = 40
ZOMBIE_RANGED_DAMAGE = 8
ZOMBIE_RANGED_SCORE = 20
ZOMBIE_RANGED_COLOR = CYAN
ZOMBIE_RANGED_IMG = "enemies/zombie_ranged.png"
ZOMBIE_RANGED_PROJ_IMG = "projectiles/zombie_ranged_orb.png"
ZOMBIE_RANGED_PROJ_SPEED = 300
ZOMBIE_RANGED_PROJ_DMG = 8
ZOMBIE_RANGED_PROJ_SIZE = 32

# ==============================================================================
# BOSSES
# ==============================================================================
BOSS_SPAWN_OFFSET = -100        # Spawn Distance (Y) above screen top
BOSS_HITBOX_INFLATE = -20       # Hitbox reduction
BOSS_DEFAULT_SPECIAL_CD = 5000  # Default cooldown
BOSS_LEVEL_GOLIATH = 5          # Level to spawn Goliath
BOSS_LEVEL_HIVE = 10            # Level to spawn Hive

# Goliath
BOSS_GOLIATH_HEALTH = 500
BOSS_GOLIATH_SIZE = 64
BOSS_GOLIATH_SPEED = 30
BOSS_GOLIATH_DAMAGE = 10
BOSS_GOLIATH_SCORE = 500
BOSS_GOLIATH_COLOR = COLOR_BROWN
BOSS_GOLIATH_IMG = "enemies/boss_goliath.png"
BOSS_GOLIATH_ATTACK_RANGE = 100
BOSS_GOLIATH_CHARGE_SPEED = 200
BOSS_GOLIATH_CHARGE_DURATION = 2000
BOSS_GOLIATH_CHARGE_CD = 4000
BOSS_GOLIATH_CHARGE_TRIGGER_DIST = 500
BOSS_GOLIATH_WARNING_DURATION = 1000
BOSS_GOLIATH_QUAKE_CD = 5000    # Reduced from 8000
BOSS_GOLIATH_QUAKE_RANGE = 250
BOSS_GOLIATH_QUAKE_DMG = 20     # Increased from 5
BOSS_GOLIATH_GLOW_RADIUS = 80   # Custom glow size

# Hive
BOSS_HIVE_HEALTH = 1500
BOSS_HIVE_SIZE = 80
BOSS_HIVE_SPEED = 50
BOSS_HIVE_DAMAGE = 40
BOSS_HIVE_SCORE = 2000
BOSS_HIVE_COLOR = (50, 0, 100)
BOSS_HIVE_IMG = "enemies/boss_hive.png"
BOSS_HIVE_ATTACK_RANGE = 800
BOSS_HIVE_KEEPAWAY_DIST = 500
BOSS_HIVE_ENTRY_Y = 150
BOSS_HIVE_SPAWN_CD = 4000
BOSS_HIVE_SWARM_COUNT = 12
BOSS_HIVE_SPAWN_OFFSET = 40
BOSS_HIVE_GLOW_RADIUS = 100     # Custom glow size

# Special Enemies (Bees)
BEE_SPEED = 180
BEE_HEALTH = 10
BEE_DAMAGE = 5
BEE_SCORE = 5
BEE_SCALE = 0.7
BEE_AGGRO_RANGE = 250
BEE_ROTATION_OFFSET = 135
