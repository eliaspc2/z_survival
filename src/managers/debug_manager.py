import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.settings.debug import ALLOW_DEBUG, DEBUG_GAME_EVENTS, DEBUG_HIT_CIRCLE_COLOR

class DebugManager:
    """
    Provides debugging tools and visualizations.

    Responsibility:
        - Toggles debug mode state.
        - Renders hitbox overlays, direction vectors, and stats.
        - Logs entity instantiation for tracking.
    """
    def __init__(self, game):
        self.game = game
        self.active = False
        self.font = pygame.font.SysFont(None, 24)
    def log_instantiation(self, sprite, message="Created"):
        """
        Log the instantiation/event of an object if debug mode is active.
        
        Args:
            sprite (Sprite): The entity involved.
            message (str): Description of the event.
        """
        if not self.active: return
        
        now = pygame.time.get_ticks()
        minutes = now // 60000
        seconds = (now // 1000) % 60
        time_str = f"{minutes:02}:{seconds:02}"
        
        # Get Position
        pos_str = "N/A"
        in_view = False
        in_play = False
        
        if hasattr(sprite, 'rect'):
            x, y = sprite.rect.centerx, sprite.rect.centery
            pos_str = f"({int(x)}, {int(y)})"
            
            # Check View (Window)
            if 0 <= x <= WIDTH and 0 <= y <= HEIGHT:
                in_view = True
                
            # Check Play Area (Excluding Bars)
            if 0 <= x <= WIDTH and TOP_BAR_HEIGHT <= y <= HEIGHT - FOOTER_HEIGHT:
                in_play = True
        
        # Boolean to string symbols
        view_sym = "YES" if in_view else "NO"
        play_sym = "YES" if in_play else "NO"
        
        # Player Position Context
        p_pos = "N/A"
        try:
             px, py = self.game.player.rect.centerx, self.game.player.rect.centery
             p_pos = f"({int(px)}, {int(py)})"
        except Exception:
             pass

        log_msg = f"[DEBUG] [{time_str}] [{type(sprite).__name__}] {message} @ {pos_str} | View:{view_sym} | Play:{play_sym} | PlayerPos:{p_pos}"
        print(log_msg)

    def draw(self, screen):
        """
        Render visual debug elements (Overlays).
        """
        if self.active:
            # Draw "DEBUG MODE" indicator at top center
            debug_surf = self.font.render("--- DEBUG MODE ACTIVE ---", True, (255, 0, 0)) # Red
            rect = debug_surf.get_rect(center=(self.game.screen.get_width() // 2, 20))
            
            # Ensure it's drawn on top (called last usually)
            # Use screen coordinates, not canvas if possible, or canvas.
            # Assuming 'screen' passed here is standard surface.
            screen.blit(debug_surf, rect)
