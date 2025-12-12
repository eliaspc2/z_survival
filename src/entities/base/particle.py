import pygame
import random
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.entity import GameEntity

class Particle(GameEntity):
    """
    A temporary visual effect sprite.
    
    Purpose:
        Adds "juice" and feedback to the game (blood splatter, explosions, sparks).
        
    Responsibility:
        - Movement: Drifts with random velocity.
        - Visuals: Shrinks over time (size decay).
        - Lifetime: Automatically kills itself after duration.
        
    Behavior:
        - Created with initial velocity and color.
        - On update, moves and reduces size. If size <= 0, it dies.
        
    Dependencies:
        - GameEntity: Handles physics update loop.
        
    Maintenance Notes:
        - Generally instantiated via `ParticleManager`, not directly.
        - Low performance impact individually, but count should be managed.
    """
    def __init__(self, game, x, y, color, speed, lifetime, size_decay=True):
        super().__init__(game, x, y, groups=[]) # Groups handled by manager usually, but GameEntity handles all_sprites?
        # ParticleManager adds to self.particles AND game.all_sprites.
        # GameEntity adds to game.all_sprites.
        # Avoid double adding? Group.add is idempotent.
        
        self.color = color
        self.speed = speed
        self.set_lifetime(lifetime)
        self.spawn_time = pygame.time.get_ticks() # Still needed for decay calculation
        self.size_decay = size_decay
        self.original_size = random.randint(4, 8)
        self.image = pygame.Surface((self.original_size, self.original_size))
        self.image.fill(self.color)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.vel = pygame.math.Vector2(random.uniform(-1, 1), random.uniform(-1, 1)).normalize() * speed
        
    def update(self, dt):
        super().update(dt) # Physics + Lifetime
        
        # Decay size
        if self.size_decay:
            # We can use self.lifetime_timer.elapsed() if we exposed it, or just recalc
            age = pygame.time.get_ticks() - self.spawn_time
            if self.lifetime_timer:
                 # Check div by zero
                 if self.lifetime_timer.duration > 0:
                      remaining = 1.0 - (age / self.lifetime_timer.duration)
                      new_size = int(self.original_size * remaining)
                      if new_size <= 0:
                          self.kill()
                      else:
                          if new_size != self.rect.width:
                              self.image = pygame.transform.scale(self.image, (new_size, new_size))
                              self.rect = self.image.get_rect(center=self.rect.center)
