import pygame
from src.core.game_controller import Game
from src.settings.debug import (
    DEBUG_AUTOPLAY_MODE, AUTOPLAY_SEQUENCE,
    AUTOPLAY_EXIT_ON_FINISH
)
from src.utils.debug_log import log_debug

if __name__ == "__main__":
    g = Game()
    
    # AutoPlay Initialization
    if DEBUG_AUTOPLAY_MODE:
        log_debug(True, "AUTOPLAY", "=== QA TEST SESSION STARTED ===")
        log_debug(True, "AUTOPLAY", f"Sequence: {len(AUTOPLAY_SEQUENCE)} steps")
        
    # Standard Game Loop
    # (AutoPlay now hooks into UI menus directly)
    while g.running:
        g.ui.show_start_screen(g.canvas)
        if g.running:
            g.new_game()
            g.save_data()
            if g.running:
                if g.victory:
                    g.ui.show_victory_screen(g.canvas)
                elif not g.paused_quit:
                    g.ui.show_go_screen(g.canvas)
                else:
                    g.paused_quit = False # Reset flag

    if DEBUG_AUTOPLAY_MODE:
        log_debug(True, "AUTOPLAY", "=== QA TEST SESSION COMPLETE ===")

    pygame.quit()
