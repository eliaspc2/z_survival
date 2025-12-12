import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.enemy import Enemy

class FusibleEnemy(Enemy):
    """
    Subclass for enemies that can fuse with others (Standard, Fast, etc).
    
    Purpose:
        Enables the 'Fusion' mechanic where enemies merge to become stronger.
        
    Responsibility:
        - Tracking: Keeps track of `last_fusion` time.
        - Action: Implements `grow()` to increase stats upon fusion.
        
    Behavior:
        - When colliding with another FusibleEnemy (handled by CollisionManager),
          one is consumed and the other grows.
          
    Dependencies:
        - CollisionManager: Triggers the `grow()` method externally.
        
    Maintenance Notes:
        - BOSSES (Goliath, Hive) MUST NOT inherit from this class.
    """
    def __init__(self, game, x, y):
        super().__init__(game, x, y)
        self.last_fusion = 0
    
    def configure_stats(self, z_type, speed, health, damage, score, glow_color, 
                        img, color, scale=1.0, projectile_class=None, attack_rate_mult=1.0):
        """
        Configure standard zombie attributes.
        
        This helper method reduces code duplication in zombie subclass __init__ methods
        by consolidating the common stat initialization pattern.
        
        Args:
            z_type: Zombie type identifier ('std', 'fast', 'tank', 'ranged').
            speed: Movement speed.
            health: Base health (multiplied by game.hp_mult).
            damage: Base damage (multiplied by game.dmg_mult).
            score: Score value when killed.
            glow_color: Color for glow effect.
            img: Image filename.
            color: Fallback color if image fails.
            scale: Sprite scale factor (default 1.0).
            projectile_class: Projectile class for attacks (optional).
            attack_rate_mult: Attack rate multiplier (default 1.0).
        """
        self.z_type = z_type
        self.speed = speed
        self.health = health * self.game.hp_mult
        self.max_health = self.health
        self.damage = damage * self.game.dmg_mult
        self.score_value = score
        self.glow_color = glow_color
        self.projectile_class = projectile_class
        self.attack_rate_mult = attack_rate_mult
        self.load_image(img, color, scale)
        
    def grow(self, other_health):
        """Consume another zombie."""
        self.health += other_health
        self.max_health += other_health
        self.damage = int(self.damage * ZOMBIE_GROWTH_DAMAGE_MULT) 
        self.scale += ZOMBIE_GROWTH_SCALE
        self.score_value += ZOMBIE_FUSION_SCORE
        self.last_fusion = pygame.time.get_ticks()
        
        # Refresh visual scale
        # We need to reload/rescale the image because image_orig is fixed size
        if hasattr(self, 'sprite_name') and self.sprite_name:
             self.load_image(self.sprite_name, self.color, self.scale)
             
        self.game.particles.create_blood_splatter(self.rect.centerx, self.rect.centery, self.color)
