import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *

def dash(player):
    """
    Perform dash ability: Short teleport in movement or mouse direction.
    """
    if player.vel.magnitude() > 0:
        direction = player.vel.normalize()
    else:
        # If stopped, dash to mouse
        mouse_x, mouse_y = player.game.get_mouse_pos()
        dx = mouse_x - player.rect.centerx
        dy = mouse_y - player.rect.centery
        vec = pygame.math.Vector2(dx, dy)
        if vec.magnitude() > 0:
             direction = vec.normalize()
        else:
             direction = pygame.math.Vector2(1, 0) # Default if exactly on top
    
    # FX
    player.game.sounds.play('dash')
    player.game.particles.create_dash_trail(player)
    
    player.pos += direction * PLAYER_DASH_DIST 

def pulse(player):
    """
    Perform pulse ability: Push and damage nearby enemies.
    """
    # FX
    player.game.sounds.play('pulse')
    player.game.particles.create_pulse_wave(player.pos.x, player.pos.y)

    # Push enemies
    for enemy in player.game.zombies:
        dist = player.pos.distance_to(enemy.pos)
        if dist < PLAYER_PULSE_RADIUS: # Pulse radius
            push_vec = enemy.pos - player.pos
            if push_vec.magnitude() > 0:
                push_vec = push_vec.normalize()
            
            enemy.pos += push_vec * PLAYER_PULSE_PUSH 
            enemy.rect.center = enemy.pos
            enemy.health -= PLAYER_PULSE_DAMAGE
            if enemy.health <= 0:
                enemy.kill()
                player.game.score += enemy.score_value

def activate_shield(player, duration):
    player.shield_active = True
    player.shield_end_time = pygame.time.get_ticks() + duration

def activate_rapid_fire(player, duration):
    player.rapid_fire_active = True
    player.rapid_fire_end_time = pygame.time.get_ticks() + duration
