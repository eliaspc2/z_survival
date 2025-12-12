from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.directional_projectile import DirectionalProjectile

class PurpleShard(DirectionalProjectile):
    """
    Fast, low-damage projectile used by Fast Zombies.
    
    Purpose:
        Purple-tinted shard projectile with high speed.
    
    Behavior:
        - Travels in straight line towards target.
        - Faster than standard projectiles but deals less damage.
    
    Dependencies:
        - DirectionalProjectile: Handles direction, rotation, and movement.
    """
    
    def __init__(self, game, x, y, target_x, target_y):
        super().__init__(
            game=game,
            x=x, y=y,
            target_x=target_x, target_y=target_y,
            speed=ZOMBIE_FAST_PROJ_SPEED,
            damage=ZOMBIE_FAST_PROJ_DMG * game.dmg_mult,
            img=ZOMBIE_FAST_PROJ_IMG,
            size=ZOMBIE_FAST_PROJ_SIZE,
            glow_color=COLOR_PURPLE,
            owner_name="FastZombie"
        )

