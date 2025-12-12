from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.fusible_enemy import FusibleEnemy
from src.entities.zombies.tank.rock import TankRock

class TankZombie(FusibleEnemy):
    """
    A heavily armored, slow-moving zombie.
    
    Purpose:
        Tank zombie that absorbs significant damage while slowly
        advancing and throwing heavy projectiles.
    
    Behavior:
        - Moves slowly but has very high health.
        - Throws TankRock projectiles with high damage.
        - Larger sprite and hitbox than standard zombies.
        - Acts as a damage sponge, protecting other enemies.
    
    Dependencies:
        - FusibleEnemy: Provides fusion capability and stat configuration.
        - TankRock: Heavy projectile type used for attacks.
    """
    
    def __init__(self, game, x, y):
        super().__init__(game, x, y)
        self.configure_stats(
            z_type='tank',
            speed=ZOMBIE_TANK_SPEED,
            health=ZOMBIE_TANK_HEALTH,
            damage=ZOMBIE_TANK_DAMAGE,
            score=ZOMBIE_TANK_SCORE,
            glow_color=COLOR_BROWN,
            img=ZOMBIE_TANK_IMG,
            color=ZOMBIE_TANK_COLOR,
            scale=ZOMBIE_TANK_SCALE,
            projectile_class=TankRock,
            attack_rate_mult=1.5  # Slower attack rate
        )

