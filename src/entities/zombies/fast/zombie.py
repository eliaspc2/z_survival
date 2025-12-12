from src.entities.base.fusible_enemy import FusibleEnemy
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.zombies.fast.shard import PurpleShard

class FastZombie(FusibleEnemy):
    """
    A faster, weaker variant of the zombie.
    
    Purpose:
        High-speed zombie that quickly closes distance to the player,
        trading health for mobility.
    
    Behavior:
        - Moves significantly faster than standard zombies.
        - Fires PurpleShard projectiles at high velocity.
        - Lower health makes it easier to kill but harder to avoid.
    
    Dependencies:
        - FusibleEnemy: Provides fusion capability and stat configuration.
        - PurpleShard: Fast projectile type used for attacks.
    """
    
    def __init__(self, game, x, y):
        super().__init__(game, x, y)
        self.configure_stats(
            z_type='fast',
            speed=ZOMBIE_FAST_SPEED,
            health=ZOMBIE_FAST_HEALTH,
            damage=ZOMBIE_FAST_DAMAGE,
            score=ZOMBIE_FAST_SCORE,
            glow_color=COLOR_PURPLE,
            img=ZOMBIE_FAST_IMG,
            color=ZOMBIE_FAST_COLOR,
            projectile_class=PurpleShard,
            attack_rate_mult=1.0
        )

