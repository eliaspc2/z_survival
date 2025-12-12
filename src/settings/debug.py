"""
Debug Configuration Module.

Controls developer tools, logging, and automated testing features.

HOW TO ACCESS:
- **Enable Debug**: Set `ALLOW_DEBUG = True` below.
- **F1 (In-Game/Menu)**: Toggle Debug Overlay (Hitboxes, Info).
- **F2 (In-Game/Menu)**: Toggle God Mode (Invincibility + Logs).
- **Autoplay**: Set `DEBUG_AUTOPLAY_MODE = True`. The bot will take control on launch.

DUAL-FLAG PATTERN:
All individual debug flags (e.g., DEBUG_OVERLAY) are logically AND-ed with
the master switch ALLOW_DEBUG via the 'DUAL-FLAG ENFORCEMENT' block at the end.
This ensures that disabling ALLOW_DEBUG strictly disables all debug features.
"""

# ==============================================================================
# MASTER SWITCH
# ==============================================================================
ALLOW_DEBUG = False              # Master Switch. If False, ALL debug features are disabled.

# ==============================================================================
# GAMEPLAY CHEATS
# ==============================================================================
GOD_MODE = False                # Player does not take damage. Score is not tracked.

# ==============================================================================
# DEVELOPMENT FLAGS
# ==============================================================================
ENABLE_AUDIO = True             # Master Audio Switch. Set False to globally mute.
INVERT_MOUSE_BUTTONS = False    # Swap Left/Right mouse click behavior.
SHOW_ZOMBIE_COUNTDOWN = False   # Show explosion timer above Exploder zombies.

# ==============================================================================
# LOGGING VERBOSITY (Console Output)
# ==============================================================================
DEBUG_OVERLAY = False           # Log generic entity lifecycle events.
DEBUG_INPUT_LOG = False         # Clogging Risk! Log every key press event.
DEBUG_ASSET_LOADING = False     # Log file paths when assets are loaded.
DEBUG_GAME_EVENTS = False       # Log major game events (spawns, deaths, waves).
DEBUG_AUDIO_EVENTS = False      # Log when sounds are played.
DEBUG_SHAKE_EVENTS = False      # Log when screen shake is triggered.
DEBUG_COLLISION_EVENTS = False  # Log collision detections.
DEBUG_DAMAGE_POPUPS = False     # Log creation of damage numbers.

# ==============================================================================
# AUTOPLAY (QA BOT)
# ==============================================================================
DEBUG_AUTOPLAY_MODE = True      # Enable Autonomous QA Bot.
DEBUG_AUTOPLAY_LOG = True      # Log high-level AI decisions to console.
DEBUG_AUTOPLAY_DECISION_LOG = False # Log granular AI targeting/movement decisions.
DEBUG_AUTOPLAY_SCREENS = True   # Log screen transitions.
AUTOPLAY_BLOCK_SCORE = True     # Prevent high scores from saving during AutoPlay.

# Timing Configuration (Seconds)
AUTOPLAY_MENU_TEST_DURATION = 5 # Duration to linger on menus (Start, Pause, End).
AUTOPLAY_PER_MODE_DURATION = 15 # Duration to test each gameplay difficulty mode.
AUTOPLAY_GLOBAL_DURATION = 0    # Override: Total run time (0 = disabled, use per-mode).

# Behavior Configuration
AUTOPLAY_EXIT_ON_FINISH = True  # Automatically quit application after all modes tested.

# ==============================================================================
# AUTOPLAY SEQUENCE CONFIGURATION
# ==============================================================================
# Define the exact script for the QA Bot to follow.
# Format: [ (Type, Duration, Description, *Args), ... ]
#
# STEP TYPES & ARGUMENTS:
# 1. "MENU" -> Navigate and Select an Option.
#    Args: (TargetOptionID)
#    - "new": Selects New Game.
#    - "resume": Selects Resume Game.
#    - "quit": Selects Quit.
#    - None: Navigation only (e.g. Difficulty Screen).
#
# 2. "GAMEPLAY" -> Play the game autonomously.
#    Args: (DifficultyID, StartLevel)
#    - DifficultyID: 1=Easy, 2=Medium, 3=Hard, 4=Progressive.
#    - StartLevel: Integer (e.g. 1, 5, 10).
#
# 3. "ACTION" -> Trigger a specific Game Event or Command.
#    Args: (CommandID)
#    - "PAUSE": Press Pause Key (opens Pause Menu).
#    - "WIN_GAME": Force Instant Victory (Go to Victory Screen).
#    - "LOSE_GAME": Force Instant Defeat (Go to Game Over Screen).
#
# EXAMPLES:
# - ("MENU", 5, "Start Screen", "new")
# - ("GAMEPLAY", 10, "Level 1 Test", 1, 1)
# - ("ACTION", 1, "Simulate Win", "WIN_GAME")

