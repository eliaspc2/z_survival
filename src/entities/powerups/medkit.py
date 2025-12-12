from src.entities.base.powerup import PowerUp
from src.settings.display import *
from src.settings.gameplay import *
from src.settings.enemies import *
from src.settings.ui import *
from src.settings.audio import *
from src.localization import loc
from src.settings.debug import ALLOW_DEBUG, DEBUG_GAME_EVENTS
from src.utils.debug_log import log_debug

class Medkit(PowerUp):
    """
    Restores Player Health.
    
    Effect:
        - Heals the player by a fixed amount (POWERUP_HEALTH_AMOUNT).
        - Cannot exceed Max HP.
    """
    def __init__(self, game, x, y):
        super().__init__(game, x, y, POWERUP_MEDKIT)
        
    def apply_effect(self, player):
        if player.health < player.max_health:
            player.health += POWERUP_HEALTH_AMOUNT
            if player.health > player.max_health:
                player.health = player.max_health
            self.game.sounds.play('powerup')
            return True
        
        # Log if full health
        msg = loc("MSG_FULL_HEALTH").format(POWERUP_HEALTH_AMOUNT)
        self.game.logger.add(msg)
        if ALLOW_DEBUG and DEBUG_GAME_EVENTS:
            log_debug(DEBUG_GAME_EVENTS, "POWERUP", f"[Medkit] {msg} | PlayerPos: ({int(player.pos.x)}, {int(player.pos.y)})")
        return False
