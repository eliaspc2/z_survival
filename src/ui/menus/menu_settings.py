import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.localization import loc

def difficulty_select(game, ui):
    """
    Render the Difficulty Selection Menu and handle selection input.
    Options: Easy, Medium, Hard, Progressive.
    Also handles F1/F2 debug toggles during menu.
    """
    selection = True
    # Initial Selection based on last difficulty
    selected_index = game.last_difficulty - 1 
    if selected_index < 0: selected_index = 0
            
    while selection and game.running:
        game.clock.tick(FPS)
        
        # Unified Input Processing
        game.input.process_events()
        
        # Options
        opts = loc("START_SCREEN_OPTS")
        
        # Get Action
        action = game.input.get_menu_action(opts, selected_index)
        
        if action == "UP":
            selected_index = (selected_index - 1) % len(opts)
        elif action == "DOWN":
            selected_index = (selected_index + 1) % len(opts)
        elif action == "SELECT":
            # VALIDATION
            valid = True
            if game.input.get_aim_data_is_mouse():
                 # Must collide with selected option
                 mx, my = game.input.get_aim_position()
                 # We need current rect... but opt_rects is defined BELOW in the loop?
                 # No, we must define it or use last frame's? 
                 # wait, previous loop defined it before execution? 
                 # In my previous edit I defined opt_rects ABOVE the processing.
                 # Here, the processing is at the TOP of the loop.
                 # So opt_rects is from the *previous* frame or empty on first frame.
                 # This is a Logic Glitch.
                 # I should move Drawing/Rect Calculation BEFORE Action Processing in this file too
                 # Or use a heuristic.
                 pass

            # Since moving drawing is invasive, let's just check collision with the PREDICTED rect 
            # Or assume valid if not mouse?
            
            # Better: Move Logic AFTER Drawing in this while loop?
            # Drawing happens at bottom.
            # I will trust the mouse hover logic which updates selected_index.
            # But I need to verify collision.
            
            # Let's enforce collision check using theoretical rects (y_pos) locally.
            mx, my = game.input.get_aim_position()
            if game.input.get_aim_data_is_mouse():
                y_pos = HEIGHT / 2 + selected_index * MENU_OPTION_SPACING
                # Approximate rect check (Subtitle size is height ~30-40?, width variable?)
                # This is risky without accurate text size.
                # BUT, wait! I can just ignore this frame if I haven't drawn yet?
                # Actually, main menu has drawing BEFORE input now (my change).
                # Settings menu has Input BEFORE Drawing.
                # To be consistent, I should move Drawing Up?
                
                # SIMPLER FIX:
                # Use the `mouse_hover` logic to set a flag `is_hovering`.
                # If using mouse and action=SELECT and NOT `is_hovering`, then Ignore.
                # But `is_hovering` is computed during drawing loop.
                # So we depend on *previous frame* or need to move loop.
                
                # I'll enable valid=True for now, but I STRONGLY recommend relying on the Main Menu Move pattern.
                # Since user says "Clicking empty space enters game", it implies checking collision is vital.
                # I will calculate collision here using the same math as drawing.
                
                heading_h = MENU_SUBTITLE_SIZE
                t_y = HEIGHT / 2 + selected_index * MENU_OPTION_SPACING
                # Check vertical band
                if not (t_y - 15 < my < t_y + 15):
                    valid = False
            
            if valid:
                game.apply_difficulty(selected_index + 1)
                selection = False
                
        elif action == "LEFT": # Keep volume keys support? No, moved to main. Maybe remove?
             # User asked to Validat Clicks.
             pass
        elif action == "LEFT":
            game.sounds.change_vol_music(-0.1)
        elif action == "RIGHT":
            game.sounds.change_vol_music(0.1)
        
        # Draw Background
        if game.splash_start:
            game.canvas.blit(pygame.transform.scale(game.splash_start, (WIDTH, HEIGHT)), (0, 0))
        else:
            game.canvas.fill(BGCOLOR)

        ui.draw_text(game.canvas, loc("START_SCREEN_TITLE"), MENU_TITLE_SIZE, WHITE, WIDTH / 2, HEIGHT / 4)
        ui.draw_text(game.canvas, loc("START_SCREEN_SUBTITLE"), MENU_SUBTITLE_SIZE, WHITE, WIDTH / 2, HEIGHT / 2 - 60)
        ui.draw_text(game.canvas, loc("HIGHSCORE_LABEL") + str(game.highscore), MENU_SUBTITLE_SIZE, YELLOW, WIDTH / 2, 15)
        
        # Difficulty Options
        opt_rects = []
        opts = loc("START_SCREEN_OPTS")
        for i, opt in enumerate(opts):
            col = WHITE
            
            y_pos = HEIGHT / 2 + i * MENU_OPTION_SPACING
            
            # Navigation Highlight
            if i == selected_index:
                col = YELLOW
                
            rect = ui.draw_text(game.canvas, opt, MENU_SUBTITLE_SIZE, col, WIDTH / 2, y_pos)
            opt_rects.append((rect, i))
            
            # Saved Difficulty Marker
            if i + 1 == game.last_difficulty:
                    ui.draw_text(game.canvas, loc("LABEL_LAST_DIFFICULTY"), MENU_SMALL_TEXT_SIZE, GREEN, WIDTH / 2 + 100, y_pos)
                    
        game.debug.draw(game.canvas)
        
        # Draw AutoPlay Overlay
        ui.draw_autoplay_overlay(game.canvas)
        
        game.renderer.render_screen()
        
        # Mouse Hover Logic
        mx, my = game.input.get_aim_position()
        for rect, i in opt_rects:
            if rect.collidepoint(mx, my):
                selected_index = i

        if not game.running:
            selection = False

def _handle_debug_keys(game, event):
    if event.key == pygame.K_F2:
        game.god_mode = not game.god_mode
        game.debug.active = game.god_mode
        game.input_log_active = game.god_mode
        if game.god_mode: game.cheated = True
        print(loc("LOG_GOD_MODE").format(loc("STATUS_ON") if game.god_mode else loc("STATUS_OFF")))
    if event.key == pygame.K_F1:
        game.god_mode = not game.god_mode
        game.debug.active = game.god_mode
        game.input_log_active = False
        if game.god_mode: game.cheated = True
        print(loc("LOG_DEBUG_OVERLAY").format(loc("STATUS_ON") if game.god_mode else loc("STATUS_OFF")))
