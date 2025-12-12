"""
User Interface Configuration.
"""
from src.settings.display import DARKGREY, WHITE, BLACK, RED, GREEN

# ==============================================================================
# UI ASSETS & LAYOUT
# ==============================================================================
FONT_NAME = 'arial'             # Name of the font used for UI text
HS_FILE = "highscore.txt"       # Filename for storing highscore

# Splash Screen Images
IMG_START_SCREEN = "ui/splash_start.png"
IMG_GAME_OVER = "ui/splash_gameover.png"
IMG_VICTORY = "ui/splash_victory.png"

# Header UI
TOP_BAR_HEIGHT = 80             # Height of top UI bar (px)
HEADER_BG_COLOR = DARKGREY      # Header background color
HEADER_BG_ALPHA = 128           # Header transparency (0-255)
HEADER_TEXT_COLOR = WHITE       # Header text color
HEADER_LEVEL_TEXT_OFFSET_X = 100 # X offset for level text
HEADER_LEVEL_TEXT_Y = 15        # Y position for level text
HEADER_HEALTH_BAR_X = 10        # Health bar X position
HEADER_HEALTH_BAR_Y = 25        # Health bar Y position
HEADER_HEALTH_BAR_W = 200       # Health bar width
HEADER_HEALTH_BAR_H = 20        # Health bar height
HEADER_HEALTH_BAR_BORDER = 2    # Health bar border width
HEADER_PROGRESS_BAR_W = 300     # Progress bar width
HEADER_PROGRESS_BAR_H = 10      # Progress bar height
HEADER_PROGRESS_BAR_Y = 40      # Progress bar Y position
HEADER_PROGRESS_BAR_BG_COLOR = (20, 20, 20) # Progress bar track color

HEADER_CONTROLS_FONT_SIZE = 14
HEADER_BUFF_FONT_SIZE = 14
HEADER_BUFF_START_X = 250
HEADER_BUFF_SPACING = 60

# Footer UI
FOOTER_HEIGHT = 100             # Footer height (px)
FOOTER_BG_COLOR = (200, 200, 200) # Footer background color
FOOTER_TEXT_COLOR = BLACK       # Footer text color
FOOTER_LINE_COLOR = WHITE       # Footer separator line color
FOOTER_TEXT_SIZE = 18           # Font size for combat log
FOOTER_TEXT_SPACING = 20        # Vertical spacing
FOOTER_PADDING = 10             # Padding

# World UI (Health Bars)
ENEMY_BAR_WIDTH_FACTOR = 1.0
ENEMY_BAR_HEIGHT = 5
ENEMY_BAR_HEIGHT_SMALL = 5
ENEMY_BAR_OFFSET_Y = 5
ENEMY_BAR_COLOR_BG = RED
ENEMY_BAR_COLOR_FG = GREEN
ENEMY_TIMER_Y_OFFSET = 15
ENEMY_TIMER_FONT_SIZE = 12
ENEMY_TIMER_WARNING = 3

HEALTH_BAR_CRITICAL_THRESHOLD = 0.3
HEALTH_BAR_WARNING_THRESHOLD = 0.6

# HUD Text
HUD_BOSS_NAME_SIZE = 24
HUD_BOSS_NAME_OFFSET = 30
HUD_COUNTDOWN_SIZE = 12

# Aim
AIM_LINE_LENGTH = 15
AIM_U_OFFSET = 25

# Boss Bar
BOSS_BAR_WIDTH = 600
BOSS_BAR_HEIGHT = 25
BOSS_BAR_Y_OFFSET = 110

# Menu UI
MENU_TITLE_SIZE = 48
MENU_SUBTITLE_SIZE = 22
MENU_SMALL_TEXT_SIZE = 16
MENU_VOL_BUTTON_SIZE = 22
MENU_VOL_LABEL_SIZE = 20
MENU_PAUSE_ALPHA = 150
MENU_OPTION_SPACING = 40
MENU_VOL_Y_MUSIC = 80
MENU_VOL_Y_SFX = 50
