import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.localization import loc

def handle_input(player):
    """
    Process keyboard/mouse input for movement and rotation.
    Operates on Player instance.
    Skips input when DEBUG_AUTOPLAY_MODE is active.
    """
    from src.settings.debug import DEBUG_AUTOPLAY_MODE, INVERT_MOUSE_BUTTONS
    
    # Skip keyboard/mouse input when AutoPlay is controlling
    if DEBUG_AUTOPLAY_MODE:
        return
    
    player.vel = pygame.math.Vector2(0, 0)
    keys = pygame.key.get_pressed()
    
    # Manual Input Logic
    manual_input = False
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player.vel.x = -PLAYER_SPEED
        manual_input = True
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player.vel.x = PLAYER_SPEED
        manual_input = True
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        player.vel.y = -PLAYER_SPEED
        manual_input = True
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        player.vel.y = PLAYER_SPEED
        manual_input = True
        
    if manual_input:
        player.target_pos = None # Manual override cancels auto-move
        if player.vel.magnitude() != 0:
            player.vel = player.vel.normalize() * PLAYER_SPEED
            
    # Click-to-Move
    mouse_buttons = pygame.mouse.get_pressed()
    
    # Determine which button is "Move" based on settings
    move_btn_idx = 2 # Default Right Click
    if INVERT_MOUSE_BUTTONS:
        move_btn_idx = 0 # Left Click if Inverted
        
    if mouse_buttons[move_btn_idx]: # Move Button being held or clicked
        player.target_pos = pygame.math.Vector2(player.game.get_mouse_pos())
        
    # Process Click-to-Move if active and no manual override
    if player.target_pos and not manual_input:
        direction = player.target_pos - player.pos
        dist = direction.magnitude()
        if dist < 5: # Reached target (tolerance)
            player.target_pos = None
            player.vel = pygame.math.Vector2(0, 0)
        else:
            player.vel = direction.normalize() * PLAYER_SPEED

    # Rotation Controls
    if keys[pygame.K_COMMA]:
            player.rot -= PLAYER_ROT_SPEED * player.game.dt
            player.using_mouse = False
    if keys[pygame.K_PERIOD]:
            player.rot += PLAYER_ROT_SPEED * player.game.dt
            player.using_mouse = False

def update_movement(player, dt):
    """
    Apply velocity to position and constrain to screen.
    """
    # Framerate independent movement using dt
    player.pos += player.vel * dt
    
    # Keep within screen (playable area)
    if player.pos.x < 0: player.pos.x = 0
    if player.pos.x > WIDTH: player.pos.x = WIDTH
    
    # Restrict Y to areas outside Header and Footer
    if player.pos.y < TOP_BAR_HEIGHT + PLAYER_SIZE/2:
            player.pos.y = TOP_BAR_HEIGHT + PLAYER_SIZE/2
    if player.pos.y > HEIGHT - FOOTER_HEIGHT - PLAYER_SIZE/2:
            player.pos.y = HEIGHT - FOOTER_HEIGHT - PLAYER_SIZE/2

    player.rect.center = player.pos

def apply_damage(player, amount):
    """
    Apply damage to player, respecting God Mode and Invulnerability.
    Returns True if damage was taken, False otherwise.
    """
    if getattr(player.game, 'god_mode', False):
            msg = loc("MSG_GODMODE_BLOCKED").format(amount)
            player.game.logger.add(msg)
            if getattr(player.game, 'debug_mode', False):
                print(f"[DEBUG] [Player] {msg} | PlayerPos: ({int(player.pos.x)}, {int(player.pos.y)})")
            return False

    now = pygame.time.get_ticks()
    if now - player.last_hit < player.invulnerable_duration:
            return False

    player.health -= amount
    player.last_hit = now
    
    # Audio / Visuals
    player.game.sounds.play('player_hurt')
    player.game.particles.create_blood_splatter(player.rect.centerx, player.rect.centery, RED)
    msg = loc("MSG_PLAYER_TOOK_DAMAGE").format(amount, int(player.health))
    player.game.logger.add(msg)
    if getattr(player.game, 'debug_mode', False):
        print(f"[DEBUG] [Player] {msg} | PlayerPos: ({int(player.pos.x)}, {int(player.pos.y)})")
        
    if player.health <= 0:
            player.game.playing = False
            player.game.data_manager.update_stats(deaths=1)
            player.game.data_manager.clear_session()
            player.game.logger.add(loc("MSG_PLAYER_DIED"))
            player.game.sounds.play('gameover')
            
    return True

def draw_glow(player, surf, offset=(0, 0)):
    """Render the player's glow effect."""
    color = CYAN
    if player.shield_active: color = (50, 50, 255) # Blue
    elif player.rapid_fire_active: color = (255, 255, 0) # Yellow
    pos = (player.rect.centerx + offset[0], player.rect.centery + offset[1])
    player.game.ui.draw_glow(surf, pos, color, PLAYER_GLOW_RADIUS)
