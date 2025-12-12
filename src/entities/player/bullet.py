import pygame
import math
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.projectile import Projectile

class PlayerBullet(Projectile):
    def __init__(self, game, x, y, angle, auto=False):
        super().__init__(game, x, y, BULLET_SPEED, BULLET_DAMAGE, img=PLAYER_BULLET_IMG, size=BULLET_SIZE)
        
        self.auto = auto # Track if this bullet was fired automatically

        # Velocity
        self.vel = pygame.math.Vector2(math.cos(angle), math.sin(angle)) * self.speed
        
        # Rotation Correction (Sprite is Up-Right / -45 deg)
        rot_angle = -45 - math.degrees(angle)
        self.image = pygame.transform.rotate(self.image, rot_angle)
        self.rect = self.image.get_rect(center=(x, y))
        self.mask = pygame.mask.from_surface(self.image)
        
        self.glow_color = CYAN
        
        # Set dynamic lifetime based on difficulty
        life_mult = getattr(self.game, 'bullet_life_mult', 1.0)
        self.set_lifetime(BULLET_LIFETIME * life_mult)
        
    def update(self, dt):
        super().update(dt)

    def on_expire(self):
        """
        Penalty for missing a shot:
        - Deduct 1 point
        - Show visual feedback ("-1", fizzle)
        - EXCEPTION: No penalty if fired automatically (auto=True)
        """
        if self.auto:
             self.game.particles.create_fizzle(self.rect.centerx, self.rect.centery)
             return

        # Deduct Score
        self.game.score = max(0, self.game.score - 1)
        
        # Visuals
        self.game.ui.add_floating_text("-1", self.rect.centerx, self.rect.centery, color=RED)
        self.game.particles.create_fizzle(self.rect.centerx, self.rect.centery)
