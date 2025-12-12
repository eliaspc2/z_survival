from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.directional_projectile import DirectionalProjectile

class TankRock(DirectionalProjectile):
    """
    Heavy projectile used by Tank Zombies.
    
    Purpose:
        Large brown rock projectile with high damage but slow speed.
    
    Behavior:
        - Travels in straight line towards target.
        - Larger glow radius than standard projectiles.
        - No rotation applied (rocks don't need directional sprites).
    
    Dependencies:
        - DirectionalProjectile: Handles direction and movement.
    """
    
    def __init__(self, game, x, y, target_x, target_y):
        super().__init__(
            game=game,
            x=x, y=y,
            target_x=target_x, target_y=target_y,
            speed=ZOMBIE_TANK_PROJ_SPEED,
            damage=ZOMBIE_TANK_PROJ_DMG * game.dmg_mult,
            img=ZOMBIE_TANK_PROJ_IMG,
            size=ZOMBIE_TANK_PROJ_SIZE,
            glow_color=COLOR_BROWN,
            owner_name="TankZombie",
            rotation_offset=0  # Rocks don't need rotation
        )
        # Larger glow for heavy projectile
        self.glow_radius = GLOW_RADIUS_MEDIUM

