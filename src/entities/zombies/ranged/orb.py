import pygame
import random
import math
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.projectile import Projectile

class AcidOrb(Projectile):
    """
    Weaving projectile used by Ranged Zombies.
    
    Purpose:
        Acid projectile that weaves in a sine-wave pattern,
        making it harder for players to dodge.
    
    Behavior:
        - Travels towards target with sinusoidal perpendicular offset.
        - Uses base velocity for direction, adds weave for evasion.
    
    Dependencies:
        - Projectile: Base projectile physics.
    """
    
    def __init__(self, game, x, y, target_x, target_y):
        # Stats from settings
        speed = ZOMBIE_RANGED_PROJ_SPEED * game.spit_speed_mult
        damage = ZOMBIE_RANGED_PROJ_DMG * game.dmg_mult
        size = ZOMBIE_RANGED_PROJ_SIZE
        img = ZOMBIE_RANGED_PROJ_IMG
        
        super().__init__(game, x, y, speed, damage, img=img, size=size)
        
        self.game.debug.log_instantiation(self, f"Owner: RangedZombie, Speed: {speed}")
        
        # Direction
        direction = pygame.math.Vector2(target_x - x, target_y - y)
        if direction.length_squared() > 0:
            direction = direction.normalize()
        self.base_vel = direction * speed
        self.vel = self.base_vel
        self.phase = random.uniform(0, 6.28)
        self.glow_color = GREEN
        
    def update(self, dt):
        # Weaving Logic - safely handle zero vector case
        if self.base_vel.length_squared() > 0:
            perp_vec = pygame.math.Vector2(-self.base_vel.y, self.base_vel.x)
            if perp_vec.length_squared() > 0:
                perp = perp_vec.normalize()
                time_factor = pygame.time.get_ticks() * 0.01
                weave = math.sin(time_factor + self.phase) * 200.0
                self.vel = self.base_vel + (perp * weave)
            
        super().update(dt)
