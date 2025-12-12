import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.localization import loc
import src.ui.menus.menu_settings as menu_settings

def show_start_screen(game, ui):
    """
    Display the Main Menu.
    Checks for active session to show 'Resume Game'.
    """
    has_session = game.data_manager.has_active_session()
    
    # Define Options
    OPT_RESUME = "resume"
    OPT_NEW = "new"
    OPT_QUIT = "quit"
    
    options = []
    if has_session:
        options.append((loc("MENU_OPT_RESUME"), OPT_RESUME))
    
    options.append((loc("MENU_OPT_NEW_GAME"), OPT_NEW))
    options.append((loc("MENU_OPT_QUIT"), OPT_QUIT))
    
    selected_index = 0
    waiting = True
    
    while waiting and game.running:
        dt = game.clock.tick(FPS) / 1000.0
        
        # Update AutoPlay Timing
        if hasattr(game.input, 'update'):
            game.input.update(dt)
        
        # Draw Background
        if game.splash_start:
            game.canvas.blit(pygame.transform.scale(game.splash_start, (WIDTH, HEIGHT)), (0, 0))
        else:
            game.canvas.fill(BGCOLOR)
            
        # Draw Title
        ui.draw_text(game.canvas, loc("START_SCREEN_TITLE"), MENU_TITLE_SIZE, WHITE, WIDTH / 2, HEIGHT / 4 - 50)
        ui.draw_text(game.canvas, VERSION, MENU_SMALL_TEXT_SIZE, GREY, WIDTH - 50, HEIGHT - 20)

        # Draw AutoPlay Overlay
        ui.draw_autoplay_overlay(game.canvas)

        # Draw Volume Controls (Interactive)
        _draw_volume_controls(game, ui, game.canvas)

        # Draw Options
        opt_rects = []
        for i, (label, action) in enumerate(options):
            color = WHITE
            prefix = ""
            if i == selected_index:
                color = YELLOW
                prefix = "> "
            
            y_pos = HEIGHT / 2 + (i * MENU_OPTION_SPACING)
            rect = ui.draw_text(game.canvas, prefix + label, MENU_SUBTITLE_SIZE, color, WIDTH / 2, y_pos)
            opt_rects.append((rect, i))
            
        # Render
        game.renderer.render_screen()
        
        # Input Logic (Unified)
        game.input.process_events()
        
        click = False
        action = game.input.get_menu_action(options, selected_index)
        
        # 1. Handle Volume Control Clicks (Prioritize this)
        if action == "SELECT":
             mx, my = game.input.get_aim_position()
             if _handle_volume_click(game, mx, my):
                 action = "NONE" # Suppress other actions

        # 2. Update Selection via Mouse Hover
        mx, my = game.input.get_aim_position()
        for rect, i in opt_rects:
            if rect.collidepoint(mx, my):
                selected_index = i
                
        # 3. Handle Navigation Actions
        if action == "UP":
            selected_index = (selected_index - 1) % len(options)
        elif action == "DOWN":
             selected_index = (selected_index + 1) % len(options)
        elif action == "LEFT":
             game.sounds.change_vol_music(-0.1)
        elif action == "RIGHT":
             game.sounds.change_vol_music(0.1)

        # 4. Handle Selection Actions (Start Game, etc) WITH VALIDATION
        elif action == "SELECT":
             # VALIDATION IS KEY: 
             # Only proceed if the mouse is actually touching the selected option
             # OR if the user used Keyboard (how to distinguish?)
             # HumanInputController merges them. 
             # Heuristic: If we are using mouse (aim data is mouse), force collision check?
             # Or simpler: Always check collision? NO, breaks keyboard.
             # 
             # Solution: If HumanInput says "using_mouse", we enforce collision.
             # If using keyboard/gamepad, we allow "blind" selection.
             
             valid_click = True
             if game.input.get_aim_data_is_mouse():
                 # Check if mouse is over the selected option
                 current_rect = opt_rects[selected_index][0]
                 if not current_rect.collidepoint(mx, my):
                     valid_click = False
            
             if valid_click:
                 click = True
             
        # Execute Action
        if click:
            label, menu_action = options[selected_index]
            
            if menu_action == OPT_RESUME:
                game.load_session()
                waiting = False
                
            elif menu_action == OPT_NEW:
                menu_settings.difficulty_select(game, ui)
                if game.running:
                    waiting = False
                    game.paused_quit = False # Reset flag just in case
                    
            elif menu_action == OPT_QUIT:
                waiting = False
                game.running = False

# --- Volume Control Helpers (Moved from menu_settings) ---

def _draw_volume_controls(game, ui, screen):
    draw_vol_control(game, ui, screen, loc("LABEL_MUSIC"), game.sounds.vol_music, HEIGHT - MENU_VOL_Y_MUSIC)
    draw_vol_control(game, ui, screen, loc("LABEL_SFX"), game.sounds.vol_sfx, HEIGHT - MENU_VOL_Y_SFX)

def draw_vol_control(game, ui, screen, label, value, y_pos):
    ui.draw_text(screen, label, MENU_VOL_LABEL_SIZE, WHITE, WIDTH / 2 - 120, y_pos)
    ui.draw_text(screen, f"{int(value * 100)}%", MENU_VOL_LABEL_SIZE, YELLOW, WIDTH / 2, y_pos)
    
    # Buttons
    mx, my = game.get_mouse_pos()
    
    # Minus
    minus_col = GREEN if (WIDTH/2 - 60 < mx < WIDTH/2 - 40 and y_pos - 10 < my < y_pos + 10) else WHITE
    ui.draw_text(screen, "[-]", MENU_VOL_BUTTON_SIZE, minus_col, WIDTH / 2 - 50, y_pos)
    
    # Plus
    plus_col = GREEN if (WIDTH/2 + 40 < mx < WIDTH/2 + 60 and y_pos - 10 < my < y_pos + 10) else WHITE
    ui.draw_text(screen, "[+]", MENU_VOL_BUTTON_SIZE, plus_col, WIDTH / 2 + 50, y_pos)

