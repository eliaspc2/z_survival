from src.entities.base.powerup import PowerUp
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *

class Shield(PowerUp):
    """
    Grants temporary invulnerability (God Mode lite).
    
    Effect:
        - Prevents all damage to the player for the duration.
        - Instantly kills any zombie the player touches.
    """
    def __init__(self, game, x, y):
        super().__init__(game, x, y, POWERUP_SHIELD)
        
    def apply_effect(self, player):
        duration = int(POWERUP_SHIELD_DURATION * getattr(self.game, 'powerup_effect_mult', 1.0))
        player.activate_shield(duration)
        self.game.sounds.play('powerup')
        return True
