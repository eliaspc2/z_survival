from src.entities.base.fusible_enemy import FusibleEnemy
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.zombies.standard.blood_shot import BloodShot

class StandardZombie(FusibleEnemy):
    """
    The basic enemy unit.
    
    Purpose:
        Standard zombie type with balanced stats that serves as the baseline
        for comparing other zombie types.
    
    Behavior:
        - Chases player at moderate speed.
        - Periodically fires BloodShot projectiles.
        - Can fuse with other zombies to grow stronger.
    
    Dependencies:
        - FusibleEnemy: Provides fusion capability and stat configuration.
        - BloodShot: Projectile type used for ranged attacks.
    """
    
    def __init__(self, game, x, y):
        super().__init__(game, x, y)
        self.configure_stats(
            z_type='std',
            speed=ZOMBIE_STD_SPEED,
            health=ZOMBIE_STD_HEALTH,
            damage=ZOMBIE_STD_DAMAGE,
            score=ZOMBIE_STD_SCORE,
            glow_color=RED,
            img=ZOMBIE_STD_IMG,
            color=ZOMBIE_STD_COLOR,
            projectile_class=BloodShot,
            attack_rate_mult=RATE_MULT_STANDARD
        )

