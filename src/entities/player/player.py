import pygame
import math
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.localization import loc
from src.settings.debug import DEBUG_AUTOPLAY_MODE

class Player(pygame.sprite.Sprite):
    """
    Represents the user-controlled character (Hero).
    
    Responsibility:
        - Handles user input for movement and abilities (Dash, Pulse).
        - Manages health, invulnerability frames, and status.
        - Renders player sprite and rotation.
        
    Behavior:
        - Controlled via WASD/Arrows.
        - Rotates to face the mouse cursor.
        - Confined within screen bounds.
    """
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.image_orig = self.game.assets.get_image(PLAYER_IMG)
        self.image_orig = pygame.transform.scale(self.image_orig, (PLAYER_SIZE, PLAYER_SIZE))
        
        self.image = self.image_orig.copy()
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.hit_rect = self.rect.copy()

        self.vel = pygame.math.Vector2(0, 0)
        self.pos = pygame.math.Vector2(x, y)
        self.rot = 0
        self.health = PLAYER_HEALTH
        self.max_health = PLAYER_HEALTH
        self.last_shot = 0
        self.last_hit = 0 # Time of last hit taken
        self.invulnerable_duration = PLAYER_INVULNERABILITY 
        
        # Abilities
        self.last_dash = 0
        self.dash_cooldown = PLAYER_DASH_CD
        self.last_pulse = 0
        self.pulse_cooldown = PLAYER_PULSE_CD
        
        # Buffs
        self.shield_active = False
        self.shield_end_time = 0
        self.rapid_fire_active = False
        self.rapid_fire_end_time = 0
        self.last_auto_shot = 0
        self.rapid_fire_rate = RAPID_FIRE_RATE
        self.using_mouse = True
        self.target_pos = None # For Click-to-Move logic

    def dash(self):
        """
        Perform dash ability: Teleport to a safe location.
        Scans for a destination free of enemies.
        """
        now = pygame.time.get_ticks()
        if now - self.last_dash > self.dash_cooldown:
             # 1. Determine Base Direction
             if self.vel.magnitude() > 0:
                 base_dir = self.vel.normalize()
             else:
                 # Mouse / Reticle fallback
                 mx, my = self.game.input.get_aim_position() # Use Provider!
                 # Convert Screen -> World not needed if input provider returns Aim Pos?
                 # Actually input.get_aim_position returns Screen Coords usually?
                 # Let's trust internal state if available or calc from rect.
                 center = pygame.math.Vector2(self.rect.center)
                 # We need world coords for mouse?
                 # get_mouse_pos is screen.
                 # Let's use get_rotation_direction logic or simplified:
                 mx, my = self.game.input.get_aim_position() # Screen
                 # But we need world direction. 
                 # Player is drawn at ScreenPos.
                 offset = self.game.camera.get_offset()
                 screen_pos = center + offset
                 target_screen = pygame.math.Vector2(mx, my)
                 diff = target_screen - screen_pos
                 if diff.magnitude() > 0:
                     base_dir = diff.normalize()
                 else:
                     base_dir = pygame.math.Vector2(1, 0)

             # 2. Find Safe Spot
             # Try angles: 0, +30, -30, +60, -60
             # Try distances: Max, 0.75x, 0.5x
             
             safe_pos = None
             test_angles = [0, 30, -30, 60, -60]
             dist = PLAYER_DASH_DIST
             
             for angle in test_angles:
                 # Rotate base_dir
                 rot_dir = base_dir.rotate(angle)
                 target = self.pos + rot_dir * dist
                 
                 # Bounds Check
                 if not (0 <= target.x <= WIDTH and TOP_BAR_HEIGHT <= target.y <= HEIGHT - FOOTER_HEIGHT):
                     continue
                     
                 # Enemy Check
                 safe = True
                 # Optimization: Only check nearby zombies?
                 # Global check is okay for < 100 entities.
                 player_radius = PLAYER_SIZE 
                 if self.game.zombies:
                     for z in self.game.zombies:
                         # Simple circle collision
                         z_dist = target.distance_to(z.pos)
                         if z_dist < (player_radius + z.rect.width/2 + 20): # Buffer
                             safe = False
                             break
                 
                 if safe:
                     safe_pos = target
                     break
            
             # Fallback: If no safe spot, just push through (Telefrag safety)
             if not safe_pos:
                 safe_pos = self.pos + base_dir * dist
                 # Clamp
                 safe_pos.x = max(0, min(WIDTH, safe_pos.x))
                 safe_pos.y = max(TOP_BAR_HEIGHT, min(HEIGHT - FOOTER_HEIGHT, safe_pos.y))
                 # Apply Knockback to enemies at arrival?
                 self.pulse() # Auto-trigger pulse effect purely visual/knockback? 
                 # No, that consumes Cooldown. Let's manually push.
                 if self.game.zombies:
                      for z in self.game.zombies:
                           if safe_pos.distance_to(z.pos) < 100:
                               push = z.pos - safe_pos
                               if push.length() > 0:
                                   z.pos += push.normalize() * 100
                                   z.rect.center = z.pos

             # Execute
             self.game.sounds.play('dash')
             self.game.particles.create_dash_trail(self)
             
             self.pos = safe_pos
             self.rect.center = self.pos
             self.last_dash = now
             self.trigger_visual_feedback(shake=5)

    def pulse(self):
        """Perform pulse ability: Push and damage nearby enemies."""
        now = pygame.time.get_ticks()
        if now - self.last_pulse > self.pulse_cooldown:
             # FX
             self.game.sounds.play('pulse')
             self.game.particles.create_pulse_wave(self.pos.x, self.pos.y)

             # Push enemies
             for enemy in self.game.zombies:
                 dist = self.pos.distance_to(enemy.pos)
                 if dist < PLAYER_PULSE_RADIUS: # Pulse radius
                     push_vec = enemy.pos - self.pos
                     if push_vec.magnitude() > 0:
                         push_vec = push_vec.normalize()
                     
                     enemy.pos += push_vec * PLAYER_PULSE_PUSH 
                     enemy.rect.center = enemy.pos
                     enemy.health -= PLAYER_PULSE_DAMAGE
                     if enemy.health <= 0:
                         enemy.kill()
                         self.game.score += enemy.score_value
             
             self.last_pulse = now

    def activate_shield(self, duration):
        self.shield_active = True
        self.shield_end_time = pygame.time.get_ticks() + duration
        
    def activate_rapid_fire(self, duration):
        self.rapid_fire_active = True
        self.rapid_fire_end_time = pygame.time.get_ticks() + duration

    def take_damage(self, amount):
        """
        Apply damage to player, respecting God Mode and Invulnerability.
        Returns True if damage was taken, False otherwise.
        """
        if getattr(self.game, 'god_mode', False):
                msg = loc("MSG_GODMODE_BLOCKED").format(amount)
                self.game.logger.add(msg)
                return False

        now = pygame.time.get_ticks()
        if now - self.last_hit < self.invulnerable_duration:
                return False

        self.health -= amount
        self.last_hit = now
        
        # Audio / Visuals
        self.game.sounds.play('player_hurt')
        self.game.particles.create_blood_splatter(self.rect.centerx, self.rect.centery, RED)
        
        msg = loc("MSG_PLAYER_TOOK_DAMAGE").format(amount, int(self.health))
        self.game.logger.add(msg)
        
        if self.health <= 0:
                self.game.playing = False
                self.game.data_manager.update_stats(deaths=1)
                self.game.data_manager.clear_session()
                self.game.logger.add(loc("MSG_PLAYER_DIED"))
                self.game.sounds.play('gameover')
                
        return True

    def trigger_visual_feedback(self, amount=None, color=None, shake=0):
        """
        Trigger centralized visual effects (Popups, Shake).
        """
        if amount is not None and color is not None:
             self.game.ui.damage_manager.add(self.rect.centerx, self.rect.top, amount, color)
        if shake > 0:
             self.game.camera.shake(shake)

    def draw_glow(self, surf, offset=(0, 0)):
        """Render the player's glow effect."""
        color = CYAN
        if self.shield_active: color = (50, 50, 255) # Blue
        elif self.rapid_fire_active: color = (255, 255, 0) # Yellow
        pos = (self.rect.centerx + offset[0], self.rect.centery + offset[1])
        self.game.ui.draw_glow(surf, pos, color, PLAYER_GLOW_RADIUS)

    def update_movement(self, dt):
        """Apply velocity to position and constrain to screen."""
        # Framerate independent movement using dt
        self.pos += self.vel * dt
        
        # Keep within screen (playable area)
        if self.pos.x < 0: self.pos.x = 0
        if self.pos.x > WIDTH: self.pos.x = WIDTH
        
        # Restrict Y to areas outside Header and Footer
        if self.pos.y < TOP_BAR_HEIGHT + PLAYER_SIZE/2:
                self.pos.y = TOP_BAR_HEIGHT + PLAYER_SIZE/2
        if self.pos.y > HEIGHT - FOOTER_HEIGHT - PLAYER_SIZE/2:
                self.pos.y = HEIGHT - FOOTER_HEIGHT - PLAYER_SIZE/2

        self.rect.center = self.pos

    def update(self, dt):
        # Buff Timers
        now = pygame.time.get_ticks()
        if self.shield_active and now > self.shield_end_time:
             self.shield_active = False
        if self.rapid_fire_active and now > self.rapid_fire_end_time:
             self.rapid_fire_active = False

        # 1. Movement
        move_vec = self.game.input.get_movement_vector()
        # Apply speed using vector
        self.vel = move_vec * PLAYER_SPEED
        # Click-to-move logic handled inside HumanInputController which returns vector
        
        # 2. Rotation
        if self.game.input.get_aim_data_is_mouse():
             self.using_mouse = True
             mx, my = self.game.input.get_aim_position()
             # Convert Player World -> Screen
             offset = self.game.camera.get_offset()
             screen_px = self.rect.centerx + offset.x
             screen_py = self.rect.centery + offset.y
             dx = mx - screen_px
             dy = my - screen_py
             self.rot = (math.degrees(math.atan2(dy, dx))) % 360
        else:
             # Keyboard manual rotation
             self.using_mouse = False
             d_rot = self.game.input.get_rotation_direction()
             if d_rot != 0:
                 self.rot = (self.rot + d_rot * PLAYER_ROT_SPEED * dt) % 360

        # 3. Apply Physics
        self.update_movement(dt)
