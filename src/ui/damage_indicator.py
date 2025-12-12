import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *

from src.utils.debug_log import log_debug
from src.settings.debug import DEBUG_DAMAGE_POPUPS

class DamageText:
    """
    A single floating damage number.
    """
    def __init__(self, x, y, value, color):
        self.x = x
        self.y = y
        self.value = value
        self.color = color
        self.lifetime = POPUP_LIFETIME
        self.alpha = 255
        self.font = pygame.font.Font(None, POPUP_FONT_SIZE)
        
        # Render the text surface once
        self.image = self.font.render(str(value), True, self.color)
        self.rect = self.image.get_rect(center=(x, y))

    def update(self, dt):
        """
        Move up and fade out.
        dt is in seconds, lifetime is in ms.
        """
        self.lifetime -= dt * 1000  # Convert seconds to ms
        
        # Move Up
        self.y -= POPUP_SPEED * (dt / 0.016) # Normalize to approx 60fps
        self.rect.centery = int(self.y)

        # Fade Alpha
        if self.lifetime < POPUP_FADE_START:
            # Linear fade from 255 to 0 over remaining time
            fade_progress = self.lifetime / POPUP_FADE_START
            self.alpha = max(0, int(255 * fade_progress))
            self.image.set_alpha(self.alpha)

    def draw(self, surface, offset):
        """
        Draw at world position + camera offset.
        """
        draw_pos = (self.rect.x + offset.x, self.rect.y + offset.y)
        surface.blit(self.image, draw_pos)


class DamageTextManager:
    """
    Manages a pool of floating text instances.
    """
    def __init__(self):
        self.texts = []

    def add(self, x, y, value, color=POPUP_COLOR_ENEMY):
        """
        Spawn a new damage popup if enabled.
        """
        if not ENABLE_DAMAGE_POPUPS:
            return

        # Simple limit to prevent lag if too many
        if len(self.texts) > 50:
            self.texts.pop(0)

        popup = DamageText(x, y, value, color)
        self.texts.append(popup)
        log_debug(DEBUG_DAMAGE_POPUPS, "POPUP", f"created text='{value}' at ({int(x)}, {int(y)})")

    def update(self, dt):
        """
        Update all active texts.
        """
        for text in self.texts:
            text.update(dt)
        
        # Remove dead texts
        for t in self.texts:
            if t.lifetime <= 0:
                log_debug(DEBUG_DAMAGE_POPUPS, "POPUP", f"removed text='{t.value}' at ({int(t.x)}, {int(t.y)})")
        
        self.texts = [t for t in self.texts if t.lifetime > 0]

    def draw(self, surface, offset):
        """
        Draw all texts.
        """
        for text in self.texts:
            text.draw(surface, offset)
