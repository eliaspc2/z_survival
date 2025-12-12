import random
import pygame

from src.utils.timer import Timer
from src.utils.debug_log import log_debug
from src.localization import loc

from src.settings.display import WIDTH, HEIGHT
from src.settings.gameplay import (
    POWERUP_SPAWN_HZ, 
    POWERUP_SPAWN_WEIGHTS, 
    SPAWN_PADDING_X, 
    SPAWN_PADDING_Y
)
from src.settings.enemies import (
    SPAWN_WEIGHTS, 
    ZOMBIE_SPAWN_DIST, 
    BOSS_SPAWN_OFFSET
)
from src.settings.ui import TOP_BAR_HEIGHT, FOOTER_HEIGHT
from src.settings.debug import ALLOW_DEBUG, DEBUG_GAME_EVENTS

from src.entities.zombies.standard.zombie import StandardZombie
from src.entities.zombies.fast.zombie import FastZombie
from src.entities.zombies.tank.zombie import TankZombie
from src.entities.zombies.ranged.zombie import RangedZombie
from src.entities.base.boss import Boss
from src.entities.bosses.goliath.goliath import Goliath
from src.entities.bosses.hive.hive import Hive
from src.entities.powerups.medkit import Medkit
from src.entities.powerups.ammo import Ammo
from src.entities.powerups.shield import Shield

class SpawnManager:
    """
    Controls enemy spawning and game progression.
    
    Responsibility:
        - Determines when and where to spawn enemies based on difficulty and level.
        - Selects enemy types based on defined weights.
        - Manages Boss events and specific boss spawning logic.
        - Handles difficulty scaling (Level Up) over time.
    
    Behavior:
        - Spawns enemies just outside the camera view (off-screen).
        - Pauses normal spawns when a Boss is active.
    """
    def __init__(self, game):
        self.game = game

        self.powerup_timer = Timer(POWERUP_SPAWN_HZ, autostart=True)
        self.spawn_timer = Timer(self.game.spawn_rate, autostart=True)

    def update(self):
        """
        Main update method for spawning logic.
        
        Checks current constraints (e.g., if a boss is alive) and determines
        if new enemies or powerups should spawn this frame.
        Also monitors level progression.
        """
        # Check if boss is alive
        boss_alive = any(isinstance(s, Boss) for s in self.game.zombies)
        
        if not boss_alive:
            self.spawn_enemies()
            self.spawn_powerups()

    def spawn_enemies(self):
        """
        Trigger a standard enemy spawn event if the timer interval has elapsed.
        """
        # Update timer duration as difficulty changes
        self.spawn_timer.duration = self.game.spawn_rate
        
        if self.spawn_timer.is_finished():
            self.spawn_timer.start()
            self.spawn_random()

    def spawn_powerups(self):
        """
        Trigger a powerup spawn event if the timer interval has elapsed.
        
        Spawns a random powerup (Medkit, Ammo, Shield) at a random position
        within safely accessible bounds.
        """
        if self.powerup_timer.is_finished():
            self.powerup_timer.start()
            x = random.randint(SPAWN_PADDING_X, WIDTH - SPAWN_PADDING_X)
            y = random.randint(TOP_BAR_HEIGHT + SPAWN_PADDING_Y, HEIGHT - FOOTER_HEIGHT - SPAWN_PADDING_Y)
            
            p_cls = random.choices([Medkit, Ammo, Shield], weights=POWERUP_SPAWN_WEIGHTS, k=1)[0]
            pu = p_cls(self.game, x, y)
            self.game.all_sprites.add(pu)
            self.game.powerups.add(pu)
            
            if ALLOW_DEBUG and DEBUG_GAME_EVENTS:
                log_debug(DEBUG_GAME_EVENTS, "POWERUP", f"spawn '{pu.p_type}' at ({int(x)}, {int(y)})")
            self.game.logger.add(loc("LOG_POWERUP_SPAWNED").format(type(pu).__name__.upper()))

    def spawn_random(self):
        """
        Spawn a single random enemy based on current difficulty weights.
        
        Position is selected just outside the visible screen.
        """
        side = random.choice(['top', 'bottom', 'left', 'right'])
        x, y = self.get_spawn_pos(side)
        
        types = [StandardZombie, FastZombie, TankZombie, RangedZombie]
        weights = SPAWN_WEIGHTS
        ZombieClass = random.choices(types, weights=weights, k=1)[0]
        
        zombie = ZombieClass(self.game, x, y)
        self.game.all_sprites.add(zombie)
        self.game.zombies.add(zombie)
        
        if ALLOW_DEBUG and DEBUG_GAME_EVENTS:
            log_debug(DEBUG_GAME_EVENTS, "SPAWN", f"Spawned {type(zombie).__name__} at ({int(x)}, {int(y)}) | Difficulty: {self.game.current_difficulty:.2f}")

    def spawn_specific(self, x, y, z_type):
        """
        Spawn a specific type of enemy at a specific location.
        Useful for debug console or specific scripted events.
        
        Args:
            x (int): X coordinate.
            y (int): Y coordinate.
            z_type (str): Key for zombie type ('std', 'fast', 'tank', 'ranged').
        """
        # Map string to class for compatibility
        type_map = {
            'std': StandardZombie,
            'fast': FastZombie,
            'tank': TankZombie,
            'ranged': RangedZombie
        }
        
        ZombieClass = type_map.get(z_type, StandardZombie)
        zombie = ZombieClass(self.game, x, y)
        self.game.all_sprites.add(zombie)
        self.game.zombies.add(zombie)
        
        sprite_name = getattr(zombie, 'sprite_name', 'Unknown')
        self.game.logger.log_spawn(type(zombie).__name__, sprite_name)

    def get_spawn_pos(self, side):
        """
        Calculate a random spawn coordinate based on the chosen screen side.
        
        Args:
            side (str): 'top', 'bottom', 'left', or 'right'.
            
        Returns:
            tuple: (x, y) coordinates off-screen.
        """
        if side == 'top':
            return random.randrange(WIDTH), -ZOMBIE_SPAWN_DIST
        elif side == 'bottom':
            return random.randrange(WIDTH), HEIGHT + ZOMBIE_SPAWN_DIST
        elif side == 'left':
            return -ZOMBIE_SPAWN_DIST, random.randrange(HEIGHT)
        else:
            return WIDTH + ZOMBIE_SPAWN_DIST, random.randrange(HEIGHT)

    def spawn_boss(self, boss_type):
        """
        Initiate a Boss Encounter.
        
        - Clears all existing enemies to focus on the boss.
        - Spawns the specified boss type (Goliath or Hive).
        
        Args:
            boss_type (str): 'goliath' or 'hive'.
        """
        # Clear existing enemies
        for sprite in self.game.zombies:
            sprite.kill()
            
        # Spawn Top Center
        x = WIDTH // 2
        y = BOSS_SPAWN_OFFSET
        
        boss = None
        if boss_type == 'goliath':
            boss = Goliath(self.game, x, y)
        elif boss_type == 'hive':
            boss = Hive(self.game, x, y)
            
        if boss:
            self.game.all_sprites.add(boss)
            self.game.zombies.add(boss)
            self.game.logger.add(loc("LOG_BOSS_SPAWNED").format(boss_type.upper()))
            
            if ALLOW_DEBUG and DEBUG_GAME_EVENTS:
                log_debug(DEBUG_GAME_EVENTS, "SPAWN", f"[SpawnManager] BOSS SPAWNED: {boss_type.upper()} at Level {self.game.level} | HP: {boss.health}")
