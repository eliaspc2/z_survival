import pygame
import random
import math
import os
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.entity import GameEntity
from src.utils.timer import Timer
from src.entities.base.explosion import Explosion


class Enemy(GameEntity):
    """
    Base class for all enemy entities.
    
    Purpose:
        Provides the foundational logic for enemies, including movement, health,
        and rendering capabilities.
        
    Responsibility:
        - Physics: Movement and Repulsion (Boids-like separation).
        - AI: Basic player tracking and pathfinding (direct line).
        - Rendering: Handles rotation towards player and sprite scaling.
    
    Behavior:
        - Chases the player constantly.
        - Applies separation force from other enemies to avoid stacking.
        
    Dependencies:
        - GameEntity: Physics and Lifetime.
        - Game: Access to player position for tracking.
        
    Maintenance Notes:
        - Subclasses usually define their own `load_image` or attributes in `__init__`.
    """
    def __init__(self, game, x, y):
        # Initialize GameEntity (Game, Pos, Vel)
        # Pass groups explicitly
        super().__init__(game, x, y, groups=[game.all_sprites, game.zombies])

        
        self.acc = pygame.math.Vector2(0, 0)
        self.last_shot = 0
        self.z_type = 'std'
        self.scale = 1.0
        self.speed = 0  # Must be set by subclasses
        self.glow_radius = ZOMBIE_GLOW_RADIUS
        self.glow_color = GREEN
        
        # Projectile configuration (set by subclasses)
        self.projectile_class = None
        self.attack_rate_mult = 1.0
        
        # Explosion Logic
        t_min, t_max = ZOMBIE_EXPLODE_TIME_MIN, ZOMBIE_EXPLODE_TIME_MAX
        self.explode_timer = Timer(random.randint(t_min, t_max), autostart=True)
        
        # Health attributes
        self.health = 0
        self.max_health = 0
        
        # Image placeholder (set by load_image)
        self.image_orig = None

    def load_image(self, img_file, color, scale=1.0):
        """
        Load and scale the enemy sprite.
        
        Args:
            img_file: Relative path to image (e.g., 'enemies/zombie_standard.png')
            color: Fallback color if image fails to load
            scale: Scale multiplier for sprite size
        """
        self.color = color
        self.scale = scale
        self.sprite_name = img_file
        
        # Use AssetManager to load image (handles caching and errors)
        self.image_orig = self.game.assets.get_image(img_file)
        target_size = int(ZOMBIE_SIZE * self.scale)
        self.image_orig = pygame.transform.scale(self.image_orig, (target_size, target_size))
            
        self.image = self.image_orig
        self.rect = self.image.get_rect()
        self.rect.center = self.pos
        self.hitbox = self.rect.inflate(-10, -10)

    def draw_glow(self, surf, offset=(0, 0)):
         # Basic glow from GameEntity
         super().draw_glow(surf, offset)
         
         # Earthquake visual override
         if hasattr(self, 'earthquake_visual_time'):
              if pygame.time.get_ticks() - self.earthquake_visual_time < GLOW_DURATION_QUAKE:
                   pos = (self.rect.centerx + offset[0], self.rect.centery + offset[1])
                   self.game.ui.draw_glow(surf, pos, RED, GLOW_RADIUS_LARGE)

    def update(self, player_pos, dt):
        """
        Custom update accepting player_pos.
        """
        dist = self.pos.distance_to(player_pos)
        self.update_movement(player_pos, dist, dt)
        
        # Attack Logic 
        attack_range = ATTACK_RANGE_RANGED if self.z_type == 'ranged' else ATTACK_RANGE_MELEE
        if dist < attack_range:
            self.attack(player_pos)
            
        # Update explosion timer first
        self.explode_timer.update(dt)
        
        # Check Explosion
        if self.explode_timer.is_finished():
            self.explode()
            return  # Entity destroyed, skip rest of update
            
        # Visual Warning (Expanding Glow)
        if self.explode_timer.active:
            prog = 1.0 - (self.explode_timer.get_remaining() / self.explode_timer.duration)
            # Expand radius to match explosion area
            target_radius = ZOMBIE_EXPLODE_RADIUS
            base_radius = ZOMBIE_GLOW_RADIUS
            self.glow_radius = int(base_radius + (target_radius - base_radius) * prog)
            # Shift Color (Green -> Red)
            r = int(min(255, 255 * prog * 2))
            g = int(max(0, 255 * (1 - prog * 1.5)))
            self.glow_color = (r, g, 0) 

            
    def update_movement(self, player_pos, dist, dt):
        # Guard against uninitialized speed
        if self.speed == 0:
            return
            
        direction = player_pos - self.pos
        if direction.magnitude() > 0:
            direction = direction.normalize()
            
        # Jitter
        if ZOMBIE_JITTER > 0:
             extra_jitter = 2.0 if self.game.zombie_speed_mult < 1.0 else 1.0
             jitter_val = ZOMBIE_JITTER * extra_jitter
             jitter = pygame.math.Vector2(random.uniform(-jitter_val, jitter_val), random.uniform(-jitter_val, jitter_val))
             direction += jitter
             if direction.magnitude() > 0:
                 direction = direction.normalize()

        self.vel = direction * self.speed * self.game.zombie_speed_mult
        
        # Apply Acceleration (Repulsion for separation)
        self.vel += self.acc
        self.acc *= 0.9 
        if self.acc.length_squared() < 0.1:
            self.acc = pygame.math.Vector2(0, 0)
            
        # Physics Apply
        self.pos += self.vel * dt
        self.rect.center = self.pos
        
        # Rotation
        rel_x, rel_y = player_pos.x - self.rect.centerx, player_pos.y - self.rect.centery
        angle = (180 / math.pi) * -math.atan2(rel_y, rel_x)
        self.image = pygame.transform.rotate(self.image_orig, int(angle))
        self.rect = self.image.get_rect(center=self.rect.center)

    def attack(self, target_pos):
        """
        Base attack implementation using projectiles.
        
        Subclasses should set:
            - self.projectile_class: The projectile class to spawn
            - self.attack_rate_mult: Multiplier for ZOMBIE_SPIT_RATE (default 1.0)
        
        Override spawn_projectile() for custom projectile creation logic.
        """
        if self.projectile_class is None:
            return
            
        now = pygame.time.get_ticks()
        rate = ZOMBIE_SPIT_RATE * self.attack_rate_mult
        
        if now - self.last_shot > rate:
            if len(self.game.spits) < self.game.max_spits * 2:
                self.last_shot = now
                self.spawn_projectile(target_pos)

    def spawn_projectile(self, target_pos):
        """
        Spawn the configured projectile. Override for custom behavior.
        """
        proj = self.projectile_class(
            self.game, 
            self.rect.centerx, 
            self.rect.centery, 
            target_pos.x, 
            target_pos.y
        )
        self.game.all_sprites.add(proj)
        self.game.spits.add(proj)

    def explode(self):
        """
        Trigger self-destruction and explosion.
        """
        Explosion(self.game, self.pos.x, self.pos.y)
        # self.game.sounds.play('explode') 
        self.game.sounds.play('zombie_die') 
        self.kill()


