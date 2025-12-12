import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.localization import loc

def show_pause_screen(game, ui):
    """
    Display the interactive Pause Menu.
    Options: Resume, Save Game, Quit to Main Menu.
    """
    options = [loc("PAUSE_OPT_RESUME"), loc("PAUSE_OPT_SAVE"), loc("PAUSE_OPT_QUIT")]
    selected_index = 0
    waiting = True
    feedback_message = ""
    feedback_timer = 0

    while waiting:
        dt = game.clock.tick(FPS) / 1000.0
        
        # Update AutoPlay Timing
        if hasattr(game.input, 'update'):
            game.input.update(dt)
        
        # Draw semi-transparent overlay on CANVAS
        s = pygame.Surface((WIDTH, HEIGHT))
        s.set_alpha(MENU_PAUSE_ALPHA)
        s.fill(BLACK)
        game.canvas.blit(s, (0, 0))
        
        # Draw Title
        ui.draw_text(game.canvas, loc("PAUSE_TITLE"), MENU_TITLE_SIZE, WHITE, WIDTH / 2, HEIGHT / 2 - 100)
        
        # Draw Options and Capture Rects
        opt_rects = []
        for i, option in enumerate(options):
            color = WHITE
            prefix = ""
            if i == selected_index:
                color = YELLOW
                prefix = "> "
            
            y_pos = HEIGHT / 2 + (i * MENU_OPTION_SPACING)
            # draw_text now returns rect
            rect = ui.draw_text(game.canvas, prefix + option, MENU_SUBTITLE_SIZE, color, WIDTH / 2, y_pos)
            opt_rects.append((rect, i))

        # Feedback
        if feedback_message:
            if pygame.time.get_ticks() - feedback_timer < 2000:
                ui.draw_text(game.canvas, feedback_message, MENU_SMALL_TEXT_SIZE, GREEN, WIDTH / 2, HEIGHT / 2 + 150)
            else:
                feedback_message = ""

        # Render to Screen (Scaling)
        # Render to Screen (Scaling)
        
        # Draw AutoPlay Overlay
        ui.draw_autoplay_overlay(game.canvas)
        
        game.renderer.render_screen()
        
        # Input Handling (Standardized)
        game.input.process_events()
        action = game.input.get_menu_action(options, selected_index)
        
        click = False
        if action == "UP":
            selected_index = (selected_index - 1) % len(options)
        elif action == "DOWN":
            selected_index = (selected_index + 1) % len(options)
        elif action == "SELECT":
             # VALIDATION
             valid = True
             if game.input.get_aim_data_is_mouse():
                 # Check collision
                 mx, my = game.input.get_aim_position()
                 
                 # Current rect
                 current_rect = opt_rects[selected_index][0]
                 if not current_rect.collidepoint(mx, my):
                     valid = False
            
             if valid:
                 click = True
             
        # Mouse Hover Check
        mx, my = game.get_mouse_pos()
        for rect, i in opt_rects:
            if rect.collidepoint(mx, my):
                selected_index = i
                # Check click (Simplified)
                if pygame.mouse.get_pressed()[0]:
                     # We can treat this as click, but ideally use events from process_events if captured
                     pass

        # Handle Action
        if click:
            if selected_index == 0: # RESUME
                waiting = False
                
            elif selected_index == 1: # SAVE
                game.save_session()
                feedback_message = loc("PAUSE_MSG_SAVED")
                feedback_timer = pygame.time.get_ticks()
                click = False # Consumed
                
            elif selected_index == 2: # QUIT
                game.save_session()
                waiting = False
                game.playing = False # Exit game loop
                game.paused_quit = True # Prevent Game Over screen (and save wipe)
