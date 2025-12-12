import pygame
from src.settings import display
from src.settings import gameplay
from src.settings import enemies
from src.settings import ui
from src.utils.paths import get_root_dir

def init_pygame(game):
    """Initialize Pygame and Display."""
    # Windows taskbar icon fix
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('ZSurvival.Game.2.0')
    except Exception:
        pass # Harmless if fails
        
    pygame.init()
    game.screen = pygame.display.set_mode((display.WIDTH, display.HEIGHT), pygame.RESIZABLE)
    game.canvas = pygame.Surface((display.WIDTH, display.HEIGHT))
    pygame.display.set_caption(display.TITLE)
    game.dir = get_root_dir()

    # Icon
    # Icon loading is handled later by load_icon(game) after AssetManager is ready.
    
    game.clock = pygame.time.Clock()
    from src.core.render.camera import Camera
    game.camera = Camera(display.WIDTH, display.HEIGHT)
    game.running = True
    game.font_name = pygame.font.match_font(ui.FONT_NAME)

def load_icon(game):
    """Load icon after assets are ready."""
    try:
        icon = game.assets.get_image("ui/game_icon.png")
        pygame.display.set_icon(icon)
    except Exception as e:
        print(f"Warning: Could not load icon: {e}")

def init_globals(game):
    """Initialize Game State variables."""
    game.spawn_rate = enemies.SPAWN_RATE
    game.zombie_speed_mult = 1.0
    game.max_spits = gameplay.MAX_ACID_SPITS
    game.spit_speed_mult = 1.0
    game.hp_mult = 1.0
    game.dmg_mult = 1.0
    game.progressive = False
    game.victory = False
    
    # Debug state initialized from debug_settings.py flags
    # ALLOW_DEBUG acts as a master switch
    from src.settings.debug import ALLOW_DEBUG, DEBUG_OVERLAY, DEBUG_INPUT_LOG, GOD_MODE
    
    if ALLOW_DEBUG:
        game.debug_mode = DEBUG_OVERLAY       # Entity events log
        game.god_mode = GOD_MODE              # Invincibility + no scoring
        game.input_log_active = DEBUG_INPUT_LOG # Input logging
        game.cheated = GOD_MODE               # Mark as cheated if God Mode
    else:
        game.debug_mode = False
        game.god_mode = False
        game.input_log_active = False
        game.cheated = False
        
    game.score = 0
    game.level = 1
    game.pending_session = None
    game.paused_quit = False
    game.current_difficulty = 1.0 
    game.session_time = 0.0
