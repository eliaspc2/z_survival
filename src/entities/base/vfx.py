import pygame
from src.entities.base.entity import GameEntity
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *

class GhostSprite(GameEntity):
    """
    A static visual afterimage that fades out over time.
    Used for the Dash trail effect.
    """
    def __init__(self, game, x, y, image, duration=300, start_alpha=150):
        super().__init__(game, x, y, groups=[game.all_sprites])
        self.image = image.copy() # Make a copy to modify alpha safe
        self.rect = self.image.get_rect(center=(x, y))
        
        # User Logic: Fade out explicitly
        self.alpha_val = float(start_alpha)
        # Calculate fade speed to match approximately duration
        # If we want to fade 'start_alpha' to 0 in 'duration' ms:
        # speed (alpha per sec) = start_alpha / (duration / 1000)
        self.fade_speed = self.alpha_val / (duration / 1000.0)
        
        self.image.set_alpha(int(self.alpha_val))
        
    def update(self, dt):
        # Move? No, ghost is static.
        
        # Fade Logic
        self.alpha_val -= self.fade_speed * dt
        
        if self.alpha_val <= 0:
            self.kill()
        else:
            self.image.set_alpha(int(self.alpha_val))

class PulseWave(GameEntity):
    """
    An expanding energy wave.
    """
    def __init__(self, game, x, y, max_radius=PLAYER_PULSE_RADIUS, speed=400, color=PULSE_WAVE_COLOR, width=0):
        super().__init__(game, x, y, groups=[game.all_sprites])
        self.color = color
        self.max_radius = max_radius
        self.current_radius = 10
        
        # Duration setup (+500ms requested)
        base_duration = (max_radius / speed) * 1000
        duration = base_duration + 500 
        
        self.expansion_speed = max_radius / (duration / 1000.0)
        
        # We handle lifetime manually to sync with alpha
        self.alpha_val = 200.0 # Start visible
        # Fade out essentially over the duration? 
        # Or stay visible then fade?
        # User wants "Explosion" style: Expands and Fades.
        # Let's fade constantly but slowly? Or fade at end?
        # Let's fade constantly properly to avoid sudden pop.
        self.fade_speed = 200.0 / (duration / 1000.0)
        
        # Create a surface large enough
        size = int(max_radius * 2) + 10
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
        self.center_offset = (size // 2, size // 2)

    def update(self, dt):
        # Expand
        if self.current_radius < self.max_radius:
            self.current_radius += self.expansion_speed * dt
            
        # Draw - MATCHING EXPLOSION STYLE
        self.image.fill((0, 0, 0, 0)) # Clear
        
        # Fade Alpha
        self.alpha_val -= self.fade_speed * dt
        if self.alpha_val <= 0:
            self.kill()
            return
            
        alpha_int = int(self.alpha_val)
        
        if self.current_radius > 0:
            int_radius = int(self.current_radius)
            # 1. Filled Main Circle (Semi-transparent)
            pygame.draw.circle(self.image, (*self.color, alpha_int), self.center_offset, int_radius)
            
            # 2. Border (White/Bright)
            border_alpha = int(alpha_int * 0.8)
            pygame.draw.circle(self.image, (255, 255, 255, border_alpha), self.center_offset, int_radius, 3)
