import pygame
from src.utils.timer import Timer

class GameEntity(pygame.sprite.Sprite):
    """
    Base class for dynamic game objects.
    
    Purpose:
        Serves as the root class for all moving entities in the game, providing simplified
        interface for physics, lifetime management, and visual effects.

    Responsibility:
        - Physics: Manages position ('pos') and velocity ('vel') with linear integration.
        - Lifetime: Handles automatic destruction after a set duration using Timer.
        - Visuals: Provides standardized 'draw_glow' method for emissive effects.
        
    Behavior:
        - Updates position every frame based on velocity.
        - Checks timer expiry every frame to kill the sprite.
        
    Dependencies:
        - pygame.sprite.Sprite: Inherits from Pygame's Sprite class.
        - src.model.utils.timer.Timer: Used for lifetime tracking.
        - Game: Reference to main Game instance for access to groups and UI.
        
    Maintenance Notes:
        - Subclasses must set 'self.image' and 'self.rect' manually or via helper methods.
        - Ensure 'super().__init__' is called to register with sprite groups.
    """
    def __init__(self, game, x, y, groups=None):
        if groups is None:
             groups = game.all_sprites
        super().__init__(groups)
        self.game = game
        self.pos = pygame.math.Vector2(x, y)
        self.vel = pygame.math.Vector2(0, 0)
        
        # Subclasses should override these
        self.image = None 
        self.rect = None
        
        # Components
        self.lifetime_timer = None
        self.glow_color = None
        self.glow_radius = 0
        
    def trigger_visual_feedback(self, amount=None, color=None, shake=0):
        """
        Trigger centralized visual effects (Popups, Shake).
        """
        if amount is not None and color is not None:
            # Need to access feature flags? DamageManager handles flag checks internally.
            # But we need to ensure self.game.ui exists.
            if hasattr(self.game, 'ui'):
                self.game.ui.damage_manager.add(self.rect.centerx, self.rect.top, amount, color)

        if shake > 0:
            if hasattr(self.game, 'camera'):
                 self.game.camera.shake(shake)

    def set_lifetime(self, duration):
        """Enable auto-destruction after duration (ms)."""
        self.lifetime_timer = Timer(duration, autostart=True)

    def apply_physics(self, dt):
        """Standard linear movement."""
        self.pos += self.vel * dt
        if self.rect:
             self.rect.center = self.pos

    def check_lifetime(self):
        """Kill sprite if lifetime expired."""
        if self.lifetime_timer and self.lifetime_timer.is_finished():
            self.on_expire()
            self.kill()

    def on_expire(self):
        """Hook for expiration logic (e.g. missed shots). Override in subclasses."""
        pass

    def draw_glow(self, surf, offset=(0, 0)):
        """Render glow if configured."""
        if self.glow_color:
            # Apply offset to position
            pos = (self.rect.centerx + offset[0], self.rect.centery + offset[1])
            self.game.ui.draw_glow(surf, pos, self.glow_color, self.glow_radius)

    def update(self, dt):
        """Default update loop."""
        self.apply_physics(dt)
        self.check_lifetime()
