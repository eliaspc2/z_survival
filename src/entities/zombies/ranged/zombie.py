import pygame
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.entities.base.fusible_enemy import FusibleEnemy
from src.entities.zombies.ranged.orb import AcidOrb

class RangedZombie(FusibleEnemy):
    """
    A specialist zombie focusing on ranged combat.
    
    Purpose:
        Ranged-focused zombie that fires weaving AcidOrb projectiles
        with attack rate scaling based on game difficulty.
    
    Behavior:
        - Maintains distance while firing acid projectiles.
        - Attack rate scales with game.spit_speed_mult.
        - Projectiles weave in flight making them harder to dodge.
    
    Dependencies:
        - FusibleEnemy: Provides fusion capability and stat configuration.
        - AcidOrb: Weaving projectile type used for attacks.
    
    Maintenance Notes:
        - Overrides attack() to use dynamic rate calculation based on spit_speed_mult.
    """
    
    def __init__(self, game, x, y):
        super().__init__(game, x, y)
        self.configure_stats(
            z_type='ranged',
            speed=ZOMBIE_RANGED_SPEED,
            health=ZOMBIE_RANGED_HEALTH,
            damage=ZOMBIE_RANGED_DAMAGE,
            score=ZOMBIE_RANGED_SCORE,
            glow_color=GREEN,
            img=ZOMBIE_RANGED_IMG,
            color=ZOMBIE_RANGED_COLOR,
            projectile_class=AcidOrb
        )

    def attack(self, target_pos):
        """
        Override attack to use dynamic rate based on spit_speed_mult.
        """
        now = pygame.time.get_ticks()
        # Guard against division by zero
        speed_mult = max(0.1, self.game.spit_speed_mult)
        rate = ZOMBIE_SPIT_RATE / speed_mult
        
        if now - self.last_shot > rate:
            if len(self.game.spits) < self.game.max_spits * 2:
                self.last_shot = now
                self.spawn_projectile(target_pos)