AUTOPLAY_SEQUENCE = [
    # --- SETUP ---
    ("MENU", 3, "Start Screen", "new"),
    ("MENU", 3, "Difficulty Select (Ignored)", None),

    # --- EASY MODE ---
    # Level 1: Standard Entry, 30s Test, Q/E check
    ("GAMEPLAY", 30, "Easy L1: Basics (30s)", 1, 1),
    ("ACTION", 1, "Action: Test Dash (Q)", "DASH"),  # Force trigger Dash
    ("ACTION", 1, "Action: Test Pulse (E)", "PULSE"), # Force trigger Pulse
    
    # Boss Scenarios (Restore/Jump)
    ("GAMEPLAY", 15, "Easy L5: Goliath Scenario", 1, 5),
    ("GAMEPLAY", 15, "Easy L10: Hive Scenario", 1, 10),
    
    ("ACTION", 1, "Reset to Menu", "LOSE_GAME"),
    ("MENU", 3, "Game Over (Wait)", None),
    ("MENU", 3, "Start Screen (Next)", "new"),

    # --- MEDIUM MODE ---
    ("GAMEPLAY", 30, "Medium L1: Basics (30s)", 2, 1),
    ("GAMEPLAY", 15, "Medium L5: Goliath Scenario", 2, 5),
    ("GAMEPLAY", 15, "Medium L10: Hive Scenario", 2, 10),
    
    ("ACTION", 1, "Reset to Menu", "LOSE_GAME"),
    ("MENU", 3, "Game Over (Wait)", None),
    ("MENU", 3, "Start Screen (Next)", "new"),

    # --- HARD MODE ---
    ("GAMEPLAY", 30, "Hard L1: Basics (30s)", 3, 1),
    ("GAMEPLAY", 15, "Hard L5: Goliath Scenario", 3, 5),
    ("GAMEPLAY", 15, "Hard L10: Hive Scenario", 3, 10),
    
    ("ACTION", 1, "Reset to Menu", "LOSE_GAME"),
    ("MENU", 3, "Game Over (Wait)", None),
    ("MENU", 3, "Start Screen (Next)", "new"),
    
    # --- PROGRESSIVE MODE ---
    ("GAMEPLAY", 30, "Prog L1: Basics (30s)", 4, 1),
    ("GAMEPLAY", 15, "Prog L5: Goliath Scenario", 4, 5),
    ("GAMEPLAY", 15, "Prog L10: Hive Scenario", 4, 10),

    ("ACTION", 1, "Finish Test (Win)", "WIN_GAME"),
    ("MENU", 5, "Victory Screen", None)
]

# AI Probabilities (0.0 - 1.0)
AUTOPLAY_DODGE_CHANCE = 0.3     # Probability to attempt dodging a projectile.
AUTOPLAY_PICKUP_CHANCE = 0.7    # Probability to chase a powerup.
AUTOPLAY_HIT_CHANCE = 0.7       # Probability to intentionally aim correctly (vs miss).
AUTOPLAY_DASH_CHANCE = 0.2      # Probability to usage Dash when in danger.
AUTOPLAY_PULSE_CHANCE = 0.1     # Probability to usage Pulse when surrounded.

# Jitter (Humanization)
AUTOPLAY_JITTER_AMOUNT = 0.3    # Randomness added to movement vector.
AUTOPLAY_AIM_JITTER = 5         # Randomness added to aim angle (degrees).

# ==============================================================================
# DEBUG VISUALS
# ==============================================================================
# ==============================================================================
# DEBUG VISUALS
# ==============================================================================
DEBUG_HIT_CIRCLE_COLOR = (255, 0, 255) # Color of hitboxes/radii when visualized (Magenta).
# Used by: src.entities.base.explosion.py to draw the expansion radius in Debug Mode.

# ==============================================================================
# DUAL-FLAG ENFORCEMENT — DO NOT TOUCH
# ==============================================================================
# This section ensures that if ALLOW_DEBUG is False, all flags become False,
# optimization and security regardless of their individual settings above.
DEBUG_ASSET_LOADING         = ALLOW_DEBUG and DEBUG_ASSET_LOADING
DEBUG_GAME_EVENTS           = ALLOW_DEBUG and DEBUG_GAME_EVENTS
DEBUG_COLLISION_EVENTS      = ALLOW_DEBUG and DEBUG_COLLISION_EVENTS
DEBUG_DAMAGE_POPUPS         = ALLOW_DEBUG and DEBUG_DAMAGE_POPUPS
DEBUG_SHAKE_EVENTS          = ALLOW_DEBUG and DEBUG_SHAKE_EVENTS
DEBUG_INPUT_LOG             = ALLOW_DEBUG and DEBUG_INPUT_LOG
DEBUG_OVERLAY               = ALLOW_DEBUG and DEBUG_OVERLAY
SHOW_ZOMBIE_COUNTDOWN       = ALLOW_DEBUG and SHOW_ZOMBIE_COUNTDOWN
DEBUG_AUTOPLAY_LOG          = ALLOW_DEBUG and DEBUG_AUTOPLAY_LOG
DEBUG_AUDIO_EVENTS          = ALLOW_DEBUG and DEBUG_AUDIO_EVENTS
GOD_MODE                    = ALLOW_DEBUG and GOD_MODE
DEBUG_AUTOPLAY_MODE         = ALLOW_DEBUG and DEBUG_AUTOPLAY_MODE
DEBUG_AUTOPLAY_DECISION_LOG = ALLOW_DEBUG and DEBUG_AUTOPLAY_DECISION_LOG
