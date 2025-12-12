import src.ui.menus.menu_main as menu_main
import src.ui.menus.menu_pause as menu_pause
import src.ui.menus.menu_settings as menu_settings

class MenuManager:
    """
    Manages all UI screens and Game States (Menu, Pause, GameOver).
    
    Responsibility:
        - Orchestrates UI screens via sub-modules.
        - Handles input during these states (selecting difficulty, quitting).
        - Transitions between game states.
    """
    def __init__(self, game, ui_manager):
        self.game = game
        self.ui = ui_manager

    def show_start_screen(self, screen):
        menu_main.show_start_screen(self.game, self.ui)

    def difficulty_select(self, screen):
        menu_settings.difficulty_select(self.game, self.ui)

    def show_pause_screen(self, screen):
        menu_pause.show_pause_screen(self.game, self.ui)

    def show_go_screen(self, screen):
        menu_main.show_go_screen(self.game, self.ui)

    def show_victory_screen(self, screen):
        menu_main.show_victory_screen(self.game, self.ui)

    def wait_for_key(self):
        menu_main.wait_for_key(self.game)