def _get_vol_rects(game, y_pos):
    # Returns rects for collision detection: minus_rect, plus_rect
    # Text is drawn with midtop=(x, y_pos). So text spans y_pos to y_pos + size.
    # We should align rect to be approx y_pos to y_pos + 30.
    
    # We can actually GET the rect functionality from UI if we wanted, but hardcoding for speed:
    # Font size is MENU_VOL_BUTTON_SIZE (check config, likely 40).
    # Let's vertically center the click box on the text's center ~ y_pos + 20
    
    # Rect: Left/Top, Width, Height
    return pygame.Rect(WIDTH / 2 - 60, y_pos, 30, 40), pygame.Rect(WIDTH / 2 + 40, y_pos, 30, 40)

def _handle_volume_click(game, mx, my):
    changed = False
    
    # Music
    r_mus_m, r_mus_p = _get_vol_rects(game, HEIGHT - MENU_VOL_Y_MUSIC)
    if r_mus_m.collidepoint(mx, my): game.sounds.change_vol_music(-VOLUME_STEP); changed = True
    if r_mus_p.collidepoint(mx, my): game.sounds.change_vol_music(VOLUME_STEP); changed = True
    
    # SFX
    r_sfx_m, r_sfx_p = _get_vol_rects(game, HEIGHT - MENU_VOL_Y_SFX)
    if r_sfx_m.collidepoint(mx, my): game.sounds.change_vol_sfx(-VOLUME_STEP); changed = True
    if r_sfx_p.collidepoint(mx, my): game.sounds.change_vol_sfx(VOLUME_STEP); changed = True
    
    if changed: game.save_data()
    return changed

def show_go_screen(game, ui):
    """
    Display the Game Over screen.
    """
    # Draw Background
    if game.splash_gameover:
        game.canvas.blit(pygame.transform.scale(game.splash_gameover, (WIDTH, HEIGHT)), (0, 0))
    else:
        game.canvas.fill(BGCOLOR)
        
    ui.draw_text(game.canvas, loc("GAME_OVER_TEXT"), MENU_TITLE_SIZE, RED, WIDTH / 2, HEIGHT / 4 + 100)
    ui.draw_text(game.canvas, loc("SCORE_LABEL") + str(game.score), MENU_SUBTITLE_SIZE, WHITE, WIDTH / 2, HEIGHT / 2)
    ui.draw_text(game.canvas, loc("HIGHSCORE_LABEL") + str(game.highscore), MENU_SUBTITLE_SIZE, WHITE, WIDTH / 2, HEIGHT / 2 + 30)
    ui.draw_text(game.canvas, loc("CLICK_TO_RETURN"), MENU_SUBTITLE_SIZE, WHITE, WIDTH / 2, HEIGHT * 3 / 4)
    
    # Draw AutoPlay Overlay in Game Over too
    ui.draw_autoplay_overlay(game.canvas)
    
    game.renderer.render_screen()
    wait_for_key(game)
    
    # After game over, clear session (already cleared by clear_session call on death if implemented)
    game.data_manager.clear_session()
    
    # Return to Main Menu loop via main.py
    # main.py loop calls show_start_screen again.

def show_victory_screen(game, ui):
    """
    Display the Victory screen.
    """
    # Draw Background
    if game.splash_victory:
        game.canvas.blit(pygame.transform.scale(game.splash_victory, (WIDTH, HEIGHT)), (0, 0))
    else:
        game.canvas.fill(BGCOLOR)
        
    ui.draw_text(game.canvas, loc("VICTORY_TEXT"), MENU_TITLE_SIZE, GREEN, WIDTH / 2, HEIGHT / 4)
    ui.draw_text(game.canvas, loc("SCORE_LABEL") + str(game.score), MENU_SUBTITLE_SIZE, WHITE, WIDTH / 2, HEIGHT / 2)
    ui.draw_text(game.canvas, loc("HIGHSCORE_LABEL") + str(game.highscore), MENU_SUBTITLE_SIZE, WHITE, WIDTH / 2, HEIGHT / 2 + 30)
    ui.draw_text(game.canvas, loc("CLICK_TO_RETURN"), MENU_SUBTITLE_SIZE, WHITE, WIDTH / 2, HEIGHT * 3 / 4)
    
    # Draw AutoPlay Overlay
    ui.draw_autoplay_overlay(game.canvas)
    
    game.renderer.render_screen()
    wait_for_key(game)
    
    game.data_manager.clear_session()

def wait_for_key(game):
    """
    Utility loop that waits for any key press or mouse click.
    """
    waiting = True
    while waiting:
        dt = game.clock.tick(FPS) / 1000.0
        
        # Update AutoPlay Timing
        if hasattr(game.input, 'update'):
            game.input.update(dt)
        
        game.input.process_events()
        action = game.input.get_menu_action() # No options here but it consumes events
        
        if action == "SELECT": # Any key or click
             waiting = False
        
        if not game.running: # Check if process_events handled QUIT
             waiting = False

