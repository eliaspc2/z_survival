import pygame
import math
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.projectile import Projectile

class DirectionalProjectile(Projectile):
    """
    Base class for projectiles that travel in a straight line towards a target.
    
    Purpose:
        Consolidates the common initialization logic shared by all directed projectiles
        (BloodShot, PurpleShard, TankRock), reducing code duplication.
    
    Responsibility:
        - Direction Calculation: Computes normalized direction vector from spawn to target.
        - Velocity Assignment: Sets velocity based on direction and speed.
        - Sprite Rotation: Rotates the projectile image to face the travel direction.
        - Collision Mask: Creates pixel-perfect collision mask from rotated sprite.
        - Debug Logging: Logs instantiation with owner information.
    
    Behavior:
        - Travels in a straight line at constant speed.
        - Automatically rotates sprite to match movement direction.
        - Inherits lifetime and boundary checks from Projectile.
    
    Dependencies:
        - Projectile: Base projectile physics and lifetime management.
        - DebugManager: For instantiation logging.
    
    Maintenance Notes:
        - Subclasses only need to specify stats (speed, damage, image, glow_color).
        - Override update() for special movement patterns (e.g., weaving).
        - rotation_offset compensates for sprite orientation (default -45 for diagonal sprites).
    """
    
    def __init__(self, game, x, y, target_x, target_y, speed, damage, img, size, 
                 glow_color, owner_name, rotation_offset=-45):
        """
        Initialize a directional projectile.
        
        Args:
            game: Main game instance.
            x, y: Spawn position.
            target_x, target_y: Target position for direction calculation.
            speed: Movement speed in pixels per second.
            damage: Damage dealt on hit.
            img: Image filename or Surface.
            size: Sprite size in pixels.
            glow_color: Color tuple for glow effect.
            owner_name: Name of spawning entity (for debug logging).
            rotation_offset: Angle offset to correct sprite orientation (default -45).
        """
        super().__init__(game, x, y, speed, damage, img=img, size=size)
        
        # Debug logging with owner info
        self.game.debug.log_instantiation(self, f"Owner: {owner_name}, Speed: {speed}")
        
        # Calculate direction to target
        direction = pygame.math.Vector2(target_x - x, target_y - y)
        angle = 0
        if direction.length_squared() > 0:
            direction = direction.normalize()
            angle = math.degrees(math.atan2(direction.y, direction.x))
        
        # Set velocity
        self.vel = direction * speed
        
        # Apply rotation correction for sprite orientation
        rot_angle = rotation_offset - angle
        self.image = pygame.transform.rotate(self.image, rot_angle)
        self.rect = self.image.get_rect(center=(x, y))
        
        # Create collision mask from rotated sprite
        self.mask = pygame.mask.from_surface(self.image)
        
        # Set glow color
        self.glow_color = glow_color
