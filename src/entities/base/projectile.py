import pygame
import os
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.entity import GameEntity

class Projectile(GameEntity):
    """
    Base class for moving damaging objects (Bullets, Spit, Rocks).
    
    Responsibility:
        - Handles linear movement and boundary checks.
        - Stores damage values and visual properties.
        - Uses GameEntity for physics and lifetime.
    """
    def __init__(self, game, x, y, speed, damage, img=None, size=None):
        # Initialize GameEntity (handles pos, vel, groups)
        super().__init__(game, x, y)
        

        self.speed = speed
        self.damage = damage
        self.lifetime = PROJECTILE_DEFAULT_LIFETIME
        self.set_lifetime(self.lifetime)
        
        # Image Handling
        if img:
            # If img is a filename string
            if isinstance(img, str):
                self.image = self.game.assets.get_image(img)
                if size:
                    self.image = pygame.transform.scale(self.image, (size, size))
            # If img is already a Surface
            elif isinstance(img, pygame.Surface):
                self.image = img
        else:
            self.image = pygame.Surface((size or 10, size or 10))
            self.image.fill(YELLOW)
            
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.glow_color = YELLOW
        self.glow_radius = GLOW_RADIUS_SMALL
        self.color = YELLOW 
        
        self.game.debug.log_instantiation(self, f"Img: {img}, Pos: ({x}, {y}), Speed: {speed}") 

    def update(self, dt):
        """
        Update position and handle bounds checking.
        """
        super().update(dt) # Physics + Lifetime Check
        
        # Boundary Check (Despawn)
        if (self.rect.right < 0 or self.rect.left > WIDTH or
            self.rect.bottom < 0 or self.rect.top > HEIGHT):
            self.kill()

    def to_dict(self):
        """Serialize projectile state."""
        # Determine type string based on class
        proj_type = "unknown"
        if "PlayerBullet" in self.__class__.__name__:
            proj_type = "player_bullet"
        elif "Orb" in self.__class__.__name__ or "Spit" in self.__class__.__name__:
            proj_type = "enemy_spit"
        elif "Shard" in self.__class__.__name__:
             proj_type = "enemy_shard"
        elif "Rock" in self.__class__.__name__:
             proj_type = "enemy_rock"
            
        remaining = self.lifetime_timer.duration - (pygame.time.get_ticks() - self.lifetime_timer.start_time)

        return {
            "type": proj_type,
            "x": self.pos.x,
            "y": self.pos.y,
            "vel_x": self.vel.x,
            "vel_y": self.vel.y,
            "damage": self.damage,
            "lifetime": remaining
        }

    @staticmethod
    def from_dict(game, data):
        """Factory to deserialize projectiles."""
        import math
        from src.entities.player.bullet import PlayerBullet
        # Import other projectile types as needed (EnemySpit, etc)
        # Assuming only PlayerBullet is critical for user request ("tiro final")
        # But should support others if possible.
        
        p_type = data.get("type", "unknown")
        x = data.get("x", 0)
        y = data.get("y", 0)
        vx = data.get("vel_x", 0)
        vy = data.get("vel_y", 0)
        damage = data.get("damage", 10)
        lifetime = data.get("lifetime", 1000)
        
        proj = None
        
        if p_type == "player_bullet":
            # Reconstruct angle from velocity
            angle = math.atan2(vy, vx)
            proj = PlayerBullet(game, x, y, angle)
            # Override specifics
            proj.vel = pygame.math.Vector2(vx, vy)
            proj.damage = damage
            proj.set_lifetime(lifetime)
            
        # Add other types here if needed
        
        if proj:
            game.all_sprites.add(proj)
            if p_type == "player_bullet":
                game.bullets.add(proj)
            # else: game.spits.add(proj)
            
        return proj
