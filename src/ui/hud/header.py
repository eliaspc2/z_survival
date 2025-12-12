import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.localization import loc

class Header:
    """
    Manages the Top Bar UI (Heads Up Display).
    
    Responsibility:
        - Displays Score, Level, and Progress.
        - Renders Player Health Bar.
        - Shows Controls hint.
    """
    def __init__(self, game, ui_manager):
        self.game = game
        self.ui = ui_manager

    def draw(self, screen):
        """
        Draw the HUD header bar.
        
        Includes:
        - Background panel.
        - Health Bar.
        - Score Counter.
        - Level Indicator.
        - Controls Hint.
        """
        # Background
        pygame.draw.rect(screen, DARKGREY, (0, 0, WIDTH, TOP_BAR_HEIGHT))
        pygame.draw.line(screen, WHITE, (0, TOP_BAR_HEIGHT), (WIDTH, TOP_BAR_HEIGHT), 2)
        
        # Health Bar
        self.draw_health_bar(screen, 10, 10, self.game.player.health)
        
        # Score
        self.ui.draw_text(screen, loc("SCORE_LABEL") + str(self.game.score), MENU_SUBTITLE_SIZE, WHITE, WIDTH / 2, 8)
        
        # Lvl
        self.ui.draw_text(screen, loc("LEVEL_LABEL") + str(self.game.level), MENU_SUBTITLE_SIZE, WHITE, WIDTH - 100, 8)
        
        # Controls Hint
        self.ui.draw_text(screen, loc("CONTROLS_HINT"), HEADER_CONTROLS_FONT_SIZE, LIGHTGREY, WIDTH / 2, 40)
        
        # Buff Indicators
        x_buff = HEADER_BUFF_START_X
        if self.game.player.shield_active:
             self.ui.draw_text(screen, loc("BUFF_SHIELD"), HEADER_BUFF_FONT_SIZE, BLUE, x_buff, 40)
             x_buff += HEADER_BUFF_SPACING
        if self.game.player.rapid_fire_active:
             self.ui.draw_text(screen, loc("BUFF_RAPID_FIRE"), HEADER_BUFF_FONT_SIZE, YELLOW, x_buff, 40)

    def draw_health_bar(self, surf, x, y, hp):
        """
        Render the player's health bar.
        
        Args:
            surf: Target surface.
            x, y: Top-left coordinates.
            hp: Current health value.
        """
        pct = max(hp / PLAYER_HEALTH, 0)

        BAR_LENGTH = 200
        BAR_HEIGHT = 20
        
        fill = pct * BAR_LENGTH
        outline_rect = pygame.Rect(x, y, BAR_LENGTH, BAR_HEIGHT)
        fill_rect = pygame.Rect(x, y, fill, BAR_HEIGHT)
        
        col = GREEN
        if pct < HEALTH_BAR_CRITICAL_THRESHOLD: col = RED
        elif pct < HEALTH_BAR_WARNING_THRESHOLD: col = YELLOW
        
        pygame.draw.rect(surf, DARKGREY, outline_rect)
        pygame.draw.rect(surf, col, fill_rect)
        pygame.draw.rect(surf, WHITE, outline_rect, 2)
        
        # Text on bar
        self.ui.draw_text(surf, loc("UI_HEALTH_DISPLAY").format(int(hp), int(PLAYER_HEALTH)), 14, WHITE, x + BAR_LENGTH/2, y + 2)
