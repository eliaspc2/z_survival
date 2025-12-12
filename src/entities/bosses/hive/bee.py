import pygame
import math
import random
import os
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.enemy import Enemy

class Bee(Enemy):
    """
    Minion unit spawned by the Hive Boss.
    
    Stats:
        - Very Fast, Very Low HP.
        - Small size.
    
    Behavior:
        - Swarms the player directly.
        - No ranged attacks, purely melee.
    """
    def __init__(self, game, x, y):
        super().__init__(game, x, y) 
        self.z_type = 'bee' # Explicit type
        
        # Bee Stats
        self.speed = BEE_SPEED
        self.health = BEE_HEALTH
        self.max_health = BEE_HEALTH
        self.damage = BEE_DAMAGE
        self.score_value = BEE_SCORE
        self.glow_color = YELLOW
        self.color = YELLOW
        self.scale = BEE_SCALE
        # self.rect initialized later after image load
        
        # Random Initial Velocity
        vx = random.uniform(-1, 1)
        vy = random.uniform(-1, 1)
        self.vel = pygame.math.Vector2(vx, vy)
        if self.vel.length_squared() > 0:
            self.vel = self.vel.normalize() * self.speed
        else:
            self.vel = pygame.math.Vector2(1, 0) * self.speed
            
        self.spawn_time = pygame.time.get_ticks()
        
        # Override Image
        # Override Image
        target_size = int(ZOMBIE_SIZE * self.scale)
        self.image_orig = self.game.assets.get_image("enemies/boss_hive_bee.png")
        self.image_orig = pygame.transform.scale(self.image_orig, (target_size, target_size))
             
        self.image = self.image_orig
        self.rect = self.image.get_rect(center=(x, y)) # Move this here, AFTER image is guaranteed

    def update(self, player_pos, dt):
        # Behavior: Random Wander <-> Aggro if Close
        
        # Check Distance
        dist_vec = player_pos - self.pos
        dist = dist_vec.length()
        
        if dist < BEE_AGGRO_RANGE:
            # Aggro: Chase Player
            if dist > 0:
                 self.vel = dist_vec.normalize() * self.speed
        
        # Move
        self.pos += self.vel * dt
        
        # Screen Boundaries (Bounce)
        if self.pos.x <= 0:
            self.pos.x = 0
            self.vel.x *= -1
        elif self.pos.x >= WIDTH:
            self.pos.x = WIDTH
            self.vel.x *= -1
            
        if self.pos.y <= 0:
            self.pos.y = 0
            self.vel.y *= -1
        elif self.pos.y >= HEIGHT:
            self.pos.y = HEIGHT
            self.vel.y *= -1
            
        self.rect.center = self.pos
        
        # Rotate to face movement
        target_angle = math.degrees(math.atan2(self.vel.y, self.vel.x))
        rot_angle = BEE_ROTATION_OFFSET - target_angle
        self.image = pygame.transform.rotate(self.image_orig, rot_angle)
        self.rect = self.image.get_rect(center=self.rect.center)
