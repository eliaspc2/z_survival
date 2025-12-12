from src.entities.base.powerup import PowerUp
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *

class Ammo(PowerUp):
    """
    Grants 'Rapid Fire' mode.
    
    Effect:
        - Enables automatic continuous fire when holding the button.
        - Increases fire rate (150ms delay) for the duration.
    """
    def __init__(self, game, x, y):
        super().__init__(game, x, y, POWERUP_AMMO)
        
    def apply_effect(self, player):
        duration = int(POWERUP_RAPID_FIRE_DURATION * getattr(self.game, 'powerup_effect_mult', 1.0))
        player.activate_rapid_fire(duration)
        self.game.sounds.play('rapidfire')
        return True
