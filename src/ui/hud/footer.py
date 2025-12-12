import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *

class Footer:
    """
    Manages the Bottom Bar UI.
    
    Responsibility:
        - Displays the Combat Log / Message feed.
    """
    def __init__(self, game, ui_manager):
        """
        Initializes the Footer.

        Args:
            game: The main game object.
            ui_manager: The UI manager for drawing text.
        """
        self.game = game
        self.ui = ui_manager

    def draw(self, screen):
        """
        Render the footer panel (Combat Log).
        """
        # Background
        pygame.draw.rect(screen, DARKGREY, (0, HEIGHT - FOOTER_HEIGHT, WIDTH, FOOTER_HEIGHT))
        pygame.draw.line(screen, WHITE, (0, HEIGHT - FOOTER_HEIGHT), (WIDTH, HEIGHT - FOOTER_HEIGHT), 2)
        
        # Messages from LogManager
        msgs = self.game.logger.get_messages()
        y = HEIGHT - FOOTER_HEIGHT + FOOTER_PADDING
        for msg, t in msgs:
            self.game.ui.draw_text(screen, msg, FOOTER_TEXT_SIZE, LIGHTGREY, 20, y, align="left")
            y += FOOTER_TEXT_SPACING

        self.draw_ability_icons(screen)

    def draw_ability_icons(self, screen):
        """
        Draw Dash (Q) and Pulse (E) icons with cooldowns.
        """
        # Right side of the footer
        icon_size = 40
        padding = 10
        y = HEIGHT - FOOTER_HEIGHT + (FOOTER_HEIGHT - icon_size) // 2
        
        # Dash Icon (Q)
        x_dash = WIDTH - (icon_size * 2) - (padding * 3)
        self._draw_icon(screen, x_dash, y, icon_size, "Q", self.game.player.last_dash, self.game.player.dash_cooldown, CYAN)

        # Pulse Icon (E)
        x_pulse = WIDTH - icon_size - padding * 2
        self._draw_icon(screen, x_pulse, y, icon_size, "E", self.game.player.last_pulse, self.game.player.pulse_cooldown, (255, 0, 255))

    def _draw_icon(self, screen, x, y, size, label, last_use, cooldown, color):
        rect = pygame.Rect(x, y, size, size)
        
        # Background
        pygame.draw.rect(screen, (50, 50, 50), rect)
        pygame.draw.rect(screen, color, rect, 2)
        
        # Label
        # Label
        self.game.ui.draw_text(screen, label, 20, WHITE, x + size/2, y + size/2, align="center_center")
        
        # Cooldown Overlay
        now = pygame.time.get_ticks()
        elapsed = now - last_use
        if elapsed < cooldown:
            ratio = 1.0 - (elapsed / cooldown)
            h = int(size * ratio)
            # Draw dark overlay from bottom up or top down? 
            # Usual is radial, but rect wipe is easier.
            # Wipe top to bottom
            overlay = pygame.Surface((size, h))
            overlay.set_alpha(150)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (x, y))
            
            # Timer Text
            remaining = (cooldown - elapsed) / 1000.0
            self.game.ui.draw_text(screen, f"{remaining:.1f}", 12, RED, x + size/2, y - 10)

